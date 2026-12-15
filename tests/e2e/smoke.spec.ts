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
