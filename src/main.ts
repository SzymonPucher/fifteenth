import './ui/styles.css';
import { createRenderer } from './engine/renderer';
import { AssetLibrary } from './engine/assets';
import { Game } from './game';

async function main(): Promise<void> {
  const host = document.getElementById('game')!;
  const app = await createRenderer(host);
  const assets = new AssetLibrary();
  await assets.load();
  const ui = document.getElementById('ui')!;
  const vignette = document.createElement('div');
  vignette.className = 'vignette';
  const grain = document.createElement('div');
  grain.className = 'grain';
  document.body.append(vignette, grain);
  void ui;
  const game = new Game(app, assets);
  (window as unknown as { game: Game }).game = game; // handy for debugging in the console
  await game.boot();
}

main().catch((e) => {
  console.error(e);
  document.body.innerHTML = `<pre style="color:#f2e6cc;padding:24px">The Fifteenth failed to start:\n${String(e?.stack ?? e)}</pre>`;
});
