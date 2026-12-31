import { expect, test, type Page } from '@playwright/test';

// Drives a short run through the real UI: start, order, deliver, place, fight a wave, read the report.
async function errorsOf(page: Page): Promise<string[]> {
  const errs: string[] = [];
  page.on('pageerror', (e) => errs.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  return errs;
}

/** The map is there. Loading its pictures takes longer than any fixed wait when the machine is busy. */
const mapReady = (page: Page) => page.waitForFunction(() => !!(window as any).fifteenth.game.scene.getScene('map')?.world);

test('a run starts, a wave is fought and reported', async ({ page }) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await expect(page.getByText('Choose your first contract')).toBeVisible();
  await page.locator('button.start').first().click();
  await expect(page.locator('canvas')).toBeVisible();

  // Order two gatlings through the Build tab, then advance to their delivery.
  const order = async (name: string) => page.locator('[data-act="order"]', { hasText: name }).first().click();
  await order('Gatling');
  await order('Gatling');
  await page.keyboard.press('Space');
  await page.keyboard.press('Space');
  const waiting = await page.evaluate(() => {
    const w = window as unknown as { fifteenth: { store: { game: { facilities: Record<string, { machines: { pos: unknown }[] }> }; view: { facility: string } } } };
    const st = w.fifteenth.store;
    return st.game.facilities[st.view.facility].machines.filter((m) => !m.pos).length;
  });
  expect(waiting).toBeGreaterThan(0);

  // Place every waiting machine at the best spot the core suggests.
  await page.evaluate(async () => {
    const w = window as unknown as { fifteenth: { store: any } };
    const st = w.fifteenth.store;
    const mod = '/src/core/placement.ts';
    const { candidateSpots } = await import(/* @vite-ignore */ mod);
    const fs = st.game.facilities[st.view.facility];
    for (const m of fs.machines.filter((x: any) => !x.pos)) {
      const spot = candidateSpots(fs, m, st.game.day, 0.5)[0];
      if (spot) st.act({ type: 'place', facility: st.view.facility, machine: m.uid, x: spot.x, y: spot.y });
    }
  });

  // Jump to the 15th and fight at top speed.
  await page.evaluate(() => {
    const st = (window as any).fifteenth.store;
    for (let i = 0; i < 20 && st.game.phase !== 'battle'; i++) {
      if (st.game.pendingEvent) st.act({ type: 'chooseEvent', option: 0 });
      else st.act({ type: 'advanceToWave' });
    }
    st.view.speed = 8;
  });
  await expect(page.locator('.dialog')).toBeVisible({ timeout: 90_000 });
  await expect(page.locator('.dialog')).toContainText(/held|fell/i);
  expect(errs).toEqual([]);
});

test('a run goes on after the page is closed', async ({ page, context }, info) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await expect(page.locator('[data-act="continue"]')).toHaveCount(0);
  await page.locator('button.start').first().click();
  await page.locator('[data-act="order"]', { hasText: 'Gatling' }).first().click();
  const saveOf = (p: Page) => p.evaluate(() => {
    const g = (window as any).fifteenth.store.game;
    return { day: g.day, gold: g.gold, orders: g.shops[0].queue.length, seed: g.seed, phase: g.phase, tick: (Object.values(g.battles)[0] as any)?.tick ?? 0 };
  });
  const before = await saveOf(page);
  expect(before.orders).toBe(1);
  await page.close({ runBeforeUnload: true });

  const next = await context.newPage();
  next.on('pageerror', (e) => errs.push(String(e)));
  await next.goto('/');
  await expect(next.locator('[data-act="continue"]')).toBeInViewport();
  await next.screenshot({ path: `test-results/continue-${info.project.name}.png` });
  // A new run would replace the saved one, so one press only warns.
  await next.locator('button.start').first().click();
  await expect(next.locator('#toast')).toContainText('Press again');
  await expect(next.locator('.title')).toBeVisible();
  await next.locator('[data-act="continue"]').click();
  await expect(next.locator('canvas')).toBeVisible();
  expect(await saveOf(next)).toEqual(before);

  // In the middle of a wave too, on the map as well as in the numbers.
  await next.evaluate(() => {
    const st = (window as any).fifteenth.store;
    for (let i = 0; i < 20 && st.game.phase !== 'battle'; i++) st.act(st.game.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
    st.act({ type: 'tick', n: 100 });
    st.set({ speed: 0, showOutcome: false });
  });
  const mid = await saveOf(next);
  expect(mid.phase).toBe('battle');
  await next.reload();
  await next.locator('[data-act="continue"]').click();
  expect(await saveOf(next)).toEqual(mid);
  await next.waitForTimeout(1500);
  await next.screenshot({ path: `test-results/resumed-${info.project.name}.png` });

  // The menu leads to the title and back.
  await next.locator('[data-act="menu"]').click();
  await next.locator('[data-act="continue"]').click();
  expect(await saveOf(next)).toEqual(mid);

  // A lost run is not offered again.
  await next.evaluate(() => { const st = (window as any).fifteenth.store; for (let i = 0; i < 40 && st.game.phase !== 'gameover'; i++) st.act(st.game.phase === 'battle' ? { type: 'finishBattle' } : st.game.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' }); });
  await expect(next.locator('.dialog')).toContainText('The last facility has fallen');
  await next.reload();
  await expect(next.locator('button.start').first()).toBeVisible();
  await expect(next.locator('[data-act="continue"]')).toHaveCount(0);
  expect(errs).toEqual([]);
});

test('without storage the game still plays and says that it is not saved', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop');
  await page.addInitScript(() => Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }));
  await page.goto('/');
  await page.locator('button.start').first().click();
  await expect(page.locator('#toast')).toContainText('does not keep saved games');
  await page.locator('[data-act="menu"]').click();
  await expect(page.locator('#hud')).toBeVisible();
  await expect(page.locator('.title')).toHaveCount(0);
});

