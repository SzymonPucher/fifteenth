export function esc(s: string | number): string {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
}

export function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = '', html = ''): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html) e.innerHTML = html;
  return e;
}

export function fmt(n: number, digits = 0): string {
  return n.toLocaleString('en-US', { maximumFractionDigits: digits, minimumFractionDigits: 0 });
}

let toastTimer = 0;
export function toast(msg: string, tone: 'info' | 'bad' = 'info'): void {
  let t = document.querySelector<HTMLDivElement>('.toast');
  if (!t) {
    t = el('div', 'toast panel');
    document.getElementById('ui')!.appendChild(t);
  }
  t.innerHTML = `<span class="${tone === 'bad' ? 'bad' : ''}">${esc(msg)}</span>`;
  t.style.opacity = '1';
  clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => (t!.style.opacity = '0'), 2600);
}

/** Delegate clicks on [data-act] elements to a handler. */
export function onAct(root: HTMLElement, handler: (act: string, arg: string, e: MouseEvent) => void): void {
  root.addEventListener('click', (e) => {
    const target = (e.target as HTMLElement).closest<HTMLElement>('[data-act]');
    if (!target || !root.contains(target) || (target as HTMLButtonElement).disabled) return;
    handler(target.dataset.act!, target.dataset.arg ?? '', e);
  });
}
