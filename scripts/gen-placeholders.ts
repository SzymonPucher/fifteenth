// Generates SVG placeholder art for every machine, enemy, boss, item slot, rarity frame and UI icon.
// Silhouette first, dark outline, at most three tones, shared palette, no text, no external refs.
// Usage: npx tsx scripts/gen-placeholders.ts
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import machines from '../src/data/machines.json';
import enemies from '../src/data/enemies.json';
import { PALETTE as P, RARITY_COLORS } from '../src/ui/palette';

const OUT = new URL('../public/assets/', import.meta.url);
mkdirSync(OUT, { recursive: true });
const OL = P.ink;
const SW = 6;

function svg(body: string, defs = '', size = 256): string {
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${size} ${size}" width="${size}" height="${size}">${defs ? `<defs>${defs}</defs>` : ''}${body}</svg>`;
}
const grad = (id: string, a: string, b: string) => `<linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
const stroke = `stroke="${OL}" stroke-width="${SW}" stroke-linejoin="round" stroke-linecap="round"`;

function shade(hex: string, k: number): string {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.max(0, Math.min(255, Math.round(((n >> 16) & 255) * k)));
  const g = Math.max(0, Math.min(255, Math.round(((n >> 8) & 255) * k)));
  const b = Math.max(0, Math.min(255, Math.round((n & 255) * k)));
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`;
}

// Isometric plinth that every machine stands on.
function plinth(w = 150, color = P.slate700): string {
  const cx = 128, cy = 200, h = w / 2;
  return `<path d="M${cx - w / 2} ${cy} L${cx} ${cy - h / 2} L${cx + w / 2} ${cy} L${cx} ${cy + h / 2} Z" fill="${color}" ${stroke}/>` +
    `<path d="M${cx - w / 2} ${cy} L${cx - w / 2} ${cy + 12} L${cx} ${cy + h / 2 + 12} L${cx + w / 2} ${cy + 12} L${cx + w / 2} ${cy} L${cx} ${cy + h / 2} Z" fill="${shade(color, 0.6)}" ${stroke}/>`;
}

type MDraw = (c: { main: string; acc: string; v: number; id: string }) => string;

