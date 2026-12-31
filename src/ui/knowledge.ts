// The knowledge base: all monsters, maps, machines and items, reached from the title screen. It has an address of its
// own (#knowledge/monsters/orc_raider), so the browser's back button and a reload work in it.
import { L } from '../i18n';
import { languageButtons } from './language';
import { esc } from './html';
import { NAMES, NOTES, TABS, addressOf, type Tab } from './knowledge-cards';
import { find, nothing, picks, sectionOf, type Entry, type Picked } from './knowledge-filters';
import { store } from './store';

/** Cards drawn at a time; the next ones come as the reader gets there. */
const PAGE = 60;

let open: { tab: Tab; id: string } | null = null;
const picked: Record<Tab, Picked> = { monsters: nothing(), maps: nothing(), machines: nothing(), items: nothing() };
let shown = PAGE;
let found: Entry[] = [];
/** On phones the filters are folded away until asked for. */
let folded = true;
let page: HTMLElement | null = null;
let watcher: IntersectionObserver | null = null;

/** What the browser keeps for each step of the way, to go back to the same place in the same list. */
interface Kept { picked: Picked; shown: number; y: number; }

const part = <T extends HTMLElement>(sel: string): T => page!.querySelector<T>(sel)!;

function readAddress(): typeof open {
  const m = /^#knowledge(?:\/([a-z]+)(?:\/([\w-]+))?)?$/.exec(location.hash);
  if (!m) return null;
  const tab = TABS.find((t) => t === m[1]) ?? TABS[0];
  return { tab, id: sectionOf(tab).all().some((d) => d.id === m[2]) ? m[2] : '' };
}

/** Some embedded pages do not let the address change; the knowledge base works there without one. */
function toHistory(how: 'pushState' | 'replaceState', kept: { kb: Kept } | null, address: string): void {
  try {
    history[how](kept, '', address);
  } catch {
    /* no history here */
  }
}
function keepPlace(): void {
  if (open && page) toHistory('replaceState', { kb: { picked: picked[open.tab], shown, y: part('.kbbody').scrollTop } }, location.href);
}

export function mountKnowledge(): void {
  window.addEventListener('popstate', fromAddress);
  window.addEventListener('pagehide', keepPlace);
  fromAddress();
}
function fromAddress(): void {
  if (store.game) return;
  open = readAddress();
  const kept = (history.state as { kb?: Kept } | null)?.kb;
  if (open && kept) picked[open.tab] = kept.picked;
  shown = kept?.shown ?? PAGE;
  build(kept?.y);
}

function go(tab: Tab, id = ''): void {
  keepPlace();
  open = { tab, id };
  shown = PAGE;
  toHistory('pushState', null, addressOf(tab, id));
  build();
}

function closeKnowledge(): void {
  if (!open) return;
  open = null;
  toHistory('replaceState', null, location.pathname + location.search);
  build();
  document.querySelector<HTMLElement>('.title [data-act="kbgo"]')?.focus();
}

/** A run has begun: the page and its address go away. */
export function leaveKnowledge(): void {
  if (open || readAddress()) toHistory('replaceState', null, location.pathname + location.search);
  open = null;
  page?.remove();
  page = null;
}

export const knowledgeButton = (): string =>
  `<a class="btn small kbopen" href="${addressOf('monsters')}" data-act="kbgo" data-tab="monsters">${L('Knowledge base', 'Baza wiedzy')}</a>`;

/** Bring it back after the title was drawn again, and keep the title behind it out of reach. */
export function renderKnowledge(): void {
  if (open && !page) build();
  document.querySelector('.title')?.toggleAttribute('inert', !!open);
}

/** Write it again in another language, at the same place. */
export function redrawKnowledge(): void {
  if (page) build(part('.kbbody').scrollTop);
}

const chosen = (p: Picked, group: string, v: string): boolean => !!p.on[group]?.includes(v);