test('the knowledge base is a page of its own, with filters, links and a way back', async ({ page }) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('#seed').fill('4242');
  await page.locator('.title').getByRole('link', { name: 'Knowledge base' }).click();
  const kb = page.locator('#kb');
  const cards = kb.locator('.kbcard');
  const count = kb.getByRole('status');
  await expect(count).toHaveText('251 of 251');
  await expect(page).toHaveURL(/#knowledge\/monsters$/);

  // Filters: folded away on phones
  const fold = kb.locator('button.kbfold');
  if (await fold.isVisible()) await fold.click();
  await kb.getByRole('button', { name: 'Boss', exact: true }).click();
  await expect(count).toHaveText('4 of 251');
  await expect(cards).toHaveCount(4);
  await expect(kb.locator('.kbmore')).toBeHidden();
  await kb.getByLabel('Town').selectOption({ label: 'Frostbound Mine' });
  await expect(count).toHaveText('1 of 251');
  await kb.getByRole('button', { name: 'Clear filters' }).click();
  await expect(count).toHaveText('251 of 251');
  await kb.getByRole('searchbox').fill('sledding seal');
  await expect(cards.first()).toContainText('Sledding Seal');

  // A town named on a card leads to its map, and back again to the same search
  await cards.first().getByRole('link', { name: 'Frostbound Mine' }).click();
  await expect(kb.locator('.kbcard.here h3')).toHaveText('Frostbound Mine');
  await expect(kb.locator('.kbcard.here h3')).toBeInViewport();
  await page.goBack();
  await expect(kb.getByRole('searchbox')).toHaveValue('sledding seal');
  await expect(cards.first()).toContainText('Sledding Seal');

  // The long list grows as it is scrolled, and nothing sticks out sideways in any tab
  for (const [name, n] of [['Items', 1062], ['Machines', 105], ['Maps', 10], ['Monsters', 251]] as const) {
    await kb.locator('.kbtabs').getByRole('link', { name }).click();
    await expect(kb.locator('.kbtabs [aria-current]')).toContainText(name);
    if (name !== 'Monsters') await expect(count).toHaveText(`${n} of ${n}`);
    const wide = await page.evaluate(() => ['.kb', '.kbtop', '.kbbody', '.kbmain'].filter((s) => { const e = document.querySelector(s)!; return e.scrollWidth > e.clientWidth + 1; }));
    expect(wide, name).toEqual([]);
    if (name !== 'Items') continue;
    await expect(cards).toHaveCount(60);
    await kb.locator('.kbbody').evaluate((e) => e.scrollTo(0, e.scrollHeight));
    await expect.poll(() => cards.count()).toBeGreaterThan(60);
  }

  // The address alone opens it too; the menu gives the title back as it was left
  await kb.getByRole('button', { name: 'Main menu' }).click();
  await expect(kb).toHaveCount(0);
  await expect(page.locator('#seed')).toHaveValue('4242');
  await page.goto('/#knowledge/machines/cannon');
  await page.reload();
  await expect(kb.locator('.kbcard.here h3')).toHaveText('Cannon');
  await page.keyboard.press('Escape');
  await expect(kb).toHaveCount(0);
  await page.locator('button.start').first().click();
  await expect(page.locator('.title')).toHaveCount(0);
  await page.goBack();
  await expect(kb).toHaveCount(0);
  expect(errs).toEqual([]);
});

