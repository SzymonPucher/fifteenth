// Mouse and keyboard input for the DOM UI.
import { L } from '../i18n';
import { chooseLanguage } from './language';
import { onKnowledgeClick, onKnowledgeKey, redrawKnowledge } from './knowledge';
import { redrawTitle } from './title';
import { eventDef, facilityDef, itemDef, machineDef } from '../core/content';
import { optionOffered } from '../core/events';
import { ownedFacilities, type Game } from '../core/game';
import { bestFits } from '../core/itemscore';
import { type ItemInstance, type Machine, type Slot } from '../core/types';
import { toggleFullscreen } from './fullscreen';
import { confirmPlace, touchOnly } from './placing';
import { readRun } from './saves';
import { store } from './store';
import { $, PAGE, sel } from './html';

let menuArmedAt = 0;
let startArmed = { id: '', at: 0 };
let waveArmedAt = 0;
let sellAllArmedAt = 0;

function sellItems(uids: number[]): void {
  const g = store.game!;
  const gold = g.gold;
  const count = g.inventory.length;
  for (const uid of uids) store.act({ type: 'sellItem', item: uid }, true);
  sellAllArmedAt = 0;
  sel.item = null;
  const sold = count - g.inventory.length;
  if (sold) store.toast(L(`Sold ${sold} item${sold === 1 ? '' : 's'} for ${g.gold - gold}g`, `Sprzedane rzeczy: ${sold}, za ${g.gold - gold} zł`), 'good');
  else store.toast(L('Nothing could be sold right now', 'Teraz nic nie da się sprzedać'), 'bad');
  store.changed();
}

/** The items the inventory's filter lets through. */
const shownItems = (g: Game): ItemInstance[] => g.inventory.filter((i) => sel.slot === 'all' || itemDef(i.defId).slot === sel.slot);

/** Put the best free item into every slot of a machine that would gain from it. */
function fitBest(uid: number): void {
  const g = store.game!;
  const fs = g.facilities[store.view.facility];
  const m = fs?.machines.find((x) => x.uid === uid);
  if (!m) return;
  let n = 0;
  for (const i of bestFits(m, fs, g.day, g.inventory)) if (store.act({ type: 'equip', facility: fs.id, machine: uid, item: i.uid })) n++;
  if (n) store.toast(L(`Fitted ${n} item${n === 1 ? '' : 's'} to ${machineDef(m.defId).name}`, `${machineDef(m.defId).name}: założone rzeczy: ${n}`), 'good');
}

/** Pickers that change what the panel says. */
export function onChange(ev: Event): void {
  const t = ev.target as HTMLSelectElement;
  if (t.id !== 'sendTo') return;
  sel.sendTo = t.value;
  store.changed();
}

