// DOM user interface entry: wires input, subscribes to the store and renders every view.
import { renderModal, renderToast, onTipMove } from './dialogs';
import { renderFacTabs, renderHud, renderStageHud } from './hud';
import { onClick, onKey } from './input';
import { renderPanel } from './panels';
import { store } from './store';
import { renderTitle } from './title';

let lastPanelRender = 0;
let renderQueued = false;

export function mountUI(): void {
  store.subscribe(queueRender);
  document.addEventListener('click', onClick);
  document.addEventListener('keydown', onKey);
  document.addEventListener('mousemove', onTipMove);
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
    return;
  }
  document.querySelector('.title')?.remove();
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
  fitFullPanel();
}

/** A full-screen panel still leaves the top bar (date, gold, wave buttons) visible; long item lists get more of a small screen. */
function fitFullPanel(): void {
  const full = store.view.panelFull;
  document.getElementById('app')?.classList.toggle('panel-full', full);
  document.getElementById('app')?.classList.toggle('browsing', store.view.tab === 'items' || store.view.tab === 'market');
  const panel = document.getElementById('panel');
  if (panel) panel.style.top = full ? `${document.getElementById('hud')?.getBoundingClientRect().bottom ?? 0}px` : '';
}