test('layout fits the screen without sideways scrolling', async ({ page }) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('button.start').first().click();
  await expect(page.locator('canvas')).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);
  // The main time control must be reachable on every layout.
  const btn = page.getByRole('button', { name: /To the 15th/i });
  await expect(btn).toBeVisible();
  await expect(btn).toBeInViewport();
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `test-results/layout-${test.info().project.name}.png` });
  expect(errs).toEqual([]);
});

test('the map, the whole game and the top bar give way to each other', async ({ page }, info) => {
  const errs = await errorsOf(page);
  const phone = info.project.name !== 'desktop';
  const box = (s: string) => page.locator(s).evaluate((e) => { const r = e.getBoundingClientRect(); return { w: r.width, h: r.height, bottom: r.bottom }; });
  const shot = (n: string) => page.screenshot({ path: `test-results/${n}-${info.project.name}.png` });
  await page.goto('/');
  await expect(page.locator('.title .fsbtn')).toBeVisible();
  await page.locator('button.start').first().click();
  await expect(page.locator('canvas')).toBeVisible();
  const { height } = page.viewportSize()!;

  // The top bar stays small and folds to one line on phones; the main time button is always there.
  const open = await box('#hud');
  expect(open.h).toBeLessThan(100);
  if (phone) {
    await page.getByRole('button', { name: 'Fold the top bar' }).click();
    await expect(page.locator('[data-act="day"]')).toBeHidden();
    await expect(page.getByRole('button', { name: /To the 15th/i })).toBeInViewport();
    expect((await box('#hud')).h).toBeLessThanOrEqual(50);
    await shot('folded');
    await page.reload(); // the choice is remembered
    await page.locator('[data-act="continue"]').click();
    await expect(page.locator('[data-act="day"]')).toBeHidden();
  }

  // The map takes everything below the bar, and a machine tapped there can still be looked at.
  await page.getByRole('button', { name: 'Full screen map' }).click();
  await expect(page.locator('#panel')).toBeHidden();
  expect((await box('#stage')).bottom).toBeGreaterThan(height - 2);
  expect((await box('#stage')).w).toBeGreaterThan(page.viewportSize()!.width - 2);
  await page.waitForTimeout(1200);
  await shot('mapfull');
  await page.evaluate(async () => {
    const st = (window as any).fifteenth.store;
    const mod = '/src/core/placement.ts';
    const { candidateSpots } = await import(/* @vite-ignore */ mod);
    const g = st.game;
    const fid = st.view.facility;
    (document.querySelector('[data-act="order"]') as HTMLElement).click();
    for (let i = 0; i < 9 && !g.facilities[fid].machines.length; i++) st.act({ type: 'advanceToDelivery' }, true);
    const m = g.facilities[fid].machines[0];
    const spot = candidateSpots(g.facilities[fid], m, g.day, 0.5)[0];
    st.act({ type: 'place', facility: fid, machine: m.uid, x: spot.x, y: spot.y });
    st.set({ selected: m.uid });
  });
  await expect(page.locator('.inspector')).toBeInViewport();
  await expect(page.locator('#panel .tabs')).toBeHidden();
  await page.waitForTimeout(300);
  await shot('mapfull-machine');
  await page.locator('[data-act="deselect"]').click();
  await page.getByRole('button', { name: 'Back to the panels' }).click();
  await expect(page.locator('#panel .tabs')).toBeVisible();

  // The whole game in the browser's full screen, and back.
  await page.getByRole('button', { name: 'Full screen', exact: true }).first().click();
  await expect.poll(() => page.evaluate(() => !!document.fullscreenElement)).toBe(true);
  await page.getByRole('button', { name: 'Leave full screen' }).click();
  await expect.poll(() => page.evaluate(() => !!document.fullscreenElement)).toBe(false);
  expect(errs).toEqual([]);
});