// v = variant index 0..3; changes details so variants read differently.
const MACHINE_DRAW: Record<string, MDraw> = {
  cannon: ({ main, acc, v }) => {
    const len = v === 1 ? 110 : 80;
    const barrels = v === 2 ? [-14, 14] : [0];
    const bore = v === 3 ? 30 : 20;
    return plinth(v === 3 ? 170 : 150) + `<rect x="88" y="128" width="80" height="54" rx="10" fill="${main}" ${stroke}/>` +
      barrels.map((o) => `<rect x="${128 + o - bore / 2}" y="${142 - len}" width="${bore}" height="${len}" rx="6" fill="${shade(main, 0.75)}" ${stroke} transform="rotate(35 128 142)"/>`).join('') +
      `<circle cx="128" cy="150" r="16" fill="${acc}" ${stroke}/>`;
  },
  gatling: ({ main, acc, v }) => {
    const n = v === 1 ? 8 : 6;
    const r = v === 2 ? 34 : 26;
    let b = plinth(v === 2 ? 160 : 140) + `<rect x="98" y="130" width="60" height="50" rx="8" fill="${main}" ${stroke}/>`;
    b += `<g transform="rotate(-25 128 120)">`;
    for (let i = 0; i < n; i++) b += `<rect x="${110 + (i % 3) * 12}" y="${50 + Math.floor(i / 3) * 6}" width="10" height="80" rx="4" fill="${shade(main, 0.7)}" ${stroke}/>`;
    b += `<rect x="100" y="110" width="56" height="${r}" rx="10" fill="${acc}" ${stroke}/></g>`;
    if (v === 3) b += `<circle cx="70" cy="70" r="14" fill="${P.rustLight}" ${stroke}/>`;
    return b;
  },
  mortar: ({ main, acc, v }) => {
    const r = v === 1 ? 46 : v === 2 ? 30 : 38;
    let b = plinth(170) + `<ellipse cx="128" cy="160" rx="62" ry="28" fill="${shade(main, 0.7)}" ${stroke}/>`;
    b += `<path d="M${128 - r} 160 L${128 - r * 0.7} ${100 - r * 0.6} L${128 + r * 0.7} ${100 - r * 0.6} L${128 + r} 160 Z" fill="${main}" ${stroke}/>`;
    b += `<ellipse cx="128" cy="${100 - r * 0.6}" rx="${r * 0.7}" ry="12" fill="${OL}"/>`;
    if (v === 3) b += `<path d="M110 ${70 - r * 0.6} q18 -30 36 0" fill="${P.rust}" ${stroke}/>`;
    if (v === 2) b += `<ellipse cx="80" cy="150" rx="18" ry="12" fill="${acc}" ${stroke}/><ellipse cx="176" cy="150" rx="18" ry="12" fill="${acc}" ${stroke}/>`;
    return b + `<rect x="118" y="150" width="20" height="20" fill="${acc}" ${stroke}/>`;
  },
  arc: ({ main, acc, v }) => {
    const h = v === 2 ? 140 : 120;
    let b = plinth(130) + `<path d="M108 190 L118 ${190 - h} L138 ${190 - h} L148 190 Z" fill="${main}" ${stroke}/>`;
    for (let i = 0; i < 3; i++) b += `<ellipse cx="128" cy="${170 - i * 30}" rx="${34 - i * 4}" ry="9" fill="${shade(acc, 0.8)}" ${stroke}/>`;
    b += `<circle cx="128" cy="${190 - h - 8}" r="${v === 1 ? 26 : 20}" fill="${P.tealLight}" ${stroke}/>`;
    if (v === 3) b += `<path d="M90 60 l20 10 l-12 8 l22 12" fill="none" stroke="${P.frost}" stroke-width="5"/>`;
    return b;
  },
  frost: ({ main, acc, v }) => {
    const s = v === 2 ? 1.25 : 1;
    let b = plinth(140 * s) + `<path d="M${128 - 40 * s} 175 L${128 - 30 * s} 110 L${128 + 30 * s} 110 L${128 + 40 * s} 175 Z" fill="${main}" ${stroke}/>`;
    b += `<path d="M128 ${40 - (s - 1) * 30} L${128 + 34 * s} 95 L128 ${120} L${128 - 34 * s} 95 Z" fill="${P.frost}" ${stroke}/>`;
    if (v === 3) b += `<path d="M128 40 L128 120 M98 80 L158 80" stroke="${OL}" stroke-width="4"/>`;
    if (v === 1) b += `<circle cx="128" cy="85" r="10" fill="${acc}" ${stroke}/>`;
    return b;
  },
  sniper: ({ main, acc, v }) => {
    const len = v === 2 ? 170 : 150;
    let b = plinth(110) + `<path d="M100 195 L128 150 L156 195" fill="none" ${stroke}/>`;
    b += `<rect x="40" y="118" width="${len}" height="16" rx="6" fill="${main}" ${stroke} transform="rotate(-18 128 126)"/>`;
    b += `<rect x="112" y="98" width="34" height="18" rx="5" fill="${acc}" ${stroke} transform="rotate(-18 128 126)"/>`;
    if (v === 3) b += `<path d="M150 40 L150 90" ${stroke}/><path d="M150 40 L190 52 L150 64 Z" fill="${P.rust}" ${stroke}/>`;
    if (v === 1) b += `<rect x="60" y="150" width="36" height="30" fill="${P.umber500}" ${stroke}/>`;
    return b;
  },
  antiair: ({ main, acc, v }) => {
    let b = plinth(v === 2 ? 170 : 140) + `<rect x="94" y="135" width="68" height="45" rx="8" fill="${main}" ${stroke}/>`;
    const barrels = v === 1 ? [0] : [-12, 12];
    b += barrels.map((o) => `<rect x="${122 + o}" y="40" width="${v === 1 ? 20 : 12}" height="100" rx="5" fill="${shade(main, 0.75)}" ${stroke} transform="rotate(12 128 140)"/>`).join('');
    b += `<circle cx="128" cy="140" r="14" fill="${acc}" ${stroke}/>`;
    if (v === 3) b += `<rect x="70" y="150" width="20" height="20" fill="${P.ochre}" ${stroke}/>`;
    return b;
  },
  wall: ({ main, v }) => {
    const h = v === 1 ? 70 : v === 3 ? 90 : 60;
    const c = v === 2 ? P.umber500 : v === 3 ? P.slate400 : main;
    let b = `<path d="M30 ${200 - h} L128 ${150 - h} L226 ${200 - h} L226 200 L128 250 L30 200 Z" fill="${shade(c, 0.7)}" ${stroke}/>`;
    b += `<path d="M30 ${200 - h} L128 ${150 - h} L226 ${200 - h} L128 ${250 - h} Z" fill="${c}" ${stroke}/>`;
    if (v === 2) for (let i = 0; i < 6; i++) b += `<path d="M${48 + i * 32} ${210 - h + (i < 3 ? i * 16 : (5 - i) * 16) - 30} l8 -30 l8 30" fill="${P.umber700}" ${stroke}/>`;
    if (v === 3) b += `<circle cx="80" cy="${200 - h / 2}" r="6" fill="${OL}"/><circle cx="176" cy="${200 - h / 2}" r="6" fill="${OL}"/>`;
    return b;
  },
  spiked: ({ main, v }) => {
    let b = `<path d="M30 160 L128 110 L226 160 L226 190 L128 240 L30 190 Z" fill="${shade(main, 0.7)}" ${stroke}/>`;
    const n = v === 1 ? 9 : 6;
    for (let i = 0; i < n; i++) {
      const x = 40 + (i * 176) / (n - 1);
      const y = x < 128 ? 160 - (x - 30) * 0.5 : 110 + (x - 128) * 0.5;
      b += `<path d="M${x - 10} ${y + 10} L${x} ${y - 60} L${x + 10} ${y + 10} Z" fill="${P.slate400}" ${stroke}/>`;
    }
    if (v === 2) b += `<circle cx="128" cy="130" r="50" fill="none" stroke="${P.rust}" stroke-width="10"/>`;
    return b;
  },
  gate: ({ main, v }) => {
    let b = `<path d="M50 70 L50 210 M206 70 L206 210" ${stroke}/><rect x="40" y="60" width="20" height="150" fill="${P.umber500}" ${stroke}/><rect x="196" y="60" width="20" height="150" fill="${P.umber500}" ${stroke}/>`;
    b += `<rect x="60" y="80" width="136" height="120" fill="${main}" ${stroke}/>`;
    for (let i = 1; i < 4; i++) b += `<line x1="${60 + i * 34}" y1="80" x2="${60 + i * 34}" y2="200" stroke="${OL}" stroke-width="5"/>`;
    if (v === 1) for (let i = 0; i < 4; i++) b += `<path d="M${70 + i * 34} 200 l8 20 l8 -20" fill="${P.slate400}" ${stroke}/>`;
    if (v === 2) b += `<path d="M60 200 q68 30 136 0" fill="${P.teal}" ${stroke}/>`;
    if (v === 3) b += `<path d="M110 40 q18 -30 36 0 l6 24 h-48 Z" fill="${P.ochre}" ${stroke}/>`;
    return b;
  },
  scarecrow: ({ main, acc, v }) => {
    let b = `<line x1="128" y1="60" x2="128" y2="230" ${stroke}/><line x1="70" y1="110" x2="186" y2="110" ${stroke}/>`;
    b += `<path d="M98 110 L158 110 L150 190 L106 190 Z" fill="${v === 1 ? P.slate400 : main}" ${stroke}/>`;
    b += `<circle cx="128" cy="80" r="26" fill="${acc}" ${stroke}/><path d="M96 62 L128 30 L160 62 Z" fill="${P.umber700}" ${stroke}/>`;
    if (v === 2) b += `<rect x="112" y="140" width="32" height="30" fill="${P.blood}" ${stroke}/>`;
    if (v === 3) b += `<path d="M100 60 l-12 -26 l20 10 l20 -20 l20 20 l20 -10 l-12 26" fill="${P.rust}" ${stroke}/>`;
    return b;
  },
  tar: ({ main, acc, v }) => plinth(150) + `<rect x="80" y="130" width="96" height="50" rx="10" fill="${main}" ${stroke}/>` +
    `<path d="M110 130 L${v === 3 ? 90 : 100} ${v === 3 ? 40 : 60} L${v === 3 ? 130 : 140} ${v === 3 ? 40 : 60} L150 130 Z" fill="${shade(main, 0.7)}" ${stroke}/>` +
    `<ellipse cx="${v === 3 ? 110 : 120}" cy="${v === 3 ? 40 : 60}" rx="22" ry="10" fill="${OL}"/>` +
    `<path d="M70 190 q20 -14 40 0 q20 14 40 0" fill="none" stroke="${v === 2 ? P.ochre : OL}" stroke-width="8"/><circle cx="160" cy="150" r="10" fill="${acc}" ${stroke}/>`,
  magnet: ({ main, acc, v }) => {
    let b = plinth(170) + `<rect x="70" y="140" width="80" height="44" fill="${main}" ${stroke}/>`;
    b += `<path d="M110 150 L180 50 L200 60" fill="none" stroke="${OL}" stroke-width="14"/><path d="M110 150 L180 50 L200 60" fill="none" stroke="${P.ochre}" stroke-width="6"/>`;
    b += `<line x1="200" y1="60" x2="200" y2="${v === 3 ? 110 : 100}" stroke="${OL}" stroke-width="4"/>`;
    b += v === 3 ? `<path d="M180 110 h40 l-6 30 h-28 Z" fill="${acc}" ${stroke}/>` : `<path d="M180 100 a20 20 0 0 0 40 0 l-10 0 a10 10 0 0 1 -20 0 Z" fill="${v === 2 ? P.violet : P.blood}" ${stroke}/>`;
    return b;
  },
  bell: ({ main, acc, v }) => {
    let b = plinth(130) + `<path d="M98 200 L108 70 L148 70 L158 200 Z" fill="${main}" ${stroke}/><path d="M96 70 L128 30 L160 70 Z" fill="${P.umber700}" ${stroke}/>`;
    const bells = v === 1 ? [[112, 110], [144, 110], [128, 140]] : [[128, 115]];
    for (const [x, y] of bells) b += `<path d="M${x - 16} ${y + 16} Q${x - 14} ${y - 14} ${x} ${y - 16} Q${x + 14} ${y - 14} ${x + 16} ${y + 16} Z" fill="${v === 2 ? P.rust : acc}" ${stroke}/>`;
    if (v === 2) b += `<ellipse cx="128" cy="175" rx="26" ry="14" fill="${P.umber500}" ${stroke}/>`;
    return b;
  },
  mines: ({ main, acc, v }) => {
    let b = `<path d="M40 170 L128 125 L216 170 L128 215 Z" fill="${shade(main, 0.8)}" ${stroke}/>`;
    b += `<rect x="96" y="120" width="64" height="40" fill="${P.umber500}" ${stroke}/><path d="M96 120 L128 100 L160 120" fill="${P.umber700}" ${stroke}/>`;
    const n = v === 3 ? 5 : v === 1 ? 2 : 3;
    for (let i = 0; i < n; i++) b += `<circle cx="${70 + i * (116 / Math.max(1, n - 1))}" cy="${185 - (i % 2) * 10}" r="${v === 1 ? 14 : 10}" fill="${v === 2 ? P.frost : acc}" ${stroke}/>`;
    return b;
  },
  mirror: ({ main, v }) => {
    let b = plinth(120) + `<line x1="128" y1="200" x2="128" y2="150" ${stroke}/>`;
    const panes = v === 1 ? [[100, -12], [156, 12]] : v === 2 ? [[110, -8], [146, 8]] : [[128, 0]];
    for (const [x, r] of panes) b += `<path d="M${x - 26} 150 L${x - 26} 60 L${x + 26} 50 L${x + 26} 140 Z" fill="${P.tealLight}" ${stroke} transform="rotate(${r} ${x} 100)"/>`;
    if (v === 3) b += `<path d="M110 70 L140 110 L120 130" fill="none" stroke="${OL}" stroke-width="4"/>`;
    return b + `<rect x="110" y="150" width="36" height="20" fill="${main}" ${stroke}/>`;
  },
  catapult: ({ main, acc, v }) => {
    let b = plinth(170) + `<rect x="70" y="160" width="116" height="22" fill="${main}" ${stroke}/>`;
    b += `<path d="M90 160 L128 110 L166 160" fill="none" ${stroke}/><line x1="128" y1="150" x2="${v === 2 ? 50 : 70}" y2="${v === 2 ? 50 : 70}" stroke="${OL}" stroke-width="12"/>`;
    b += `<circle cx="${v === 2 ? 50 : 70}" cy="${v === 2 ? 50 : 70}" r="${v === 1 ? 14 : 20}" fill="${v === 3 ? P.gold : P.moss}" ${stroke}/>`;
    return b + `<circle cx="80" cy="190" r="12" fill="${acc}" ${stroke}/><circle cx="176" cy="190" r="12" fill="${acc}" ${stroke}/>`;
  },
};

