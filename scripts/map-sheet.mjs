// Top-down sheet of every facility map for a quick visual check: node scripts/map-sheet.mjs src/data/facilities.json <out-prefix>
// Writes <out-prefix>.html and <out-prefix>.png. Set CHROME to a Chromium binary if Playwright has none of its own.
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium } from '@playwright/test';
const list = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const col = { water:'#2f4a52', reeds:'#4d6a52', ruins:'#5a5650', highground:'#7a735f', rock:'#2f2c2a', ridge:'#7c9097', ice:'#9fb6bb', snow:'#d0dade', crystal:'#5d5072', gears:'#4a4136', scrap:'#6a5040', dune:'#9a7a5a', lava:'#b04a22', bones:'#cfc3a8', trees:'#2f4d2a', mushrooms:'#7a4f80', canyon:'#5b4d44', fog:'#9a96b6' };
const S = 9;
const svgs = list.map(f => { const m=f.map; return `<div><b>${f.id}</b><br><svg width="${m.width*S}" height="${m.height*S}" style="background:#556"><g transform="scale(${S})">${m.features.map(x=>`<polygon points="${x.poly.map(p=>p.join(',')).join(' ')}" fill="${col[x.kind]}" stroke="${x.buildable?'#fff':'#000'}" stroke-width="0.08"/>`).join('')}<polyline points="${m.path.map(p=>p.join(',')).join(' ')}" fill="none" stroke="#e8d8b0" stroke-width="1.1" stroke-linejoin="round"/><circle cx="${m.path.at(-1)[0]}" cy="${m.path.at(-1)[1]}" r="1" fill="red"/></g></svg></div>`; });
writeFileSync(process.argv[3]+'.html', `<body style="background:#222;color:#ddd;font:12px sans-serif;display:flex;flex-wrap:wrap;gap:10px">${svgs.join('')}</body>`);
const b = await chromium.launch({ executablePath: process.env.CHROME }); const p = await b.newPage({ viewport:{width:1500,height:1000} });
await p.goto('file:///'+process.argv[3]+'.html'); await p.screenshot({ path: process.argv[3]+'.png', fullPage:true }); await b.close();