test('the top bar keeps its lines on a narrow phone with a lot of gold', async ({ page }, info) => {
  test.skip(info.project.name !== 'phone-portrait');
  await page.setViewportSize({ width: 360, height: 700 });
  await page.goto('/');
  await page.locator('button.start').first().click();
  const height = () => page.locator('#hud').evaluate((e) => e.getBoundingClientRect().height);
  const gold = (day: number) => page.evaluate((d) => { const st = (window as any).fifteenth.store; st.game.gold = 23450; st.game.day = d; st.changed(); }, day);
  await gold(327); // a long date
  await expect(page.locator('.hud-gold')).toHaveText('23450');
  expect(await height()).toBeLessThan(100);
  await page.locator('.foldbtn').click();
  await expect(page.locator('[data-act="day"]')).toBeHidden();
  expect(await height()).toBeLessThanOrEqual(50);
  await page.evaluate(() => {
    const st = (window as any).fifteenth.store;
    for (let i = 0; i < 20 && st.game.phase !== 'battle'; i++) st.act(st.game.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
    st.set({ speed: 0, showOutcome: false });
  });
  await gold(349);
  await expect(page.locator('[data-act="speed"]:visible')).toHaveCount(1);
  await page.screenshot({ path: 'test-results/narrow-battle.png' });
  expect(await height()).toBeLessThanOrEqual(50);
  await page.locator('.foldbtn').click();
  await expect(page.locator('[data-act="skip"]')).toBeVisible();
  await page.screenshot({ path: 'test-results/narrow-battle-open.png' });
  expect(await height()).toBeLessThan(100);
});

test('waves come to one town after another and the view goes with them', async ({ page }, info) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('button.start').first().click();
  const towns = await page.evaluate(() => {
    const st = (window as any).fifteenth.store;
    const g = st.game;
    g.pendingEvent = null;
    g.gold = 5000;
    st.act({ type: 'buyContract', facility: st.view.facility === 'clockwork_foundry' ? 'drowned_harbor' : 'clockwork_foundry' });
    for (let i = 0; i < 20 && g.phase !== 'battle'; i++) {
      // Start from the town whose wave comes last.
      st.set({ facility: Object.values(g.facilities).filter((f: any) => f.owned).map((f: any) => f.id).pop() });
      st.act(g.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
    }
    st.set({ speed: 0, showOutcome: false });
    return Object.keys(g.battles);
  });
  expect(towns).toHaveLength(2);
  const view = () => page.evaluate(() => (window as any).fifteenth.store.view.facility);
  const tab = (id: string) => page.locator(`#factabs [data-act="fac"][data-id="${id}"]`);
  expect(await view()).toBe(towns[0]);
  await expect(tab(towns[0])).toContainText('left');
  await expect(tab(towns[1])).toContainText('to come');
  await expect(tab(towns[1])).toBeDisabled();
  await page.keyboard.press('e');
  expect(await view()).toBe(towns[0]);
  await page.screenshot({ path: `test-results/sequence-${info.project.name}.png` });
  // The first town's last enemy is gone: the view moves on by itself.
  await page.evaluate((id) => { const st = (window as any).fifteenth.store; Object.assign(st.game.battles[id], { spawns: [], enemies: [] }); st.set({ speed: 1 }); }, towns[0]);
  // The clock only runs once the map's pictures have loaded.
  await expect.poll(view, { timeout: 60_000 }).toBe(towns[1]);
  await expect(tab(towns[0])).toContainText('held');
  await expect(tab(towns[1])).toContainText('left');
  await expect(page.locator('#toast')).toContainText('The next wave comes to');
  await page.evaluate(() => (window as any).fifteenth.store.act({ type: 'finishTown' }));
  await expect(page.locator('.dialog')).toBeVisible();
  expect(errs).toEqual([]);
});

test('machines are sent to the town the main force marches on', async ({ page }, info) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('button.start').first().click();
  // Two towns, the main force on its way to the second, and three machines in the first.
  await page.evaluate(() => {
    const st = (window as unknown as { fifteenth: { store: any } }).fifteenth.store;
    const g = st.game;
    const home = st.view.facility;
    const other = home === 'clockwork_foundry' ? 'drowned_harbor' : 'clockwork_foundry';
    g.pendingEvent = null;
    g.gold = 5000;
    st.act({ type: 'buyContract', facility: other });
    g.pendingEvent = null;
    g.target = other;
    g.nextWaves[other].force = 'main';
    g.nextWaves[home].force = 'raid';
    g.facilities[home].machines.length = 0;
    for (const defId of ['cannon', 'gatling', 'long_cannon']) g.facilities[home].machines.push({ uid: g.nextUid++, defId, items: {}, hp: 100, pos: null, kills: 0, wavesFought: 0 });
    st.set({ facility: home, tab: 'depot' });
  });
  await expect(page.locator('#factabs')).toContainText('main force');
  await expect(page.locator('#stagehud')).toContainText('a raid with rich loot');
  await page.locator('[data-act="sendmode"]').click();
  await page.locator('[data-act="picksend"]').first().click();
  await expect(page.locator('.sellbar')).toContainText('1 picked');
  await page.locator('[data-act="sendall"]').click();
  await expect(page.locator('.sellbar')).toContainText('3 picked');
  await expect(page.locator('#sendTo')).toHaveValue(/.+/);
  await page.screenshot({ path: `test-results/send-${info.project.name}.png` });
  await page.locator('[data-act="send"]').click();
  const state = await page.evaluate(() => { const g = (window as unknown as { fifteenth: { store: any } }).fifteenth.store.game; return { road: g.transits.length, to: g.transits[0]?.to === g.target }; });
  expect(state).toEqual({ road: 3, to: true });
  const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(over).toBeLessThanOrEqual(1);
  expect(errs).toEqual([]);
});

