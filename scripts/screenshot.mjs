// Mid-battle screenshot for reviewing visuals: node scripts/screenshot.mjs <url> <out.png> <facility> [scale]
import { chromium } from '@playwright/test';
const exe = process.env.LOCALAPPDATA + '/ms-playwright/chromium-1228/chrome-win64/chrome.exe';
const [url, out, start, scale] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: exe });
const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: Number(scale || 1) });
p.on('pageerror', (e) => console.log('pageerror', e));
await p.goto(url);
await p.evaluate(async (start) => {
  const st = window.fifteenth.store; st.start(11, start); const g = st.game; g.gold = 3000;
  const { candidateSpots } = await import('/src/core/placement.ts');
  for (const id of ['gatling','gatling','cannon','frost','arc','mortar','wall','gatling','cannon','sniper','tar','bell']) st.act({type:'order', shop:0, machine:id, facility:start});
  for (let i=0;i<14;i++){ if(g.pendingEvent) st.act({type:'chooseEvent',option:0}); else st.act({type:'advance', days:1}); }
  const fs = g.facilities[start];
  for (const m of fs.machines.filter(x=>!x.pos)) { const s = candidateSpots(fs, m, g.day, 0.5); const pick = s[Math.floor(Math.random()*Math.min(6,s.length))]; if (pick) st.act({type:'place', facility:start, machine:m.uid, x:pick.x, y:pick.y}); }
  for (let i=0;i<20 && g.phase!=='battle';i++){ if(g.pendingEvent) st.act({type:'chooseEvent',option:0}); else st.act({type:'advanceToWave'}); }
  st.view.speed = 1;
}, start);
await p.waitForTimeout(9000);
await p.screenshot({ path: out });
console.log(await p.evaluate(() => { const g = window.fifteenth.store.game; const bt = Object.values(g.battles)[0]; return bt ? { t: bt.t, alive: bt.enemies.filter((e) => e.alive).length, spawned: bt.enemies.length } : g.phase; }));
await b.close();
