// Draws every picture of the profile with the website's own CSS, font and liquid metal shader, so the two always match.
// 1. In the website folder: python3 scripts/serve.py 4350   2. Here: node scripts/render.mjs /tmp/frames   3. uv run --with pillow python scripts/pack.py /tmp/frames
import { spawn } from 'node:child_process'; import { mkdtempSync, mkdirSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os';
const out = process.argv[2], base = 'http://localhost:4350', port = 9350, N = 80; mkdirSync(out, { recursive: true });
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${mkdtempSync(tmpdir() + '/gh-')}`, '--no-first-run', '--hide-scrollbars', '--enable-gpu', 'about:blank'], { stdio: 'ignore' });
const wait = ms => new Promise(r => setTimeout(r, ms));

const CSS = `html,body{background:transparent!important;overflow:hidden!important} body::before,body::after,html::before{display:none!important} *{animation:none!important;transition:none!important}
#b{position:relative;overflow:hidden;border-radius:26px;background:#000;width:100vw;height:100vh;color:#f4f4f6;font-family:Commissioner}
#b .strips i{height:var(--rods)} #b .in{position:absolute;z-index:1;left:var(--gap);right:var(--gap);bottom:calc(var(--rods) + var(--up));display:flex;justify-content:space-between;align-items:flex-end;gap:2rem}
#b h1,#b h2{margin:0;font-weight:300;line-height:1;letter-spacing:-.055em;font-size:var(--big)} #b p{margin:0;color:#c3c3cd;line-height:1.5}
#card{position:relative;width:100vw;height:100vh;border-radius:22px;overflow:hidden;background:#0e0e13;color:#f4f4f6;box-shadow:inset 0 0 0 1px #ffffff21} #card img{position:absolute;inset:0 0 124px;width:100%;height:calc(100% - 124px);object-fit:cover;object-position:var(--at,50% 0)}
#card div{position:absolute;left:32px;right:32px;bottom:0;height:124px;display:flex;align-items:center;justify-content:space-between;gap:20px} #card b{font-weight:300;font-size:56px;letter-spacing:-.045em;white-space:nowrap} #card span{color:#a3a3ad;font-size:29px;white-space:nowrap}
#card::after{content:"";position:absolute;inset:0;border-radius:22px;box-shadow:inset 0 0 0 1px #ffffff2e} #p{display:inline-flex}`;
const hero = side => `<div id="b" class="hero-x"><div class="strips"><i></i></div><div class="in hero"><h1><span>George</span> <span>Apostolakis</span></h1>${side ? '<p style="width:23.5rem;font-size:1.22rem;padding-bottom:.5rem">15-year-old founder from Athens. I ran my own AI agency for a year. Now I’m building Poomly, a product of my own.</p>' : ''}</div></div>`;
const talk = '<div id="b" class="contact" style="display:block;min-height:0"><div class="strips"><i></i></div><div class="in"><h2><span>Building something?</span> <span class="fade2">Let’s talk.</span></h2></div></div>';
const card = (src, name, note, at = '50% 0') => `<div id="card" style="--at:${at}"><img src="${src}"><div><b>${name}</b><span>${note}</span></div></div>`;
const pill = (kind, text, light) => `<a id="p" class="pill ${kind}" style="font-size:16px;min-height:46px;${light ? (kind === 'white' ? 'background:#0b0b0f;color:#fff' : 'background:#fff;color:#0b0b0f;box-shadow:inset 0 0 0 1px #0000002e') : ''}">${text}</a>`;

const strip = { banner: [1280, 520, 1, hero(1), 0, '--rods:200px;--gap:84px;--up:30px;--big:128px;--pane:calc(100vw / 9)'], 'banner-phone': [480, 470, 1.6, hero(0), 0, '--rods:180px;--gap:32px;--up:22px;--big:78px;--pane:20vw'],
  talk: [1280, 420, 1, talk, 21, '--rods:150px;--gap:84px;--up:26px;--big:84px;--pane:calc(100vw / 9)'], 'talk-phone': [480, 350, 1.6, talk, 21, '--rods:130px;--gap:32px;--up:20px;--big:48px;--pane:20vw'] };
const cards = { poomly: ['/img/timeline/poomly.svg', 'Poomly', 'Launching soon', '50% 50%'], automatesphere: ['/img/home/automatesphere-site-1600.jpg', 'Automatesphere AI', '2025 to 2026'], nexus: ['/img/work/nexus-1600.jpg', 'Nexus', '2026'],
  niapo: ['/img/work/niapo-hoodie.jpg', 'NIAPO Plug', '2024', '50% 40%'], 'command-center': ['/img/work/command-center-1600.jpg', 'AI Command Center', 'Demo, 2026'], coldreach: ['/img/work/coldreach-1600.jpg', 'ColdReach', '2026'] };
const pills = { portfolio: ['white', 'Portfolio'], story: ['line', 'Read full story'], call: ['white', 'Book a call'], email: ['line', 'me@georgeapostolakis.com'] };

try {
  let t; for (let i = 0; i < 80 && !t; i++) { await wait(150); t = (await fetch(`http://127.0.0.1:${port}/json`).then(r => r.json()).catch(() => [])).find(x => x.type === 'page'); }
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const pend = new Map(); ws.onmessage = ({ data }) => { const m = JSON.parse(data); pend.get(m.id)?.(m.result ?? m.error); };
  const send = (method, params = {}) => new Promise(r => { pend.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  const ev = async e => { const r = await send('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result?.value; };
  const shot = async (name, clip) => { const r = await send('Page.captureScreenshot', { format: 'png', ...(clip ? { clip } : {}) }); writeFileSync(`${out}/${name}.png`, Buffer.from(r.data, 'base64')); };
  const show = async (w, h, dpr, html, vars = '') => {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dpr, mobile: false }); await send('Page.navigate', { url: base + '/writing' }); await wait(700);
    await send('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
    await ev(`(async()=>{document.body.className='';document.body.innerHTML=${JSON.stringify(html)};document.head.insertAdjacentHTML('beforeend','<style>'+${JSON.stringify(CSS)}+'</style>');document.documentElement.style.cssText=${JSON.stringify(vars)};
      const h=document.querySelector('.in.hero'); if(h){h.style.minHeight=0;h.style.padding=0;h.style.overflow='visible';h.style.flexDirection='row';h.style.setProperty('--rods',getComputedStyle(document.documentElement).getPropertyValue('--rods'))}
      await document.fonts.load('300 40px Commissioner'); await document.fonts.load('500 16px Commissioner'); await document.fonts.ready; await Promise.all([...document.images].map(i=>i.decode().catch(()=>{throw new Error('image '+i.src)})))})()`);
  };
  await send('Page.enable'); await send('Runtime.enable'); await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  for (const [name, [w, h, dpr, html, shift, vars]] of Object.entries(strip)) {
    await show(w, h, dpr, html, vars);
    await ev(`(()=>{const host=document.querySelector('.strips'),mark=host.querySelector('i'),it=glass.surface(host,(${'SRC'}),['res','time','rods','in','shift','band','px','mouse','full','open'],true),{gl,u}=it;mark.style.display='block';host.append(it.canvas);it.size();
      const s=(k,v)=>gl.uniform1f(u[k],v);s('rods',${w < 700 ? 5 : 9});s('band',mark.offsetHeight/host.clientHeight);s('px',it.scale);s('shift',${shift});s('full',.07);s('in',1);s('open',1);gl.uniform2f(u.mouse,.5,0);
      window.at=t=>{s('time',t);it.draw();return new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))}})()`.replace('SRC', 'window.PANES_SRC ?? glass.PANES'));
    // The metal flows out and back along a cosine, so the last frame meets the first and the loop has no cut.
    const many = name.startsWith('banner') ? N : 1;
    for (let i = 0; i < many; i++) { await ev(`at(${20 + 4.2 * (1 - Math.cos(2 * Math.PI * i / N))})`); await shot(`${name}-${String(i).padStart(3, '0')}`); }
    console.log(name);
  }
  for (const [name, a] of Object.entries(cards)) { await show(800, 600, 1.25, card(...a)); await wait(150); await shot('card-' + name); }
  for (const [name, a] of Object.entries(pills)) for (const light of [0, 1]) { await show(500, 100, 3, pill(...a, light)); const r = await ev(`(()=>{const r=document.querySelector('#p').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()`); await shot(`pill-${name}-${light ? 'light' : 'dark'}`, { x: r[0], y: r[1], width: r[2], height: r[3], scale: 1 }); }
  ws.close();
} finally { chrome.kill(); }