export function onClick(ev: MouseEvent): void {
  const t = (ev.target as HTMLElement).closest('[data-act]') as HTMLElement | null;
  if (!t) return;
  const act = t.dataset.act!;
  const id = t.dataset.id;
  const g = store.game;
  const fid = store.view.facility;
  if (act.startsWith('kb')) { onKnowledgeClick(act, t, ev); return; }
  switch (act) {
    case 'start': {
      const seed = Number((document.getElementById('seed') as HTMLInputElement)?.value) || Date.now() % 1e6;
      const saved = readRun();
      if (saved && saved !== 'unreadable') {
        // A new run takes the place of the saved one, so that takes a second press.
        if (startArmed.id !== id || Date.now() - startArmed.at > 4000) {
          startArmed = { id: id!, at: Date.now() };
          store.toast(L('Press again to give up the saved run and start a new one', 'Naciśnij jeszcze raz, by porzucić zapisaną grę i zacząć nową'), 'bad');
          return;
        }
        store.saveHighScore(saved.game);
      }
      store.start(seed, id!);
      return;
    }
    case 'continue':
      store.resume();
      return;
    case 'lang':
      chooseLanguage(t.dataset.v === 'pl' ? 'pl' : 'en');
      // The title is built once, so it is taken down to be written again; the seed stays.
      redrawTitle();
      redrawKnowledge();
      return;
    case 'newrun':
      store.game = null;
      $('modal').classList.remove('on');
      $('modal').innerHTML = '';
      store.changed();
      return;
    case 'fullscreen':
      toggleFullscreen().catch(() => store.toast(L('This browser does not allow full screen here', 'Ta przeglądarka nie pozwala tu na pełny ekran'), 'bad'));
      return;
    case 'menu':
      if (store.leave()) return;
      // Without a save the run would be lost. Two clicks instead of confirm(), which embedded pages may not show.
      if (Date.now() - menuArmedAt < 4000) { store.saveHighScore(); store.game = null; store.changed(); }
      else { menuArmedAt = Date.now(); store.toast(L('Click the menu again to abandon this run', 'Kliknij menu jeszcze raz, by porzucić tę grę'), 'bad'); }
      return;
  }
  if (!g) return;
  switch (act) {
    case 'speed': store.set({ speed: Number(t.dataset.v) }); break;
    case 'skip': store.act({ type: 'finishTown' }); break;
    case 'day': store.act({ type: 'advance', days: 1 }); break;
    case 'delivery': store.act({ type: 'advanceToDelivery' }); break;
    case 'towave': toWave(); break;
    case 'fac': sel.send = null; store.set({ facility: id!, selected: null, placing: null }); break;
    case 'tab': store.set({ tab: t.dataset.v as never }); break;
    case 'panelfull': store.set({ panelFull: !store.view.panelFull }); break;
    case 'mapfull': store.set({ mapFull: !store.view.mapFull }); break;
    case 'foldbar': store.foldBar(!store.view.barFolded); break;
    case 'order': {
      const ok = store.act({ type: 'order', shop: Number(t.dataset.shop), machine: id!, facility: fid });
      if (ok) store.toast(L(`Ordered ${machineDef(id!).name}.`, `Zamówiono: ${machineDef(id!).name}.`), 'good');
      break;
    }
    case 'cancel': store.act({ type: 'cancelOrder', shop: Number(t.dataset.shop), order: Number(id) }); break;
    case 'buyshop': store.act({ type: 'buyShop' }); break;
    case 'place': store.set({ placing: Number(id), selected: null }); break;
    case 'placenext': placeNext(); break;
    case 'confirmplace': confirmPlace(); break;
    case 'cancelplace': store.set({ placing: null }); break;
    case 'select': store.set({ selected: Number(id) }); break;
    case 'deselect': store.set({ selected: null }); break;
    case 'move': {
      // By touch it starts from where it stood, ready for the arrows.
      const was = g.facilities[fid]?.machines.find((m) => m.uid === Number(id))?.pos;
      const placeAt = was && touchOnly() ? { x: was.x, y: was.y } : null;
      if (store.act({ type: 'unplace', facility: fid, machine: Number(id) })) store.set({ placing: Number(id), placeAt, selected: null });
      break;
    }
    case 'sellmachine': store.act({ type: 'sellMachine', facility: fid, machine: Number(id) }) && store.set({ selected: null }); break;
    case 'sendmode': sel.send = sel.send ? null : new Set(store.view.selected ? [store.view.selected] : []); store.set({ selected: null }); break;
    case 'picksend': if (sel.send && !sel.send.delete(Number(id))) sel.send.add(Number(id)); store.changed(); break;
    case 'sendall': {
      const all = g?.facilities[fid].machines.map((m) => m.uid) ?? [];
      if (sel.send) sel.send = new Set(all.every((u) => sel.send!.has(u)) ? [] : all);
      store.changed();
      break;
    }
    case 'send': {
      const sent = [...(sel.send ?? [])].filter((u) => store.act({ type: 'transfer', from: fid, machine: u, to: sel.sendTo! }, true)).length;
      sel.send = null;
      if (sent) store.toast(L(`${sent} machine${sent === 1 ? '' : 's'} on the way to ${facilityDef(sel.sendTo!).name}.`, `Maszyny w drodze: ${sent} → ${facilityDef(sel.sendTo!).name}.`), 'good');
      store.changed();
      break;
    }
    case 'transfer': {
      const to = (document.getElementById('xferTo') as HTMLSelectElement).value;
      if (store.act({ type: 'transfer', from: fid, machine: Number(id), to })) { store.toast(L(`On its way to ${facilityDef(to).name}.`, `W drodze → ${facilityDef(to).name}.`), 'good'); store.set({ selected: null }); }
      break;
    }
    case 'selitem': {
      const uid = Number(id);
      if (sel.many) {
        if (!sel.many.delete(uid)) sel.many.add(uid);
      } else sel.item = sel.item === uid ? null : uid;
      store.changed();
      break;
    }
    case 'pickmode': sel.many = sel.many ? null : new Set(sel.item !== null ? [sel.item] : []); sel.item = null; store.changed(); break;
    case 'pickall': {
      const all = shownItems(g).map((i) => i.uid);
      if (sel.many) sel.many = new Set(all.every((u) => sel.many!.has(u)) ? [] : all);
      store.changed();
      break;
    }
    case 'pickrarity':
      if (sel.many) for (const i of shownItems(g)) if (itemDef(i.defId).rarity === t.dataset.v) sel.many.add(i.uid);
      store.changed();
      break;
    case 'showslot':
      sel.slot = t.dataset.v as typeof sel.slot;
      sel.shown = PAGE;
      if (sel.many) sel.many = new Set();
      if (store.view.selected && sel.slot !== 'town' && sel.slot !== 'all') sel.sort = 'fit';
      if (sel.item !== null && sel.slot !== 'all' && !shownItems(g).some((i) => i.uid === sel.item)) sel.item = null;
      store.set({ tab: 'items' });
      setTimeout(() => document.querySelector('#panel .chips')?.scrollIntoView({ block: 'start' }), 60);
      break;
    case 'sortitems': sel.sort = t.dataset.v as typeof sel.sort; sel.shown = PAGE; store.changed(); break;
    case 'moreitems': sel.shown += PAGE; store.changed(); break;
    case 'setrelic': if (sel.item !== null && store.act({ type: 'setRelic', facility: fid, place: Number(t.dataset.place), item: sel.item })) { sel.item = null; store.toast(L('The relic now works for the whole settlement.', 'Relikwia działa teraz na całą osadę.'), 'good'); } break;
    case 'takerelic': store.act({ type: 'takeRelic', facility: fid, place: Number(t.dataset.place) }); break;
    case 'fitbest': fitBest(Number(id)); break;
    case 'sellpicked': if (sel.many) sellItems([...sel.many]); sel.many = null; break;
    case 'sellall':
      // Selling everything is hard to undo, so it takes a second press.
      if (Date.now() - sellAllArmedAt < 4000) sellItems(shownItems(g).map((i) => i.uid));
      else { sellAllArmedAt = Date.now(); store.toast(L(`Press again to sell all ${shownItems(g).length} items`, `Naciśnij jeszcze raz, by sprzedać wszystko (${shownItems(g).length})`), 'bad'); }
      break;
    case 'equip': {
      const uid = Number(id);
      if (store.view.selected && store.act({ type: 'equip', facility: fid, machine: store.view.selected, item: uid })) sel.item = null;
      store.changed();
      break;
    }
    case 'unequip': if (store.view.selected) store.act({ type: 'unequip', facility: fid, machine: store.view.selected, slot: t.dataset.slot as Slot }); break;
    case 'sellitem': store.act({ type: 'sellItem', item: Number(id) }); sel.item = null; store.changed(); break;
    case 'selmarket': sel.market = Number(t.dataset.i); store.changed(); break;
    case 'buyitem': if (store.act({ type: 'buyItem', index: Number(t.dataset.i) })) { sel.market = null; store.toast(L('Bought. It waits in your items.', 'Kupione. Czeka w twoich rzeczach.'), 'good'); } break;
    case 'site': sel.site = id!; store.changed(); break;
    case 'contract': if (store.act({ type: 'buyContract', facility: id! })) store.set({ facility: id!, tab: 'build' }); break;
    case 'event': store.act({ type: 'chooseEvent', option: Number(t.dataset.i) }); break;
    case 'closeoutcome': store.set({ showOutcome: false }); break;
    case 'closereport': store.set({ showReport: false }); break;
  }
}

