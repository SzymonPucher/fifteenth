// One finger (or the mouse) drags the map, two fingers zoom it, and a short touch or click taps it.
// It listens to the page itself rather than through Phaser, which can miss a finger lifted off a button that was
// redrawn under it, and then takes the next single finger for the second one of a pinch.

/** How far a finger or the mouse may stray and still tap, in layout pixels. */
const SLOP = 8;

export interface Gestures {
  /** The finger or mouse is over this point; also called when it presses. */
  hover(x: number, y: number, touch: boolean): void;
  /** Whether a drag may move the map now. */
  canDrag(touch: boolean): boolean;
  /** Bring the map point at `from` to `to`, `zoom` times larger. */
  move(from: Point, to: Point, zoom: number): void;
  tap(x: number, y: number, touch: boolean, button: number): void;
}
export interface Point { x: number; y: number }

/**
 * Follow gestures on the map's canvas, in layout pixels from its top left corner. A finger may also start on the notes
 * lying over the map in `stage`, which take up much of a small screen, but not on their buttons.
 */
export function followGestures(canvas: HTMLElement, stage: HTMLElement, on: Gestures): void {
  const down = new Map<number, Point>();
  /** The gesture so far moves the map, so it is not a tap any more. */
  let moved = false;
  let noTap = false;
  let start: Point = { x: 0, y: 0 };
  let grip = { x: 0, y: 0, spread: 0 };

  const pointOf = (ev: PointerEvent): Point => {
    const r = canvas.getBoundingClientRect();
    return { x: ev.clientX - r.x, y: ev.clientY - r.y };
  };
  /** The middle of the fingers and how far they are from it. */
  const gripNow = (): typeof grip => {
    const ps = [...down.values()];
    const x = ps.reduce((s, p) => s + p.x, 0) / ps.length;
    const y = ps.reduce((s, p) => s + p.y, 0) / ps.length;
    return { x, y, spread: ps.reduce((s, p) => s + Math.hypot(p.x - x, p.y - y), 0) / ps.length };
  };

  stage.addEventListener('pointerdown', (ev) => {
    const at = ev.target as Element;
    const onMap = at === canvas;
    if (!onMap && (ev.pointerType === 'mouse' || at.closest('button, #placebar'))) return;
    if (ev.isPrimary) down.clear(); // the first finger of a new gesture: nothing else can still be held
    const p = pointOf(ev);
    noTap = down.size > 0 || !onMap;
    moved = down.size > 0;
    if (!moved) start = p;
    down.set(ev.pointerId, p);
    grip = gripNow();
    // The notes are redrawn all the time, so a finger on them is held by the stage.
    (onMap ? canvas : stage).setPointerCapture(ev.pointerId);
    if (onMap) on.hover(p.x, p.y, ev.pointerType !== 'mouse');
  });

  stage.addEventListener('pointermove', (ev) => {
    if (ev.target !== canvas && !down.has(ev.pointerId)) return;
    const touch = ev.pointerType !== 'mouse';
    const p = pointOf(ev);
    if (down.has(ev.pointerId) && on.canDrag(touch)) {
      down.set(ev.pointerId, p);
      if (!moved && Math.hypot(p.x - start.x, p.y - start.y) > SLOP) {
        moved = true;
        grip = gripNow(); // start from here, so the map does not jump by the distance already strayed
      } else if (moved) {
        const next = gripNow();
        on.move(grip, next, grip.spread > 0 && next.spread > 0 ? next.spread / grip.spread : 1);
        grip = next;
      }
    }
    if (down.size < 2) on.hover(p.x, p.y, touch);
  });

  const lift = (ev: PointerEvent): void => {
    if (!down.delete(ev.pointerId)) return;
    if (down.size) grip = gripNow(); // the finger still down goes on dragging from where it is
    else if (!moved && !noTap && ev.type === 'pointerup') {
      const p = pointOf(ev);
      on.tap(p.x, p.y, ev.pointerType !== 'mouse', ev.button);
    }
  };
  for (const e of ['pointerup', 'pointercancel', 'lostpointercapture'] as const) stage.addEventListener(e, lift);
}