function filters(tab: Tab): string {
  const p = picked[tab];
  const s = sectionOf(tab);
  const select = (attr: string, label: string, options: string): string => `<label class="kbpick"><span>${label}</span><select class="btn small" ${attr}>${options}</select></label>`;
  return `${select('data-order', L('Order', 'Kolejność'), s.orders(p).map((o) => `<option value="${o.v}" ${o.v === p.order ? 'selected' : ''}>${esc(o.label)}</option>`).join(''))}
    ${s.groups().map((g) => (g.list
      ? select(`data-group="${g.id}"`, g.label, `<option value="">${L('any', 'dowolne')}</option>${g.choices.map((c) => `<option value="${c.v}" ${chosen(p, g.id, c.v) ? 'selected' : ''}>${esc(c.label)}</option>`).join('')}`)
      : `<div class="kbpick" role="group" aria-label="${esc(g.label)}"><span>${g.label}</span><div class="chips">${g.choices.map((c) => `<button class="chip ${chosen(p, g.id, c.v) ? 'on' : ''}" data-act="kbpick" data-group="${g.id}" data-v="${c.v}" aria-pressed="${chosen(p, g.id, c.v)}">${esc(c.label)}</button>`).join('')}</div></div>`)).join('')}
    <button class="btn primary kbshow" data-act="kbfold"></button>`;
}

/** Put the page up, or take it down. `y` is where it was scrolled to. */
function build(y = 0): void {
  watcher?.disconnect();
  page?.remove();
  page = null;
  document.querySelector('.title')?.toggleAttribute('inert', !!open);
  if (!open) return;
  const { tab, id } = open;
  // A card that was asked for has to be in the list.
  if (id && !find(tab, picked[tab]).some((d) => d.id === id)) picked[tab] = nothing();
  page = document.createElement('div');
  page.className = 'kb';
  page.id = 'kb';
  page.setAttribute('role', 'region');
  page.setAttribute('aria-label', L('Knowledge base', 'Baza wiedzy'));
  page.innerHTML = `<header class="kbtop">
      <div class="row kbname"><button class="btn small" data-act="kbclose">‹ ${L('Main menu', 'Menu główne')}</button><h2>${L('Knowledge base', 'Baza wiedzy')}</h2>${languageButtons()}</div>
      <nav class="kbtabs">${TABS.map((t) => `<a class="btn small ${t === tab ? 'primary' : ''}" href="${addressOf(t)}" data-act="kbgo" data-tab="${t}" ${t === tab ? 'aria-current="page"' : ''}>${NAMES[t]()} <span class="kbn">${sectionOf(t).all().length}</span></a>`).join('')}</nav>
      <div class="row kbsearch"><input type="search" id="kbq" value="${esc(picked[tab].q)}" autocomplete="off" spellcheck="false" enterkeyhint="search" placeholder="${L('Search names and descriptions', 'Szukaj w nazwach i opisach')}" aria-label="${L('Search', 'Szukaj')}"/><button class="btn small kbfold" data-act="kbfold"></button></div>
    </header>
    <div class="kbbody"><aside class="kbside">${filters(tab)}</aside><main class="kbmain">
      <div class="kbcount"><span role="status"></span> <button class="btn small" data-act="kbclear">${L('Clear filters', 'Wyczyść filtry')}</button></div>
      <p class="muted">${esc(NOTES[tab]())}</p>
      <div class="kbgrid"></div><button class="btn kbmore" data-act="kbmore">${L('Show more', 'Pokaż więcej')}</button></main></div>`;
  document.body.appendChild(page);
  page.addEventListener('input', onInput);
  watcher = new IntersectionObserver((seen) => { if (seen.some((s) => s.isIntersecting)) more(); }, { root: part('.kbbody'), rootMargin: '800px' });
  if (id) shown = Math.max(shown, find(tab, picked[tab]).findIndex((d) => d.id === id) + 1);
  list();
  const card = id ? part(`[data-card="${id}"]`) : null;
  card?.classList.add('here');
  part('.kbbody').scrollTop = y;
  if (card && !y) {
    card.scrollIntoView({ block: 'start' });
    card.focus({ preventScroll: true });
  } else if (matchMedia('(hover: hover)').matches) part('#kbq').focus({ preventScroll: true });
}

