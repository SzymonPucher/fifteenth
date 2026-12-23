import { expect, test, type Page } from '@playwright/test';

// Drives a short run through the real UI: start, order, deliver, place, fight a wave, read the report.
async function errorsOf(page: Page): Promise<string[]> {
  const errs: string[] = [];
  page.on('pageerror', (e) => errs.push(String(e)));
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  return errs;
}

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
    await page.locator('button.start').first().click();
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