test('by touch a tap only shows the machine; arrows move it and Confirm places it', async ({ page }, info) => {
  test.skip(info.project.name === 'desktop');
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('button.start').first().click();
  const cannon = () => page.evaluate(() => {
    const st = (window as any).fifteenth.store;
    const m = { uid: st.game.nextUid++, defId: 'cannon', items: {}, hp: 100, pos: null, kills: 0, wavesFought: 0 };
    st.game.pendingEvent = null;
    st.game.facilities[st.view.facility].machines = [m]; // without the ones a run starts with
    st.changed();
    return m.uid;
  });
  const state = (uid: number) => page.evaluate((u) => {
    const st = (window as any).fifteenth.store;
    return { pos: st.game.facilities[st.view.facility].machines.find((m: any) => m.uid === u).pos, at: st.view.placeAt, placing: st.view.placing };
  }, uid);
  const shot = (n: string) => page.screenshot({ path: `test-results/${n}-${info.project.name}.png` });
  const uid = await cannon();
  const confirm = page.getByRole('button', { name: 'Confirm' });
  await page.locator('[data-act="placenext"]').tap();
  await expect(confirm).toBeDisabled();
  await mapReady(page);
  await page.waitForTimeout(1500);

  const zoom = () => page.evaluate(() => (window as any).fifteenth.game.scene.getScene('map').world.scaleX as number);
  const whole = await zoom();

  // Tap where the core says there is room.
  const at = await page.evaluate(async (u) => {
    const { game, store: st } = (window as any).fifteenth;
    const mod = '/src/core/placement.ts';
    const { candidateSpots } = await import(/* @vite-ignore */ mod);
    const fs = st.game.facilities[st.view.facility];
    const s = candidateSpots(fs, fs.machines.find((m: any) => m.uid === u), st.game.day, 0.5)[0];
    const w = game.scene.getScene('map').world;
    const k = game.scale.displayScale.x;
    const r = game.canvas.getBoundingClientRect();
    return { x: r.x + (w.x + (s.x - s.y) * 32 * w.scaleX) / k, y: r.y + (w.y + (s.x + s.y) * 16 * w.scaleX) / k };
  }, uid);
  await page.touchscreen.tap(at.x, at.y);
  await expect(confirm).toBeEnabled();
  await expect(confirm).toBeInViewport();
  const first = await state(uid);
  expect(first.pos).toBeNull();
  await expect.poll(zoom).toBeGreaterThan(whole);
  await page.waitForTimeout(200);
  await shot('placing');

  // Each arrow moves it one step along the map and back.
  for (const [go, back, dx, dy] of [['down right', 'up left', 1, 0], ['down left', 'up right', 0, 1]] as const) {
    await page.getByRole('button', { name: `Move ${go}` }).tap();
    const moved = await state(uid);
    expect(Math.sign(Math.round((moved.at.x - first.at.x) * 10))).toBe(dx);
    expect(Math.sign(Math.round((moved.at.y - first.at.y) * 10))).toBe(dy);
    await page.waitForTimeout(100);
    await page.getByRole('button', { name: `Move ${back}` }).tap();
    const home = await state(uid);
    expect(home.at.x).toBeCloseTo(first.at.x);
    expect(home.at.y).toBeCloseTo(first.at.y);
    await page.waitForTimeout(100);
  }

  // Tapping right next to an arrow or between them does not jump the machine; tapping further away does.
  const arrowBox = (await page.getByRole('button', { name: 'Move down right' }).boundingBox())!;
  const arrowY = arrowBox.y + arrowBox.height / 2;
  await page.touchscreen.tap(arrowBox.x + arrowBox.width + 12, arrowY);
  await page.waitForTimeout(100);
  expect((await state(uid)).at).toEqual(first.at);
  const stageBox = (await page.locator('#stage').boundingBox())!;
  const farX = arrowBox.x + arrowBox.width + 80 < stageBox.x + stageBox.width - 10 ? arrowBox.x + arrowBox.width + 80 : stageBox.x + 20;
  await page.touchscreen.tap(farX, arrowY);
  await page.waitForTimeout(100);
  expect((await state(uid)).at).not.toEqual(first.at);

  // Held down it keeps moving, even into a corner of the map, where all arrows stay on the map and it cannot be confirmed.
  await page.evaluate(() => (window as any).fifteenth.store.set({ placeAt: { x: 0.8, y: 3 } }));
  await page.getByRole('button', { name: 'Move up left' }).dispatchEvent('pointerdown', { button: 0 });
  await expect.poll(async () => (await state(uid)).at.x, { timeout: 15_000 }).toBe(0);
  await page.evaluate(() => window.dispatchEvent(new PointerEvent('pointerup')));
  await expect(confirm).toBeDisabled();
  await page.waitForTimeout(200);
  for (const b of await page.locator('#nudge button').all()) await b.click({ trial: true });
  await shot('placing-edge');

  await page.evaluate((p) => (window as any).fifteenth.store.set({ placeAt: p }), first.at);
  await page.getByRole('button', { name: 'Full screen map' }).tap();
  await expect(confirm).toBeInViewport();
  await page.waitForTimeout(1200);
  expect(await zoom()).toBeGreaterThan(whole * 1.1);
  await shot('placing-mapfull');
  await page.getByRole('button', { name: 'Back to the panels' }).tap();
  await confirm.tap();
  expect((await state(uid)).pos).toMatchObject(first.at);
  await expect.poll(zoom).toBeCloseTo(whole);
  await expect(page.locator('#placebar')).toBeHidden();
  await expect(page.locator('#nudge')).toBeHidden();

  // Moving it again starts from where it stands.
  await page.locator('[data-act="move"]').tap();
  const again = await state(uid);
  expect(again.pos).toBeNull();
  expect(again.at).toEqual(first.at);
  await page.locator('[data-act="cancelplace"]').tap();
  expect(await state(uid)).toEqual({ pos: null, at: null, placing: null });
  expect(errs).toEqual([]);
});

