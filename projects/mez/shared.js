// Mez shared data: floors, tables, view scenes, storage
const TYPES={sofa:["🛋️","Sofa","قەنەفە"],chairs:["🪑","Chairs","کورسی"],booth:["🫶","Booth","گۆشەی تایبەت"],high:["🍸","High table","مێزی بەرز"],private:["🚪","Private room","ژووری تایبەت"],swing:["🌳","Swing sofa","قەنەفەی جووڵاو"]};
const FEAT={mountain:["🏔️","Goizha mountain view","دیمەنی چیای گۆیژە"],city:["🌃","City lights","ڕووناکی شار"],window:["🪟","By the window","لای پەنجەرە"],fire:["🔥","Near the fireplace","نزیک ئاگردان"],
  firepit:["🔥","Near the fire pit","نزیک ئاگردانی دەرەوە"],garden:["🌿","Garden view","دیمەنی باخچە"],fountain:["⛲","By the fountain","نزیک فوارە"],quiet:["🤫","Quiet corner","گۆشەی هێمن"],
  center:["✨","Center of the room","ناوەڕاستی هۆڵ"],music:["🎻","Near the live music","نزیک مۆسیقای ڕاستەوخۆ"],family:["👨‍👩‍👧","Great for families","گونجاو بۆ خێزان"],edge:["🌅","Right on the edge","لە لێواری سەربان"]};