const FAMILY_COLORS: Record<string, [string, string]> = {
  cannon: [P.slate600, P.ochre], gatling: [P.slate600, P.rust], mortar: [P.umber500, P.ochre], arc: [P.slate600, P.teal],
  frost: [P.teal, P.frost], sniper: [P.umber500, P.ochreLight], antiair: [P.slate400, P.rustLight], wall: [P.paperDim, P.ochre],
  spiked: [P.umber500, P.slate400], gate: [P.umber500, P.ochre], scarecrow: [P.ochre, P.paper], tar: [P.umber700, P.ochre],
  magnet: [P.slate600, P.blood], bell: [P.umber500, P.gold], mines: [P.umber500, P.rust], mirror: [P.slate600, P.tealLight],
  catapult: [P.umber500, P.moss],
};

let count = 0;
const famVariants = new Map<string, number>();
for (const m of machines as { id: string; family: string }[]) {
  const v = famVariants.get(m.family) ?? 0;
  famVariants.set(m.family, v + 1);
  const [main, acc] = FAMILY_COLORS[m.family];
  writeFileSync(new URL(`machine_${m.id}.svg`, OUT), svg(MACHINE_DRAW[m.family]({ main, acc, v, id: m.id })));
  count++;
}

// ---------- Enemies ----------
type EDraw = () => string;
const E = (main: string, acc: string, id: string) => grad(`g${id}`, shade(main, 1.25), shade(main, 0.75)) + (acc ? '' : '');
const ENEMY_DRAW: Record<string, [string, string, EDraw]> = {
  orc_raider: [P.moss, P.slate400, () => `<ellipse cx="128" cy="232" rx="54" ry="10" fill="${OL}" opacity="0.4"/><path d="M90 230 L96 150 Q128 120 160 150 L166 230 Z" fill="url(#gorc_raider)" ${stroke}/><circle cx="128" cy="110" r="34" fill="url(#gorc_raider)" ${stroke}/><path d="M112 118 l6 -10 M144 118 l-6 -10" stroke="${OL}" stroke-width="5"/><path d="M170 160 L200 70" ${stroke}/><path d="M190 60 q30 10 20 40 q-20 -6 -30 -30 Z" fill="${P.slate400}" ${stroke}/>`],
  orc_shield: [P.moss, P.ochre, () => `<ellipse cx="128" cy="232" rx="60" ry="10" fill="${OL}" opacity="0.4"/><path d="M90 230 L96 150 Q128 120 160 150 L166 230 Z" fill="url(#gorc_shield)" ${stroke}/><circle cx="140" cy="100" r="30" fill="url(#gorc_shield)" ${stroke}/><rect x="56" y="80" width="80" height="140" rx="16" fill="${P.umber500}" ${stroke}/><circle cx="96" cy="150" r="16" fill="${P.ochre}" ${stroke}/>`],
  elf_skirmisher: [P.tealLight, P.moss, () => `<ellipse cx="128" cy="236" rx="30" ry="8" fill="${OL}" opacity="0.4"/><path d="M116 236 L120 120 L136 120 L140 236 Z" fill="url(#gelf_skirmisher)" ${stroke}/><path d="M128 60 L148 100 L128 124 L108 100 Z" fill="url(#gelf_skirmisher)" ${stroke}/><path d="M150 40 Q200 120 150 200" fill="none" ${stroke}/><line x1="150" y1="40" x2="150" y2="200" stroke="${OL}" stroke-width="3"/>`],
  iron_sentinel: [P.slate400, P.rust, () => `<ellipse cx="128" cy="236" rx="80" ry="12" fill="${OL}" opacity="0.4"/><rect x="58" y="90" width="140" height="140" rx="12" fill="url(#giron_sentinel)" ${stroke}/><rect x="88" y="40" width="80" height="60" rx="8" fill="url(#giron_sentinel)" ${stroke}/><rect x="100" y="62" width="56" height="12" fill="${P.rust}" ${stroke}/><rect x="40" y="110" width="26" height="90" rx="8" fill="${P.slate600}" ${stroke}/><rect x="190" y="110" width="26" height="90" rx="8" fill="${P.slate600}" ${stroke}/>`],
  cinder_wisp: [P.rust, P.ochreLight, () => `<path d="M128 40 Q180 110 160 170 Q150 210 128 216 Q106 210 96 170 Q76 110 128 40 Z" fill="url(#gcinder_wisp)" ${stroke}/><path d="M128 110 Q150 150 140 180 Q128 196 116 180 Q106 150 128 110 Z" fill="${P.ochreLight}" ${stroke}/>`],
  mossback_stagbeast: [P.moss, P.umber500, () => `<ellipse cx="128" cy="236" rx="100" ry="12" fill="${OL}" opacity="0.4"/><path d="M30 150 Q40 100 120 100 Q190 100 200 140 L196 190 L40 190 Z" fill="url(#gmossback_stagbeast)" ${stroke}/><rect x="50" y="180" width="20" height="50" fill="${P.umber500}" ${stroke}/><rect x="170" y="180" width="20" height="50" fill="${P.umber500}" ${stroke}/><circle cx="214" cy="120" r="24" fill="url(#gmossback_stagbeast)" ${stroke}/><path d="M210 100 L196 40 M196 60 L176 46 M220 100 L240 44 M234 62 L252 54" ${stroke} fill="none"/>`],
  sporecap_mite: [P.umber500, P.rust, () => `<ellipse cx="128" cy="210" rx="34" ry="8" fill="${OL}" opacity="0.4"/><rect x="114" y="150" width="28" height="56" rx="8" fill="${P.paper}" ${stroke}/><path d="M76 160 Q128 60 180 160 Z" fill="${P.rust}" ${stroke}/><circle cx="110" cy="130" r="7" fill="${P.paper}"/><circle cx="144" cy="120" r="6" fill="${P.paper}"/>`],
  crab_hermit: [P.teal, P.rust, () => `<ellipse cx="128" cy="230" rx="90" ry="10" fill="${OL}" opacity="0.4"/><path d="M60 190 Q60 90 150 80 Q210 90 200 190 Z" fill="url(#gcrab_hermit)" ${stroke}/><path d="M100 170 Q130 110 170 130" fill="none" stroke="${OL}" stroke-width="5"/><path d="M40 200 L60 170 M216 200 L196 170" ${stroke}/><path d="M24 160 q-10 -30 20 -36 q4 20 -8 30 Z" fill="${P.rust}" ${stroke}/><path d="M232 160 q10 -30 -20 -36 q-4 20 8 30 Z" fill="${P.rust}" ${stroke}/>`],
  ticking_gull: [P.paper, P.ochre, () => `<ellipse cx="128" cy="240" rx="40" ry="6" fill="${OL}" opacity="0.25"/><path d="M128 120 Q70 60 14 90 Q70 100 110 140 Z" fill="url(#gticking_gull)" ${stroke}/><path d="M128 120 Q186 60 242 90 Q186 100 146 140 Z" fill="url(#gticking_gull)" ${stroke}/><ellipse cx="128" cy="140" rx="26" ry="34" fill="${P.paper}" ${stroke}/><circle cx="128" cy="140" r="12" fill="${P.ochre}" ${stroke}/><path d="M128 140 L128 132" stroke="${OL}" stroke-width="3"/><path d="M120 104 L128 92 L136 104 Z" fill="${P.ochre}" ${stroke}/>`],
  hollow_choir: [P.violet, P.paper, () => `<ellipse cx="128" cy="236" rx="44" ry="8" fill="${OL}" opacity="0.4"/><path d="M84 236 Q90 120 128 60 Q166 120 172 236 Z" fill="url(#ghollow_choir)" ${stroke}/><ellipse cx="128" cy="110" rx="18" ry="24" fill="${OL}"/><ellipse cx="128" cy="116" rx="8" ry="10" fill="${P.paper}"/>`],
  gasmoth_shepherd: [P.violet, P.ochreLight, () => `<ellipse cx="128" cy="240" rx="40" ry="6" fill="${OL}" opacity="0.25"/><path d="M128 120 Q40 20 20 120 Q40 170 120 140 Z" fill="url(#ggasmoth_shepherd)" ${stroke}/><path d="M128 120 Q216 20 236 120 Q216 170 136 140 Z" fill="url(#ggasmoth_shepherd)" ${stroke}/><ellipse cx="128" cy="130" rx="18" ry="44" fill="${P.umber500}" ${stroke}/><line x1="128" y1="170" x2="128" y2="200" ${stroke}/><circle cx="128" cy="212" r="16" fill="${P.ochreLight}" ${stroke}/>`],
  rust_leech: [P.rust, P.blood, () => `<ellipse cx="128" cy="220" rx="96" ry="10" fill="${OL}" opacity="0.4"/><path d="M30 190 Q60 120 128 150 Q190 180 226 130 Q236 170 200 200 Q140 230 100 200 Q60 180 40 210 Z" fill="url(#grust_leech)" ${stroke}/><circle cx="220" cy="140" r="16" fill="${P.blood}" ${stroke}/><circle cx="220" cy="140" r="6" fill="${OL}"/>`],
  pale_ferryman: [P.paper, P.teal, () => `<ellipse cx="128" cy="236" rx="90" ry="12" fill="${OL}" opacity="0.4"/><path d="M30 196 L226 196 L200 230 L56 230 Z" fill="${P.umber500}" ${stroke}/><path d="M96 196 Q100 90 128 50 Q156 90 160 196 Z" fill="url(#gpale_ferryman)" ${stroke}/><ellipse cx="128" cy="86" rx="14" ry="18" fill="${OL}"/><line x1="176" y1="40" x2="200" y2="230" ${stroke}/><circle cx="70" cy="180" r="12" fill="${P.paperDim}" ${stroke}/><circle cx="190" cy="184" r="12" fill="${P.paperDim}" ${stroke}/>`],
  corpse: [P.paperDim, P.moss, () => `<ellipse cx="128" cy="232" rx="40" ry="8" fill="${OL}" opacity="0.4"/><path d="M100 232 L104 150 Q128 130 156 160 L150 232 Z" fill="url(#gcorpse)" ${stroke}/><circle cx="150" cy="136" r="24" fill="url(#gcorpse)" ${stroke}/><path d="M104 160 L60 190" ${stroke}/>`],
  thornmantle_oktal: [P.moss, P.blood, () => `<ellipse cx="128" cy="236" rx="110" ry="14" fill="${OL}" opacity="0.4"/>` + [0, 1, 2, 3, 4, 5].map((i) => `<path d="M128 170 Q${30 + i * 40} ${200 + (i % 2) * 20} ${16 + i * 45} ${230 - (i % 3) * 10}" fill="none" stroke="${OL}" stroke-width="22" stroke-linecap="round"/><path d="M128 170 Q${30 + i * 40} ${200 + (i % 2) * 20} ${16 + i * 45} ${230 - (i % 3) * 10}" fill="none" stroke="${P.moss}" stroke-width="12" stroke-linecap="round"/>`).join('') + `<ellipse cx="128" cy="120" rx="80" ry="72" fill="url(#gthornmantle_oktal)" ${stroke}/><circle cx="100" cy="100" r="12" fill="${P.blood}" ${stroke}/><circle cx="156" cy="100" r="12" fill="${P.blood}" ${stroke}/><path d="M70 60 L60 20 L90 50 M186 60 L196 20 L166 50" ${stroke} fill="${P.umber500}"/><rect x="150" y="130" width="70" height="20" rx="8" fill="${P.slate600}" ${stroke} transform="rotate(-20 150 140)"/>`],
  glasshorn_serpent: [P.tealLight, P.paper, () => `<ellipse cx="128" cy="236" rx="110" ry="12" fill="${OL}" opacity="0.4"/><path d="M20 210 Q60 140 120 190 Q180 240 210 160 Q230 100 180 80" fill="none" stroke="${OL}" stroke-width="48" stroke-linecap="round"/><path d="M20 210 Q60 140 120 190 Q180 240 210 160 Q230 100 180 80" fill="none" stroke="url(#gglasshorn_serpent)" stroke-width="34" stroke-linecap="round"/><path d="M150 80 Q170 40 214 60 Q210 100 170 104 Z" fill="url(#gglasshorn_serpent)" ${stroke}/><path d="M176 56 L196 6 L200 60 Z" fill="${P.paper}" ${stroke}/><circle cx="190" cy="78" r="6" fill="${OL}"/><path d="M60 160 l10 -20 l8 22 M100 186 l10 -22 l8 24" fill="${P.paper}" ${stroke}/>`],
  hollow_bellwether: [P.violet, P.gold, () => `<ellipse cx="128" cy="236" rx="100" ry="12" fill="${OL}" opacity="0.4"/><path d="M40 200 Q40 110 128 100 Q216 110 216 200 Z" fill="url(#ghollow_bellwether)" ${stroke}/><rect x="60" y="190" width="22" height="40" fill="${P.umber700}" ${stroke}/><rect x="174" y="190" width="22" height="40" fill="${P.umber700}" ${stroke}/><circle cx="128" cy="86" r="40" fill="url(#ghollow_bellwether)" ${stroke}/><path d="M92 70 Q60 60 70 100 Q84 96 92 84 M164 70 Q196 60 186 100 Q172 96 164 84" fill="${P.paperDim}" ${stroke}/><path d="M104 150 Q106 116 128 114 Q150 116 152 150 Z" fill="${P.gold}" ${stroke}/>`],
  frostbound_stag_king: [P.frost, P.teal, () => `<ellipse cx="128" cy="240" rx="110" ry="12" fill="${OL}" opacity="0.4"/><path d="M24 160 Q30 110 120 110 Q200 110 210 150 L206 196 L34 196 Z" fill="url(#gfrostbound_stag_king)" ${stroke}/><rect x="44" y="186" width="22" height="50" fill="${P.teal}" ${stroke}/><rect x="174" y="186" width="22" height="50" fill="${P.teal}" ${stroke}/><circle cx="216" cy="120" r="28" fill="url(#gfrostbound_stag_king)" ${stroke}/><path d="M206 96 L180 20 M190 46 L150 30 M186 36 L170 4 M226 96 L250 20 M244 44 L256 30" ${stroke} fill="none"/><path d="M196 92 L206 76 L216 90 L226 74 L236 92 Z" fill="${P.gold}" ${stroke}/>`],
};