test('a mouse places with one click', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop');
  await page.goto('/');
  await page.locator('button.start').first().click();
  await mapReady(page);
  await page.waitForTimeout(1500);
  const at = await page.evaluate(async () => {
    const { game, store: st } = (window as any).fifteenth;
    const mod = '/src/core/placement.ts';
    const { candidateSpots } = await import(/* @vite-ignore */ mod);
    const fs = st.game.facilities[st.view.facility];
    const m = { uid: st.game.nextUid++, defId: 'cannon', items: {}, hp: 100, pos: null, kills: 0, wavesFought: 0 };
    st.game.pendingEvent = null;
    fs.machines = [m]; // without the ones a run starts with
    st.set({ placing: m.uid });
    const s = candidateSpots(fs, m, st.game.day, 0.5)[0];
    const w = game.scene.getScene('map').world;
    const k = game.scale.displayScale.x;
    const r = game.canvas.getBoundingClientRect();
    return { x: r.x + (w.x + (s.x - s.y) * 32 * w.scaleX) / k, y: r.y + (w.y + (s.x + s.y) * 16 * w.scaleX) / k };
  });
  await page.mouse.move(at.x, at.y);
  await expect(page.locator('#nudge')).toBeHidden();
  await page.mouse.click(at.x, at.y);
  expect(await page.evaluate(() => { const st = (window as any).fifteenth.store; return !!st.game.facilities[st.view.facility].machines[0].pos; })).toBe(true);
});

