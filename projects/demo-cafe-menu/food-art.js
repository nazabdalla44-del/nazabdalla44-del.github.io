/* food-art.js — little illustrated food cards: a plate, cup, glass, board or tray drawn under each dish,
   with steam on hot food, ice and drops on cold drinks, and sparkles on sweets.
   FoodArt.html(emoji, kind) -> HTML string. Kinds: plate, bowl, cup, glass, board, sweet, tray. */
(function(){
  const css = `
  .fa{position:relative;flex:none;width:var(--fa,64px);height:var(--fa,64px);border-radius:calc(var(--fa,64px)*.28);overflow:hidden;
      background:radial-gradient(120% 90% at 30% 15%,var(--b1),var(--b2));box-shadow:inset 0 -6px 14px rgba(0,0,0,.06)}
  .fa svg{position:absolute;inset:0;width:100%;height:100%}
  .fa .em{position:absolute;left:50%;top:50%;transform:translate(-50%,-54%);font-size:calc(var(--fa,64px)*.46);line-height:1;filter:drop-shadow(0 3px 3px rgba(0,0,0,.18))}
  .fa .stm path{fill:none;stroke:rgba(255,255,255,.85);stroke-width:2.2;stroke-linecap:round;opacity:0;animation:faSteam 2.8s ease-in-out infinite}
  .fa .stm path:nth-child(2){animation-delay:.9s} .fa .stm path:nth-child(3){animation-delay:1.8s}
  .fa .spk{animation:faTw 2.2s ease-in-out infinite;transform-origin:center} .fa .spk:nth-of-type(2){animation-delay:1.1s}
  .fa .drop{animation:faDrop 3s ease-in infinite} .fa .drop:nth-of-type(2){animation-delay:1.5s}
  @keyframes faSteam{0%{opacity:0;transform:translateY(6px)}35%{opacity:.9}100%{opacity:0;transform:translateY(-10px)}}
  @keyframes faTw{0%,100%{opacity:.2;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}
  @keyframes faDrop{0%{opacity:0;transform:translateY(-4px)}20%{opacity:.9}100%{opacity:0;transform:translateY(10px)}}
  @media (prefers-reduced-motion:reduce){.fa *{animation:none!important}.fa .stm path{opacity:.6}}`;
  const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  const BG = { plate:["#fff6ea","#ffe2c4"], bowl:["#fff1e3","#ffd6b0"], cup:["#f6e9dd","#e3c6ad"], glass:["#e9f8ff","#bfe6f7"],
               board:["#fff4df","#f3d9a8"], sweet:["#fff0f6","#ffcfe2"], tray:["#fff3ec","#ffd1bd"] };
  const steam = `<g class="stm"><path d="M38 30c-4-5 4-8 0-13"/><path d="M50 28c-4-5 4-8 0-13"/><path d="M62 30c-4-5 4-8 0-13"/></g>`;
  const base = {
    plate: `<ellipse cx="50" cy="62" rx="36" ry="25" fill="#000" opacity=".07"/><ellipse cx="50" cy="58" rx="36" ry="25" fill="#fff"/><ellipse cx="50" cy="58" rx="26" ry="17" fill="none" stroke="#f0e4d6" stroke-width="2"/>`,
    bowl: `<ellipse cx="50" cy="66" rx="30" ry="9" fill="#000" opacity=".08"/><path d="M18 52h64c0 14-14 22-32 22S18 66 18 52z" fill="#fff"/><ellipse cx="50" cy="52" rx="32" ry="8" fill="#f4e7da"/>${steam}`,
    cup: `<ellipse cx="50" cy="72" rx="32" ry="9" fill="#000" opacity=".08"/><ellipse cx="50" cy="69" rx="32" ry="9" fill="#fff"/><ellipse cx="50" cy="68" rx="18" ry="4" fill="#efe1d3"/>${steam}`,
    glass: `<rect x="14" y="70" width="72" height="8" rx="4" fill="#000" opacity=".06"/><rect x="18" y="20" width="10" height="10" rx="2.5" fill="#fff" opacity=".75" transform="rotate(12 23 25)"/><rect x="72" y="62" width="9" height="9" rx="2.5" fill="#fff" opacity=".7" transform="rotate(-10 76 66)"/>
            <path class="drop" d="M80 22c-2 3-3 5-3 6.5a3 3 0 006 0c0-1.5-1-3.5-3-6.5z" fill="#7cc6e8"/><path class="drop" d="M20 50c-2 3-3 5-3 6.5a3 3 0 006 0c0-1.5-1-3.5-3-6.5z" fill="#7cc6e8"/>`,
    board: `<rect x="12" y="50" width="76" height="24" rx="12" fill="#000" opacity=".07"/><rect x="12" y="46" width="76" height="24" rx="12" fill="#d9a066"/><path d="M22 54h40M30 61h46" stroke="#c4864d" stroke-width="1.6" stroke-linecap="round"/><circle cx="84" cy="58" r="3" fill="#b8763f"/>`,
    sweet: `<ellipse cx="50" cy="62" rx="34" ry="22" fill="#000" opacity=".06"/><g fill="#fff">${Array.from({length:14},(_,i)=>{const a=i/14*6.283;return `<circle cx="${(50+Math.cos(a)*30).toFixed(1)}" cy="${(58+Math.sin(a)*19).toFixed(1)}" r="6"/>`;}).join("")}<ellipse cx="50" cy="58" rx="31" ry="20"/></g>
            <path class="spk" d="M20 22l2 5 5 2-5 2-2 5-2-5-5-2 5-2z" fill="#ffb3d1"/><path class="spk" d="M80 30l1.5 4 4 1.5-4 1.5-1.5 4-1.5-4-4-1.5 4-1.5z" fill="#ffd36b"/>`,
    tray: `<rect x="10" y="44" width="80" height="34" rx="8" fill="#000" opacity=".07"/><rect x="10" y="40" width="80" height="34" rx="8" fill="#e84b3c"/>
           <g fill="#fff" opacity=".9">${[0,1,2,3,4].map(i=>[0,1].map(j=>((i+j)%2?"":`<rect x="${14+i*15}" y="${44+j*13}" width="15" height="13"/>`)).join("")).join("")}</g><rect x="22" y="44" width="56" height="26" rx="4" fill="#fff" opacity=".55"/>`
  };
  function html(emoji, kind){ kind = base[kind] ? kind : "plate"; const [b1,b2] = BG[kind];
    return `<div class="fa fa-${kind}" style="--b1:${b1};--b2:${b2}" aria-hidden="true"><svg viewBox="0 0 100 100">${base[kind]}</svg><span class="em">${emoji}</span></div>`; }
  window.FoodArt = { html };
})();