for (const e of enemies as { id: string }[]) {
  const [main, acc, draw] = ENEMY_DRAW[e.id];
  writeFileSync(new URL(`enemy_${e.id}.svg`, OUT), svg(draw(), E(main, acc, e.id)));
  count++;
}

// ---------- Item slots, rarity frames, UI icons ----------
const SLOT_DRAW: Record<string, string> = {
  weapon: `<path d="M60 196 L170 86 L196 60 L190 96 L84 210 Z" fill="${P.slate400}" ${stroke}/><path d="M60 170 L86 196" ${stroke}/><rect x="40" y="190" width="30" height="30" rx="6" fill="${P.umber500}" ${stroke}/>`,
  core: `<circle cx="128" cy="128" r="70" fill="${P.ochre}" ${stroke}/>` + Array.from({ length: 8 }, (_, i) => `<rect x="118" y="30" width="20" height="30" fill="${P.ochre}" ${stroke} transform="rotate(${i * 45} 128 128)"/>`).join('') + `<circle cx="128" cy="128" r="26" fill="${P.umber700}" ${stroke}/>`,
  plating: `<path d="M128 36 L206 70 Q206 170 128 222 Q50 170 50 70 Z" fill="${P.slate400}" ${stroke}/><path d="M128 70 L128 190" stroke="${OL}" stroke-width="5"/>`,
  sensor: `<ellipse cx="128" cy="128" rx="90" ry="54" fill="${P.paper}" ${stroke}/><circle cx="128" cy="128" r="36" fill="${P.teal}" ${stroke}/><circle cx="128" cy="128" r="14" fill="${OL}"/>`,
  power: `<path d="M146 30 L70 140 L122 140 L104 226 L190 106 L136 106 Z" fill="${P.ochreLight}" ${stroke}/>`,
};
for (const [k, body] of Object.entries(SLOT_DRAW)) { writeFileSync(new URL(`slot_${k}.svg`, OUT), svg(body)); count++; }
for (const [k, c] of Object.entries(RARITY_COLORS)) {
  if (k === 'scrap') continue;
  const gems = { common: 0, uncommon: 1, rare: 2, epic: 3, legendary: 4 }[k] ?? 0;
  let b = `<rect x="14" y="14" width="228" height="228" rx="28" fill="none" stroke="${OL}" stroke-width="22"/><rect x="14" y="14" width="228" height="228" rx="28" fill="none" stroke="${c}" stroke-width="12"/>`;
  for (let i = 0; i < gems; i++) b += `<path d="M${40 + i * 22} 236 l8 -10 l8 10 l-8 10 Z" fill="${c}" stroke="${OL}" stroke-width="3"/>`;
  writeFileSync(new URL(`frame_${k}.svg`, OUT), svg(b));
  count++;
}
const ICONS: Record<string, string> = {
  gold: `<circle cx="128" cy="128" r="80" fill="${P.gold}" ${stroke}/><circle cx="128" cy="128" r="52" fill="none" stroke="${shade(P.gold, 0.7)}" stroke-width="10"/>`,
  day: `<rect x="50" y="60" width="156" height="150" rx="14" fill="${P.paper}" ${stroke}/><rect x="50" y="60" width="156" height="40" fill="${P.rust}" ${stroke}/><path d="M90 40 v40 M166 40 v40" ${stroke}/>`,
  winter: `<path d="M128 30 V226 M43 79 L213 177 M43 177 L213 79" stroke="${P.frost}" stroke-width="20" stroke-linecap="round"/><path d="M128 30 V226 M43 79 L213 177 M43 177 L213 79" stroke="${OL}" stroke-width="4"/>`,
  spring: `<path d="M128 220 Q60 150 90 70 Q140 100 128 220 Z" fill="${P.moss}" ${stroke}/><path d="M128 220 Q190 160 180 90 Q130 120 128 220 Z" fill="${shade(P.moss, 1.2)}" ${stroke}/>`,
  summer: `<circle cx="128" cy="128" r="56" fill="${P.ochreLight}" ${stroke}/>` + Array.from({ length: 8 }, (_, i) => `<path d="M128 20 L140 56 L116 56 Z" fill="${P.ochre}" ${stroke} transform="rotate(${i * 45} 128 128)"/>`).join(''),
  autumn: `<path d="M128 30 L150 90 L210 80 L176 130 L220 170 L156 170 L128 226 L100 170 L36 170 L80 130 L46 80 L106 90 Z" fill="${P.rust}" ${stroke}/>`,
  base: `<path d="M40 200 L40 110 L128 50 L216 110 L216 200 Z" fill="${P.umber500}" ${stroke}/><rect x="104" y="140" width="48" height="60" fill="${P.ink}"/><path d="M128 50 L128 14 L170 26 L128 38" fill="${P.rust}" ${stroke}/>`,
  facility: `<rect x="40" y="110" width="176" height="100" fill="${P.slate600}" ${stroke}/><path d="M40 110 L80 70 L120 110 L160 70 L200 110" fill="${P.slate400}" ${stroke}/><rect x="170" y="40" width="26" height="70" fill="${P.umber500}" ${stroke}/>`,
};
for (const [k, body] of Object.entries(ICONS)) { writeFileSync(new URL(`icon_${k}.svg`, OUT), svg(body)); count++; }

// Manifest of final art (PNG/WebP). Empty until the art pass; the loader falls back to SVG.
const manifestUrl = new URL('manifest.json', OUT);
if (!existsSync(manifestUrl)) writeFileSync(manifestUrl, JSON.stringify({ final: {} }, null, 1));
console.log(`wrote ${count} SVG placeholders`);