test('one finger drags the map and two fingers zoom it', async ({ page }, info) => {
  test.skip(info.project.name === 'desktop');
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('button.start').first().click();
  await expect(page.locator('canvas')).toBeVisible();
  await page.waitForTimeout(1500);
  const cdp = await page.context().newCDPSession(page);
  const touch = (type: 'touchStart' | 'touchMove' | 'touchEnd', ...pts: [number, number, number][]) =>
    cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map(([id, x, y]) => ({ id, x, y })) });
  // Where the map is drawn, in layout pixels of the page.
  const view = () => page.evaluate(async () => {
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); // moves arrive once a frame
    const { game } = (window as any).fifteenth;
    const w = game.scene.getScene('map').world;
    const k = game.scale.displayScale.x;
    const r = game.canvas.getBoundingClientRect();
    return { x: r.x + w.x / k, y: r.y + w.y / k, z: w.scaleX / k };
  });
  type View = Awaited<ReturnType<typeof view>>;
  const under = (v: View, x: number, y: number) => ({ x: (x - v.x) / v.z, y: (y - v.y) / v.z });
  const same = (a: { x: number; y: number }, b: { x: number; y: number }) => { expect(a.x).toBeCloseTo(b.x, 0); expect(a.y).toBeCloseTo(b.y, 0); };
  const stage = (await page.locator('#stage').boundingBox())!;
  const cx = Math.round(stage.x + stage.width / 2);
  const cy = Math.round(stage.y + stage.height * 0.4);
  const picked = () => page.evaluate(() => (window as any).fifteenth.store.view.selected);
  await page.evaluate(() => (window as any).fifteenth.store.set({ selected: 'kept' }));

  // Spread two fingers while both move right: the places under them stay under them.
  const v0 = await view();
  await touch('touchStart', [1, cx - 30, cy]);
  await touch('touchStart', [1, cx - 30, cy], [2, cx + 30, cy]);
  for (let i = 1; i <= 6; i++) await touch('touchMove', [1, cx - 30 - i * 5, cy], [2, cx + 30 + i * 10, cy]);
  const v1 = await view();
  expect(v1.z / v0.z).toBeCloseTo(150 / 60, 1);
  same(under(v1, cx - 60, cy), under(v0, cx - 30, cy));
  same(under(v1, cx + 90, cy), under(v0, cx + 30, cy));

  // One finger lifted: the other goes on dragging, without a jump or a zoom.
  await touch('touchEnd', [1, cx - 60, cy]);
  same(await view(), v1);
  for (let i = 1; i <= 5; i++) await touch('touchMove', [2, cx + 90 - i * 10, cy + i * 4]);
  const v2 = await view();
  expect(v2.z).toBeCloseTo(v1.z);
  same(v2, { x: v1.x - 50, y: v1.y + 20 });
  await touch('touchEnd');
  expect(await picked()).toBe('kept'); // none of it was a tap

  // A finger on the notes over the map drags it too, though they are redrawn under it.
  const note = (await page.locator('#stagehud .wavebar').boundingBox())!;
  const [nx, ny] = [note.x + note.width / 2, note.y + note.height / 2];
  await touch('touchStart', [1, nx, ny]);
  await touch('touchMove', [1, nx + 10, ny]);
  await page.evaluate(() => (window as any).fifteenth.store.changed());
  await touch('touchMove', [1, nx + 40, ny]);
  await touch('touchEnd');
  same(await view(), { x: v2.x + 30, y: v2.y });

  // A finger lifted off a redrawn button is not taken for the first finger of a pinch.
  const btn = (await page.locator('#panel button').first().boundingBox())!;
  await touch('touchStart', [1, btn.x + 5, btn.y + 5]);
  await page.evaluate(() => { document.querySelector('#panel button')!.remove(); });
  await touch('touchEnd');
  await touch('touchStart', [1, cx, cy]);
  for (let i = 1; i <= 100; i++) await touch('touchMove', [1, cx - i * 1, cy]);
  await touch('touchEnd');
  expect((await view()).z).toBeCloseTo(v1.z);

  // However often it is dragged into a corner, the middle of the view stays on the map or just beside it.
  for (let n = 0; n < 8; n++) {
    await touch('touchStart', [1, cx + 100, cy + 40]);
    await touch('touchMove', [1, cx + 90, cy + 40]);
    await touch('touchMove', [1, cx - 100, cy - 60]);
    await touch('touchEnd');
  }
  const v3 = await view();
  const mid = under(v3, stage.x + stage.width / 2, stage.y + stage.height / 2);
  const tile = { x: mid.x / 64 + mid.y / 32, y: mid.y / 32 - mid.x / 64 };
  const size = await page.evaluate(async () => {
    const mod = '/src/core/content.ts';
    const { facilityDef } = await import(/* @vite-ignore */ mod);
    return facilityDef((window as any).fifteenth.store.view.facility).map as { width: number; height: number };
  });
  expect(v3.x).toBeLessThan(v2.x);
  for (const [at, full] of [[tile.x, size.width], [tile.y, size.height]]) {
    expect(at).toBeGreaterThan(-0.3 * full);
    expect(at).toBeLessThan(1.3 * full);
  }

  // A tap still taps, and the page itself never zooms.
  await page.touchscreen.tap(cx, cy);
  expect(await picked()).not.toBe('kept');
  expect(await page.evaluate(() => window.visualViewport!.scale)).toBe(1);
  await page.screenshot({ path: `test-results/gestures-${info.project.name}.png` });
  expect(errs).toEqual([]);
});