// floors & tables (x,y,w,h in a 360x240 plan; shape r=round)
const AREAS=[
 {id:"ground",e:"🏛️",en:"Ground floor",ku:"نهۆمی زەوی",out:false,scene:"hall",capEn:"Main hall with a fireplace and street-side windows",capKu:"هۆڵی سەرەکی لەگەڵ ئاگردان و پەنجەرەی لای شەقام",
  deco:[["rect",10,8,340,8,"#9ec5d6","windows"],["rect",290,190,60,40,"#d9c6a5","bar"],["rect",10,190,50,40,"#e8b27a","fire"]],
  tables:[{id:"G1",x:30,y:30,w:44,h:30,s:2,t:"chairs",f:["window"],v:"street"},{id:"G2",x:95,y:30,w:44,h:30,s:2,t:"chairs",f:["window"],v:"street"},
   {id:"G3",x:160,y:30,w:60,h:30,s:4,t:"booth",f:["window","quiet"],v:"street"},{id:"G4",x:240,y:30,w:60,h:30,s:4,t:"chairs",f:["window"],v:"street"},
   {id:"G5",x:120,y:100,r:22,s:4,t:"chairs",f:["center","music"],v:"hall"},{id:"G6",x:200,y:100,r:22,s:4,t:"chairs",f:["center","music"],v:"hall"},
   {id:"G7",x:75,y:170,w:70,h:40,s:4,t:"sofa",f:["fire","quiet"],v:"fire"},{id:"G8",x:160,y:160,w:110,h:34,s:8,t:"chairs",f:["family","center"],v:"hall"},
   {id:"G9",x:300,y:110,w:36,h:36,s:2,t:"high",f:["music"],v:"hall"}]},
 {id:"vip",e:"👑",en:"First floor VIP",ku:"نهۆمی یەکەم VIP",out:false,scene:"vip",capEn:"Velvet sofas and big windows facing the mountains",capKu:"قەنەفەی مەخمەڵ و پەنجەرەی گەورە بەرەو چیاکان",
  deco:[["rect",10,8,340,8,"#9ec5d6","windows"],["rect",250,150,100,82,"#efe2f5","private"]],
  tables:[{id:"V1",x:25,y:28,w:80,h:42,s:4,t:"sofa",f:["mountain","window"],v:"mountain"},{id:"V2",x:125,y:28,w:100,h:42,s:6,t:"sofa",f:["mountain","window"],v:"mountain"},
   {id:"V3",x:245,y:28,w:80,h:42,s:4,t:"sofa",f:["mountain","window"],v:"mountain"},{id:"V4",x:30,y:110,w:70,h:40,s:4,t:"booth",f:["quiet"],v:"vip"},
   {id:"V5",x:130,y:105,r:24,s:4,t:"chairs",f:["center"],v:"vip"},{id:"V6",x:40,y:180,w:44,h:34,s:2,t:"chairs",f:["quiet"],v:"vip"},
   {id:"V7",x:110,y:175,w:110,h:40,s:6,t:"sofa",f:["center"],v:"vip"},{id:"V8",x:262,y:162,w:76,h:58,s:10,t:"private",f:["quiet","family"],v:"private"}]},
 {id:"roof",e:"🌅",en:"Rooftop terrace",ku:"سەربان",out:true,scene:"roof",capEn:"Open-air terrace with city lights and Goizha mountain",capKu:"سەربانی کراوە لەگەڵ ڕووناکی شار و چیای گۆیژە",
  deco:[["rect",10,8,340,6,"#c7b08a","railing"],["circle",180,150,20,"#f2a65a","firepit"]],
  tables:[{id:"R1",x:25,y:26,w:44,h:30,s:2,t:"chairs",f:["edge","mountain"],v:"mountain"},{id:"R2",x:85,y:26,w:44,h:30,s:2,t:"chairs",f:["edge","mountain"],v:"mountain"},
   {id:"R3",x:145,y:26,w:70,h:34,s:4,t:"sofa",f:["edge","city"],v:"city"},{id:"R4",x:230,y:26,w:44,h:30,s:2,t:"high",f:["edge","city"],v:"city"},
   {id:"R5",x:290,y:26,w:50,h:34,s:4,t:"chairs",f:["edge","city"],v:"city"},{id:"R6",x:100,y:120,w:56,h:60,s:6,t:"sofa",f:["firepit"],v:"firepit"},
   {id:"R7",x:205,y:120,w:56,h:60,s:6,t:"sofa",f:["firepit"],v:"firepit"},{id:"R8",x:40,y:195,r:20,s:4,t:"chairs",f:["city"],v:"city"},
   {id:"R9",x:300,y:195,r:20,s:4,t:"chairs",f:["city"],v:"city"}]},
 {id:"garden",e:"🌳",en:"Garden",ku:"باخچە",out:true,scene:"garden",capEn:"Green garden with a fountain and swing sofas",capKu:"باخچەیەکی سەوز لەگەڵ فوارە و قەنەفەی جووڵاو",
  deco:[["circle",180,120,24,"#a9d6e8","fountain"]],
  tables:[{id:"Y1",x:30,y:30,w:60,h:36,s:4,t:"swing",f:["garden","quiet"],v:"garden"},{id:"Y2",x:120,y:30,r:20,s:4,t:"chairs",f:["garden"],v:"garden"},
   {id:"Y3",x:250,y:30,w:76,h:36,s:6,t:"chairs",f:["garden","family"],v:"garden"},{id:"Y4",x:80,y:120,r:22,s:4,t:"chairs",f:["fountain"],v:"fountain"},
   {id:"Y5",x:280,y:120,r:22,s:4,t:"chairs",f:["fountain"],v:"fountain"},{id:"Y6",x:30,y:180,w:120,h:40,s:10,t:"chairs",f:["family","garden"],v:"garden"},
   {id:"Y7",x:190,y:180,w:60,h:36,s:4,t:"swing",f:["garden","quiet"],v:"garden"},{id:"Y8",x:280,y:185,w:44,h:30,s:2,t:"chairs",f:["quiet"],v:"garden"}]}
];
// little illustrated "photos" of each view
const SCENES={
 mountain:`<svg viewBox="0 0 360 150"><defs><linearGradient id="s1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb37a"/><stop offset="1" stop-color="#ffe3c2"/></linearGradient></defs><rect width="360" height="150" fill="url(#s1)"/><circle cx="270" cy="55" r="22" fill="#fff3d6"/><path d="M0 120 L70 55 L120 95 L190 35 L260 100 L310 70 L360 105 V150 H0Z" fill="#7a8e9e"/><path d="M0 135 L90 85 L160 120 L230 80 L300 125 L360 110 V150 H0Z" fill="#55697a"/><rect x="0" y="0" width="360" height="150" fill="none" stroke="#3b2a22" stroke-width="10"/><line x1="180" y1="0" x2="180" y2="150" stroke="#3b2a22" stroke-width="5"/></svg>`,
 city:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#1d2448"/><circle cx="60" cy="30" r="12" fill="#f8f1c9"/><path d="M0 110 L60 60 L120 95 L200 45 L280 90 L360 70 V150 H0Z" fill="#2b3566"/>${[...Array(40)].map((_,i)=>`<circle cx="${(i*37)%360}" cy="${115+(i*13)%30}" r="${1.5+(i%3)}" fill="${["#ffd27a","#ffb3d4","#fff"][i%3]}"/>`).join("")}<rect y="138" width="360" height="12" fill="#c7b08a"/>${[...Array(12)].map((_,i)=>`<rect x="${i*30+6}" y="124" width="4" height="16" fill="#c7b08a"/>`).join("")}</svg>`,
 street:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#cfe6f2"/><rect y="95" width="360" height="55" fill="#8a8f93"/><rect x="20" y="40" width="60" height="55" fill="#e7d3b5"/><rect x="95" y="25" width="70" height="70" fill="#d7b98f"/><rect x="180" y="45" width="55" height="50" fill="#efe1c8"/><rect x="250" y="30" width="90" height="65" fill="#d9c3a3"/><g fill="#ffe9a8"><rect x="32" y="52" width="12" height="12"/><rect x="56" y="52" width="12" height="12"/><rect x="108" y="40" width="14" height="14"/><rect x="138" y="40" width="14" height="14"/><rect x="265" y="45" width="16" height="14"/><rect x="300" y="45" width="16" height="14"/></g><rect x="0" y="0" width="360" height="150" fill="none" stroke="#2d3a33" stroke-width="10"/><line x1="120" y1="0" x2="120" y2="150" stroke="#2d3a33" stroke-width="5"/><line x1="240" y1="0" x2="240" y2="150" stroke="#2d3a33" stroke-width="5"/></svg>`,
 hall:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#f3e7d6"/><rect y="110" width="360" height="40" fill="#b9875a"/>${[60,180,300].map(x=>`<line x1="${x}" y1="0" x2="${x}" y2="30" stroke="#c79a3b" stroke-width="2"/><circle cx="${x}" cy="38" r="10" fill="#ffd98a"/><circle cx="${x}" cy="38" r="22" fill="#ffd98a" opacity=".25"/>`).join("")}<ellipse cx="110" cy="112" rx="40" ry="8" fill="#fff"/><ellipse cx="250" cy="112" rx="40" ry="8" fill="#fff"/><rect x="100" y="112" width="6" height="30" fill="#7a5233"/><rect x="240" y="112" width="6" height="30" fill="#7a5233"/><circle cx="110" cy="104" r="4" fill="#e0438c"/><circle cx="250" cy="104" r="4" fill="#e0438c"/></svg>`,
 fire:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#3d2a22"/><rect x="110" y="30" width="140" height="110" fill="#6b4a3a"/><rect x="130" y="60" width="100" height="80" fill="#1d120d"/><path d="M150 140 Q160 95 175 120 Q182 80 195 118 Q205 98 212 140Z" fill="#ff9a3d"/><path d="M165 140 Q175 112 182 128 Q190 105 198 140Z" fill="#ffd27a"/><rect x="20" y="95" width="80" height="45" rx="12" fill="#8c5a8c"/><rect x="260" y="95" width="80" height="45" rx="12" fill="#8c5a8c"/></svg>`,
 vip:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#2a1f3d"/><path d="M0 0 Q30 75 0 150Z M360 0 Q330 75 360 150Z" fill="#7b2f55"/><circle cx="180" cy="30" r="16" fill="#ffd98a"/><circle cx="180" cy="30" r="34" fill="#ffd98a" opacity=".2"/><rect x="70" y="90" width="220" height="50" rx="16" fill="#5b3a8c"/><rect x="80" y="80" width="200" height="22" rx="10" fill="#6e4aa8"/><circle cx="110" cy="92" r="9" fill="#c79a3b"/><circle cx="250" cy="92" r="9" fill="#c79a3b"/></svg>`,
 private:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#f6efe6"/><rect x="0" y="0" width="60" height="150" fill="#b0476f"/><rect x="300" y="0" width="60" height="150" fill="#b0476f"/><rect x="90" y="85" width="180" height="22" rx="6" fill="#fff"/><rect x="95" y="107" width="8" height="35" fill="#7a5233"/><rect x="257" y="107" width="8" height="35" fill="#7a5233"/>${[110,140,170,200,230].map(x=>`<circle cx="${x+10}" cy="80" r="6" fill="#e0438c"/>`).join("")}<circle cx="180" cy="28" r="14" fill="#ffd98a"/><text x="180" y="62" text-anchor="middle" font-size="18">🎂</text></svg>`,
 firepit:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#1d2448"/>${[...Array(30)].map((_,i)=>`<circle cx="${(i*53)%360}" cy="${(i*29)%70}" r="1.2" fill="#fff"/>`).join("")}<ellipse cx="180" cy="128" rx="60" ry="14" fill="#6b4a3a"/><path d="M150 125 Q165 70 180 105 Q190 60 205 125Z" fill="#ff9a3d"/><path d="M165 125 Q175 92 182 110 Q190 88 196 125Z" fill="#ffd27a"/><rect x="20" y="100" width="90" height="40" rx="14" fill="#c7b08a"/><rect x="250" y="100" width="90" height="40" rx="14" fill="#c7b08a"/></svg>`,
 garden:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#d7f0f7"/><rect y="105" width="360" height="45" fill="#8cc97a"/>${[40,120,250,320].map((x,i)=>`<rect x="${x-4}" y="70" width="8" height="40" fill="#7a5233"/><circle cx="${x}" cy="${60+i%2*6}" r="${26-i%2*4}" fill="#3f9a5a"/>`).join("")}<g stroke="#7a5233" stroke-width="3"><line x1="170" y1="40" x2="170" y2="100"/><line x1="230" y1="40" x2="230" y2="100"/><line x1="165" y1="40" x2="235" y2="40"/></g><rect x="172" y="95" width="56" height="14" rx="6" fill="#e0438c"/>${[60,140,300].map(x=>`<circle cx="${x}" cy="125" r="4" fill="#ffd27a"/><circle cx="${x+10}" cy="130" r="4" fill="#ffb3d4"/>`).join("")}</svg>`,
 fountain:`<svg viewBox="0 0 360 150"><rect width="360" height="150" fill="#d7f0f7"/><rect y="105" width="360" height="45" fill="#8cc97a"/><ellipse cx="180" cy="118" rx="70" ry="16" fill="#cfd8dc"/><ellipse cx="180" cy="114" rx="58" ry="11" fill="#7cc4e0"/><rect x="174" y="62" width="12" height="50" fill="#cfd8dc"/><path d="M180 60 Q150 70 140 100 M180 60 Q210 70 220 100 M180 55 Q180 40 180 30" stroke="#7cc4e0" stroke-width="4" fill="none"/><circle cx="40" cy="70" r="28" fill="#3f9a5a"/><circle cx="320" cy="70" r="28" fill="#3f9a5a"/></svg>`,
 hallScene:null
};
SCENES.roof=SCENES.city; SCENES.vip2=SCENES.vip;
const AREASCENE={hall:"hall",vip:"vip",roof:"city",garden:"garden"};
const TIMES=["12:00","13:00","14:00","15:00","17:00","18:00","19:00","19:30","20:00","20:30","21:00","21:30","22:00","22:30"];
function hash(s){ let h=2166136261; for(const ch of s){ h^=ch.charCodeAt(0); h=Math.imul(h,16777619);} return (h>>>0)%100; }

