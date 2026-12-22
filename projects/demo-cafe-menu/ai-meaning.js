/* ai-meaning.js — understands what people MEAN, not just the words they type.
   Runs the BGE-small sentence-embedding model (a small transformer, ~34 MB) inside the browser,
   in a background worker, with transformers.js. No server, nothing leaves the device.
   Usage:
     MeaningAI.init({texts, key, onStatus})   // texts = descriptions of each item
     MeaningAI.ready                          // true once the menu is understood
     await MeaningAI.score("something to warm me up")  // -> Float32Array of similarities (one per text)
*/
(function(){
  const MODEL = "Xenova/bge-small-en-v1.5", DIM = 384, LIB = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.7.1";
  const QUERY_PREFIX = "Represent this sentence for searching relevant passages: ";
  const workerSrc = `
    import { pipeline, env } from "${LIB}";
    env.allowLocalModels = false;
    let ext = null;
    self.onmessage = async (e) => { const m = e.data;
      try {
        if (m.type === "load") {
          ext = await pipeline("feature-extraction", "${MODEL}", { dtype: "q8",
            progress_callback: p => { if (p.status === "progress" && /onnx/.test(p.file||"")) postMessage({ type: "dl", pct: p.progress }); } });
          postMessage({ type: "loaded" });
        } else if (m.type === "embed") {
          const all = new Float32Array(m.texts.length * ${DIM});
          for (let i = 0; i < m.texts.length; i += 12) {
            const r = await ext(m.texts.slice(i, i + 12), { pooling: "cls", normalize: true });
            all.set(r.data, i * ${DIM});
            if (m.progress) postMessage({ type: "embProg", n: Math.min(m.texts.length, i + 12), of: m.texts.length });
          }
          postMessage({ type: "emb", id: m.id, data: all }, [all.buffer]);
        }
      } catch (err) { postMessage({ type: "error", id: m.id, msg: String(err && err.message || err) }); }
    };`;

  let worker = null, docVecs = null, nextId = 1; const waiting = {};
  const api = { ready: false, state: "idle", init, score };

  function hash(s){ let h = 2166136261; for (let i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); }
  function toB64(f){ const q = new Int8Array(f.length); for (let i = 0; i < f.length; i++) q[i] = Math.max(-127, Math.min(127, Math.round(f[i] * 127)));
    let s = ""; for (let i = 0; i < q.length; i += 8192) s += String.fromCharCode.apply(null, new Uint8Array(q.buffer, i, Math.min(8192, q.length - i))); return btoa(s); }
  function fromB64(b){ const s = atob(b), f = new Float32Array(s.length); for (let i = 0; i < s.length; i++){ let v = s.charCodeAt(i); if (v > 127) v -= 256; f[i] = v / 127; } return f; }
  function ask(msg, transfer){ return new Promise((ok, bad) => { const id = nextId++; waiting[id] = { ok, bad }; worker.postMessage({ ...msg, id }, transfer || []); }); }

  async function init({ texts, key, onStatus = () => {} }){
    if (worker || !window.Worker) return;
    const cn = navigator.connection; if (cn && (cn.saveData || /2g/.test(cn.effectiveType || ""))) { api.state = "off"; onStatus("off"); return; }
    const cacheKey = "meaningai_" + key + "_" + hash(MODEL + "|" + texts.join("\n"));
    try { const c = localStorage.getItem(cacheKey); if (c) docVecs = fromB64(c); } catch (e) {}
    try { worker = new Worker(URL.createObjectURL(new Blob([workerSrc], { type: "text/javascript" })), { type: "module" }); }
    catch (e) { api.state = "off"; onStatus("off"); return; }
    worker.onmessage = (e) => { const m = e.data;
      if (m.type === "dl") onStatus("download", Math.round(m.pct || 0));
      else if (m.type === "embProg") onStatus("learn", Math.round(m.n / m.of * 100));
      else if (m.type === "loaded" && waiting.load) { waiting.load(); delete waiting.load; }
      else if (m.type === "emb" && waiting[m.id]) { waiting[m.id].ok(m.data); delete waiting[m.id]; }
      else if (m.type === "error") { if (waiting[m.id]) { waiting[m.id].bad(new Error(m.msg)); delete waiting[m.id]; } else { api.state = "off"; onStatus("off"); } } };
    try {
      api.state = "download"; onStatus("download", 0);
      await new Promise((ok) => { waiting.load = ok; worker.postMessage({ type: "load" }); });
      if (!docVecs) { api.state = "learn"; onStatus("learn", 0); docVecs = await ask({ type: "embed", texts, progress: true });
        try { localStorage.setItem(cacheKey, toB64(docVecs)); } catch (e) {} }
      api.ready = true; api.state = "ready"; onStatus("ready");
    } catch (e) { console.warn("MeaningAI", e); api.state = "off"; onStatus("off"); }
  }

  async function score(query){
    if (!api.ready) return null;
    const q = await ask({ type: "embed", texts: [QUERY_PREFIX + query] });
    const n = docVecs.length / DIM, out = new Float32Array(n);
    for (let i = 0; i < n; i++){ let d = 0; const o = i * DIM; for (let k = 0; k < DIM; k++) d += q[k] * docVecs[o + k]; out[i] = d; }
    return out;
  }
  window.MeaningAI = api;
})();
