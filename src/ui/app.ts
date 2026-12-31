// DOM user interface entry: wires input, subscribes to the store and renders every view.
import { L } from '../i18n';
import { renderModal, renderToast, onTipMove } from './dialogs';
import { onFullscreenChange } from './fullscreen';
import { renderFacTabs, renderHud, renderStageHud } from './hud';
import { onChange, onClick, onKey } from './input';
import { leaveKnowledge, mountKnowledge, renderKnowledge } from './knowledge';
import { renderPanel } from './panels';
import { mountArrows } from './placing';
import { store } from './store';
import { renderTitle } from './title';

let lastPanelRender = 0;
let renderQueued = false;

export function mountUI(): void {
  store.subscribe(queueRender);
  onFullscreenChange(queueRender);
  document.addEventListener('click', onClick);
  document.addEventListener('change', onChange);
  document.addEventListener('keydown', onKey);
  document.addEventListener('mousemove', onTipMove);
  mountArrows();
  mountKnowledge();
  // Phones often close a page in the background without another word, so going there counts as leaving.
  document.addEventListener('visibilitychange', () => { if (document.hidden) store.flush(); });
  window.addEventListener('pagehide', () => store.flush());
  renderAll();
}

function queueRender(): void {
  if (renderQueued) return;
  renderQueued = true;
  requestAnimationFrame(() => {
    renderQueued = false;
    renderAll();
  });
}

function renderAll(): void {
  const g = store.game;
  if (!g) {
    renderTitle();
    renderKnowledge();
    renderToast();
    return;
  }
  document.querySelector('.title')?.remove();
  leaveKnowledge();
  renderHud(g);
  renderFacTabs(g);
  renderStageHud(g);
  const now = performance.now();
  if (g.phase !== 'battle' || now - lastPanelRender > 250) {
    lastPanelRender = now;
    renderPanel(g);
  }
  renderModal(g);
  renderToast();
  fitLayout();
}

/** What is full screen or folded. A full-screen panel or map still leaves the top bar (date, gold, wave buttons) visible. */
function fitLayout(): void {
  const { panelFull, mapFull, barFolded, tab, selected } = store.view;
  const app = document.getElementById('app')!;
  app.classList.toggle('panel-full', panelFull);
  app.classList.toggle('map-full', mapFull);
  app.classList.toggle('inspecting', selected !== null);
  app.classList.toggle('bar-folded', barFolded);
  app.classList.toggle('one-town', document.querySelectorAll('#factabs [data-act="fac"]').length < 2);
  // Long item lists get more of a small screen
  app.classList.toggle('browsing', tab === 'items' || tab === 'market');
  document.getElementById('panel')!.style.top = panelFull ? `${document.getElementById('hud')!.getBoundingClientRect().bottom}px` : '';
  const btn = document.getElementById('mapfull')!;
  const label = mapFull ? L('Back to the panels', 'Wróć do paneli') : L('Full screen map', 'Mapa na pełnym ekranie');
  btn.textContent = mapFull ? '✕' : '⤢';
  btn.title = label;
  btn.setAttribute('aria-label', label);
}