test('a waiting machine is placed while the wave runs', async ({ page }, info) => {
  const errs = await errorsOf(page);
  await page.goto('/');
  await page.locator('button.start').first().click();
  await page.waitForTimeout(1500);
  await page.evaluate(() => {
    const st = (window as any).fifteenth.store;
    for (let i = 0; i < 20 && st.game.phase !== 'battle'; i++) st.act(st.game.pendingEvent ? { type: 'chooseEvent', option: 0 } : { type: 'advanceToWave' });
    st.set({ showOutcome: false });
    const fs = st.game.facilities[st.view.facility];
    fs.machines = fs.machines.filter((m: any) => m.defId === 'gatling').slice(0, 1);
  });
  const press = async (sel: string) => {
    // Held as long as a real press: the page keeps redrawing under it.
    if (info.project.name !== 'desktop') return page.locator(sel).tap();
    await page.locator(sel).hover();
    await page.mouse.down();
    await page.waitForTimeout(120);
    await page.mouse.up();
  };
  await press('[data-act="placenext"]');
  const at = await page.evaluate(async () => {
    const { game, store: st } = (window as any).fifteenth;
    const mod = '/src/core/placement.ts';
    const { candidateSpots } = await import(/* @vite-ignore */ mod);
    const fs = st.game.facilities[st.view.facility];
    const s = candidateSpots(fs, fs.machines[0], st.game.day, 0.5)[0];
    const w = game.scene.getScene('map').world;
    const k = game.scale.displayScale.x;
    const r = game.canvas.getBoundingClientRect();
    return { x: r.x + (w.x + (s.x - s.y) * 32 * w.scaleX) / k, y: r.y + (w.y + (s.x + s.y) * 16 * w.scaleX) / k };
  });
  const view = () => page.evaluate(() => { const w = (window as any).fifteenth.game.scene.getScene('map').world; return [w.x, w.y, w.scaleX].map((v: number) => Math.round(v * 10) / 10); });
  const before = await view();
  if (info.project.name === 'desktop') await page.mouse.click(at.x, at.y);
  else {
    await page.touchscreen.tap(at.x, at.y);
    await expect(page.locator('#nudge')).toHaveClass('on');
    await page.getByRole('button', { name: 'Move up left' }).tap();
    await page.waitForTimeout(400);
    await page.screenshot({ path: `test-results/midwave-${info.project.name}.png` });
    await page.getByRole('button', { name: 'Confirm' }).tap();
  }
  const state = await page.evaluate(() => {
    const { game: g, view } = (window as any).fifteenth.store;
    return { phase: g.phase, placed: !!g.facilities[view.facility].machines[0].pos, fights: g.battles[view.facility]?.machines.length };
  });
  expect(state).toEqual({ phase: 'battle', placed: true, fights: 1 });
  await expect.poll(view).toEqual(before); // the whole map is back in view
  await press('[data-act="speed"][data-v="0"]');
  await expect.poll(() => page.evaluate(() => (window as any).fifteenth.store.view.speed)).toBe(0);
  await page.screenshot({ path: `test-results/midwave-after-${info.project.name}.png` });
  expect(errs).toEqual([]);
});
