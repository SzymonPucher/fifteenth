// Browser entry: boots the Phaser map scene and the DOM interface.
import { initLanguage } from './ui/language';
import Phaser from 'phaser';
import './ui/style.css';
import { MapScene } from './render/MapScene';
import { allAssetKeys, loadManifest } from './render/assets';
import { canvasSize, followElement } from './render/density';
import { mountUI } from './ui/app';
import { store } from './ui/store';

async function boot(): Promise<void> {
  initLanguage();
  await loadManifest();
  const parent = document.getElementById('game')!;
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent,
    backgroundColor: '#1c1f24',
    scale: { mode: Phaser.Scale.NONE, ...canvasSize(parent.clientWidth || 800, parent.clientHeight || 600) },
    // pixelArt has to be off by name: Phaser turns it on, and all smoothing off, for a canvas with a zoom
    render: { antialias: true, pixelArt: false, roundPixels: false, mipmapFilter: 'LINEAR_MIPMAP_LINEAR' },
    input: { touch: false }, // fingers on the map are followed in render/gestures.ts
    callbacks: { preBoot: (g) => g.registry.set('assetKeys', allAssetKeys()) },
    scene: [MapScene],
  });
  followElement(game, parent);
  // Expose for debugging and the smoke test.
  (window as unknown as { fifteenth: unknown }).fifteenth = { game, store };
  mountUI();
}

void boot();
