// Placing a machine by touch: a tap only shows it there, four arrows move it step by step, a button puts it down.
// A mouse still places with one click, since the machine follows the pointer and nothing covers it.
import { L } from '../i18n';
import { facilityDef, machineDef } from '../core/content';
import { checkPlacement, type PlaceCheck } from '../core/placement';
import type { Machine } from '../core/types';
import { store } from './store';
import { esc, put } from './html';

/** The arrows follow the map's own axes, so a machine slides along its neighbours and along the road. */
const ARROWS = [
  { dx: -1, dy: 0, sign: '↖', name: ['up left', 'w lewo w górę'] },
  { dx: 0, dy: -1, sign: '↗', name: ['up right', 'w prawo w górę'] },
  { dx: 0, dy: 1, sign: '↙', name: ['down left', 'w lewo w dół'] },
  { dx: 1, dy: 0, sign: '↘', name: ['down right', 'w prawo w dół'] },
];
const HOLD_AFTER = 350;
const HOLD_EVERY = 80;
/** A long hold goes faster after this many steps. */
const HOLD_FAST = 12;

export const round = (v: number): number => Math.round(v * 10) / 10;

export const touchOnly = (): boolean => matchMedia('(hover: none) and (pointer: coarse)').matches;

/** Fields one press of an arrow moves the machine; the map sets it, larger when it is zoomed far out. */
let step = 0.1;
export function setStep(fields: number): void {
  step = fields;
}

export function placingMachine(): Machine | null {
  const uid = store.view.placing;
  return (uid && store.game?.facilities[store.view.facility]?.machines.find((m) => m.uid === uid)) || null;
}

/** Whether the machine being placed may stand here. A road machine snaps to the road. */
export function checkAt(x: number, y: number): PlaceCheck | null {
  const g = store.game;
  const m = placingMachine();
  return g && m ? checkPlacement(g.facilities[store.view.facility], m, x, y, g.day, g.battles[store.view.facility]) : null;
}

/** Show the machine here without placing it. */
export function previewAt(x: number, y: number): void {
  const { width, height } = facilityDef(store.view.facility).map;
  const c = checkAt(round(Math.max(0, Math.min(width, x))), round(Math.max(0, Math.min(height, y))));
  if (c) store.set({ placeAt: { x: c.x, y: c.y } });
}

function nudge(dx: number, dy: number): void {
  const at = store.view.placeAt;
  if (at) previewAt(at.x + dx * step, at.y + dy * step);
}

/** Put the machine down, then go on with the next waiting one of the same type for quick building. */
export function placeHere(x: number, y: number): void {
  const m = placingMachine();
  if (!m || !store.act({ type: 'place', facility: store.view.facility, machine: m.uid, x, y })) return;
  const next = store.game!.facilities[store.view.facility].machines.find((o) => !o.pos && o.defId === m.defId);
  store.set({ placing: next ? next.uid : null, selected: next ? null : m.uid });
}

export function confirmPlace(): void {
  const at = store.view.placeAt;
  if (at) placeHere(at.x, at.y);
}

/** The arrow buttons stay in the page between renders, so that one can be held down. */
export function mountArrows(): void {
  const box = document.getElementById('nudge')!;
  box.innerHTML = ARROWS.map((a, i) => `<button class="btn" data-i="${i}" aria-label="${L('Move', 'Przesuń')} ${L(a.name[0], a.name[1])}">${a.sign}</button>`).join('');
  let timer = 0;
  const stop = (): void => clearTimeout(timer);
  const arrowOf = (ev: Event) => ARROWS[Number((ev.target as HTMLElement).closest('button')?.dataset.i ?? -1)];
  box.addEventListener('pointerdown', (ev) => {
    const a = arrowOf(ev);
    if (!a || ev.button !== 0) return;
    stop();
    nudge(a.dx, a.dy);
    let n = 0;
    const again = (): void => {
      if (!store.view.placeAt) return;
      const k = ++n > HOLD_FAST ? 3 : 1;
      nudge(a.dx * k, a.dy * k);
      timer = window.setTimeout(again, HOLD_EVERY);
    };
    timer = window.setTimeout(again, HOLD_AFTER);
  });
  // The arrow moves with the machine from under the finger, so only lifting the finger ends a hold.
  for (const e of ['pointerup', 'pointercancel', 'blur']) window.addEventListener(e, stop);
  box.addEventListener('contextmenu', (ev) => ev.preventDefault());
  box.addEventListener('click', (ev) => {
    const a = arrowOf(ev);
    if (a && ev.detail === 0) nudge(a.dx, a.dy); // pressed from the keyboard
  });
}

/** Half an arrow button (23 px) plus a touch margin so a stray tap beside an arrow does not jump the machine there. */
export const ARROW_DEADZONE = 23 + 34;

/** Where the arrows are currently laid out on the map canvas, in layout pixels. */
let arrowsAt: { x: number; y: number; size: number } | null = null;

/** Set the arrows around the machine: its middle and its size on screen, in layout pixels. Null hides them. */
export function layArrows(at: { x: number; y: number; size: number } | null): void {
  arrowsAt = at;
  const box = document.getElementById('nudge')!;
  box.classList.toggle('on', !!at);
  if (!at) return;
  const { x, y } = reach(at.size);
  box.style.transform = `translate(${at.x}px, ${at.y}px)`;
  box.querySelectorAll('button').forEach((b, i) => {
    const a = ARROWS[i];
    b.style.transform = `translate(-50%, -50%) translate(${(a.dx - a.dy) * x}px, ${(a.dx + a.dy) * y}px)`;
    b.ariaLabel = `${L('Move', 'Przesuń')} ${L(a.name[0], a.name[1])}`; // the language may have changed since they were made
  });
}

/** How far from the machine's middle the arrows' middles are. */
export const reach = (size: number): { x: number; y: number } => ({ x: size * 16 + 38, y: size * 8 + 30 });

/** Whether a tap at `(x, y)` in layout pixels falls in the deadzone around the machine and its arrows. */
export function nearArrows(x: number, y: number, at = store.view.placeAt ? arrowsAt : null): boolean {
  if (!at) return false;
  const r = reach(at.size);
  const dx = Math.max(0, Math.abs(x - at.x) - r.x);
  const dy = Math.max(0, Math.abs(y - at.y) - r.y);
  return Math.hypot(dx, dy) <= ARROW_DEADZONE;
}

export function renderPlaceBar(): void {
  const bar = document.getElementById('placebar')!;
  const m = store.game && store.game.phase !== 'gameover' ? placingMachine() : null;
  const at = store.view.placeAt;
  const show = !!m && (!!at || touchOnly());
  bar.classList.toggle('on', show);
  if (!show) {
    put(bar, '');
    return;
  }
  const d = machineDef(m!.defId);
  const c = at && checkAt(at.x, at.y);
  const where = d.placement === 'on' ? L('on the road', 'na drodze') : L('beside the road', 'obok drogi');
  const text = !c ? L(`Tap the map ${where}, then adjust with the arrows.`, `Stuknij mapę ${where}, potem popraw strzałkami.`) : c.ok ? L('Adjust with the arrows, then confirm.', 'Popraw strzałkami i zatwierdź.') : `${c.reason}.`;
  put(bar, `<div class="grow"><b>${esc(d.name)}</b><div class="${c && !c.ok ? 'bad' : 'muted'}">${esc(text)}</div></div>
    <button class="btn" data-act="cancelplace">${L('Cancel', 'Anuluj')}</button>
    <button class="btn primary" data-act="confirmplace" ${c?.ok ? '' : 'disabled'}>${L('Confirm', 'Zatwierdź')}</button>`);
}