// ---- shared storage (demo: saved in this browser; a real version would use an online database)
const MEZ_KEY="mez_v1";
function mezDB(){ let db={}; try{ db=JSON.parse(localStorage.getItem(MEZ_KEY))||{}; }catch(e){ db={}; }
  db.bookings=db.bookings||[]; db.blocks=db.blocks||[]; db.photos=db.photos||{}; db.settings=Object.assign({name:"",wa:"",demoBusy:true},db.settings||{}); return db; }
function mezSave(db){ try{ localStorage.setItem(MEZ_KEY,JSON.stringify(db)); return true; }catch(e){ return false; } }
const ymd=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;
const tmin=t=>+t.slice(0,2)*60+ +t.slice(3);
function slotBusy(db,date,time,tableId){ const m=tmin(time);
  const b=db.bookings.find(x=>x.status!=="cancelled"&&x.date===date&&x.tableId===tableId&&Math.abs(tmin(x.time)-m)<120); if(b) return {kind:"booked",b};
  const k=db.blocks.find(x=>x.date===date&&x.tableId===tableId&&Math.abs(tmin(x.time)-m)<120); if(k) return {kind:"blocked",k};
  return null; }
function demoBusy(date,time,tableId){ const busy=+time.slice(0,2)>=19?34:18; return hash(`${date}|${time}|${tableId}`)<busy; }
function waNumber(raw){ let d=String(raw||"").replace(/[^\d]/g,""); if(d.startsWith("00")) d=d.slice(2); if(d.startsWith("0")) d="964"+d.slice(1); return d.length>=10?d:""; }
function findTableIn(id){ for(const a of AREAS){ const t=a.tables.find(x=>x.id===id); if(t) return {a,t}; } return null; }