function toWave(): void {
  const g = store.game!;
  const unplaced = ownedFacilities(g).reduce((a, f) => a + f.machines.filter((m) => !m.pos).length, 0);
  // Warn once instead of confirm(): a second press within a few seconds goes ahead.
  if (unplaced && Date.now() - waveArmedAt > 4000) {
    waveArmedAt = Date.now();
    store.toast(L(`${unplaced} machine(s) still wait in a depot. Press again to skip to the 15th anyway.`, `Maszyny w składzie: ${unplaced}. Naciśnij jeszcze raz, by mimo to przejść do piętnastego.`), 'bad');
    return;
  }
  store.set({ panelFull: false });
  store.act({ type: 'advanceToWave' });
}

function placeNext(): void {
  const g = store.game!;
  const fs = g.facilities[store.view.facility];
  const m = fs?.machines.find((x) => !x.pos);
  if (m) store.set({ placing: m.uid, selected: null });
  else store.toast(L('Nothing waiting to be placed here.', 'Nic tu nie czeka na postawienie.'), 'info');
}

export function onKey(ev: KeyboardEvent): void {
  const g = store.game;
  if (!g) { onKnowledgeKey(ev); return; }
  if ((ev.target as HTMLElement).tagName === 'INPUT') return;
  if (g.pendingEvent && g.phase === 'planning' && /^[1-6]$/.test(ev.key)) {
    // The number is the button's place in the list; options that are not offered are not counted.
    const offered = eventDef(g.pendingEvent.defId).options.flatMap((o, i) => (optionOffered(g, o) ? [i] : []));
    const option = offered[Number(ev.key) - 1];
    if (option !== undefined) store.act({ type: 'chooseEvent', option });
    return;
  }
  if (g.outcome && store.view.showOutcome && g.phase === 'planning') {
    if (['Enter', ' ', 'Escape'].includes(ev.key)) { ev.preventDefault(); store.set({ showOutcome: false }); }
    return;
  }
  const battle = g.phase === 'battle';
  switch (ev.key) {
    case ' ':
      ev.preventDefault();
      if (battle) store.set({ speed: store.view.speed === 0 ? 1 : 0 });
      else if (store.view.showReport) store.set({ showReport: false });
      else store.act({ type: 'advanceToDelivery' });
      break;
    case 'Enter': if (store.view.placeAt) { ev.preventDefault(); confirmPlace(); } else if (!battle && !store.view.showReport) toWave(); else if (store.view.showReport && g.phase !== 'gameover') store.set({ showReport: false }); break;
    case 'n': case 'N': if (!battle) store.act({ type: 'advance', days: 1 }); break;
    case 'p': case 'P': placeNext(); break;
    case 'Escape': store.set({ placing: null, selected: null, panelFull: false, mapFull: false }); break;
    case 'Delete': if (store.view.selected && !battle) store.act({ type: 'sellMachine', facility: store.view.facility, machine: store.view.selected }) && store.set({ selected: null }); break;
    case '0': case '1': case '2': case '3': case '4': if (battle) store.set({ speed: [0, 1, 2, 4, 8][Number(ev.key)] }); break;
    case 'q': case 'Q': case 'e': case 'E': {
      const list = ownedFacilities(g).map((f) => f.id);
      const i = list.indexOf(store.view.facility);
      const ni = (i + (ev.key.toLowerCase() === 'e' ? 1 : list.length - 1)) % list.length;
      store.set({ facility: list[ni], selected: null, placing: null });
      break;
    }
  }
}

export type { Machine };