/** Write the list that fits what is picked, and everything that counts it. */
function list(): void {
  const { tab } = open!;
  const p = picked[tab];
  const s = sectionOf(tab);
  found = find(tab, p);
  const all = s.all().length;
  const n = picks(p);
  part('.kbgrid').innerHTML = found.slice(0, shown).map((d) => s.card(d)).join('');
  part('.kbcount span').textContent = found.length ? L(`${found.length} of ${all}`, `${found.length} z ${all}`) : L('Nothing fits. Try other words or fewer filters.', 'Nic nie pasuje. Spróbuj innych słów albo mniej filtrów.');
  part('[data-act="kbclear"]').hidden = !n && !p.q;
  part('.kbfold').textContent = `${L('Filters', 'Filtry')}${n ? ` (${n})` : ''}`;
  part('.kbshow').textContent = `${L('Show', 'Pokaż')} (${found.length})`;
  fold(folded);
  watch();
}
function fold(to: boolean): void {
  folded = to;
  part('.kbside').classList.toggle('folded', to);
  part('.kbfold').setAttribute('aria-expanded', String(!to));
}

/** Wait for the end of the list to come near. Asked again each time, since it may still be near after more was added. */
function watch(): void {
  const end = part('.kbmore');
  watcher!.disconnect();
  end.hidden = shown >= found.length;
  if (!end.hidden) watcher!.observe(end);
}
function more(): void {
  const s = sectionOf(open!.tab);
  part('.kbgrid').insertAdjacentHTML('beforeend', found.slice(shown, shown + PAGE).map((d) => s.card(d)).join(''));
  shown += PAGE;
  watch();
}

/** The picks changed: the list starts again from the top. */
function relist(): void {
  shown = PAGE;
  list();
  // On phones the filters stand above the list, and the reader is at them.
  if (folded) part('.kbbody').scrollTop = 0;
}

function onInput(ev: Event): void {
  const t = ev.target as HTMLInputElement | HTMLSelectElement;
  const p = picked[open!.tab];
  if (t.id === 'kbq') p.q = t.value;
  else if ('order' in t.dataset) p.order = t.value;
  else if (t.dataset.group) p.on[t.dataset.group] = t.value ? [t.value] : [];
  relist();
}

export function onKnowledgeKey(ev: KeyboardEvent): void {
  if (!open) return;
  const box = part<HTMLInputElement>('#kbq');
  const typing = ev.target === box;
  // The first Escape empties the search box, which browsers do by themselves.
  if (ev.key === 'Escape' && !(typing && box.value)) closeKnowledge();
  // Puts a phone's keyboard away
  else if (ev.key === 'Enter' && typing) box.blur();
}

export function onKnowledgeClick(act: string, t: HTMLElement, ev: MouseEvent): void {
  switch (act) {
    case 'kbgo':
      // A link like any other: with a key held down it opens in a new tab.
      if (ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
      ev.preventDefault();
      go(t.dataset.tab as Tab, t.dataset.id);
      break;
    case 'kbtown':
      picked.monsters = { ...nothing(), on: { town: [t.dataset.id!] } };
      go('monsters');
      break;
    case 'kbclose':
      closeKnowledge();
      break;
    case 'kbpick': {
      const on = (picked[open!.tab].on[t.dataset.group!] ??= []);
      const at = on.indexOf(t.dataset.v!);
      if (at < 0) on.push(t.dataset.v!);
      else on.splice(at, 1);
      t.classList.toggle('on', at < 0);
      t.setAttribute('aria-pressed', String(at < 0));
      relist();
      break;
    }
    case 'kbclear':
      picked[open!.tab] = { ...nothing(), order: picked[open!.tab].order };
      part<HTMLInputElement>('#kbq').value = '';
      part('.kbside').innerHTML = filters(open!.tab);
      relist();
      break;
    case 'kbfold':
      fold(!folded);
      part('.kbbody').scrollTop = 0;
      break;
    case 'kbmore':
      more();
      break;
  }
}
