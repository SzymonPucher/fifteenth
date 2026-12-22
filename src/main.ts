// Browser entry: boots the Phaser map scene and the DOM interface.
import Phaser from 'phaser';
import './ui/style.css';
import { MapScene } from './render/MapScene';
import { allAssetKeys, loadManifest } from './render/assets';
import { mountUI } from './ui/app';
import { store } from './ui/store';

async function boot(): Promise<void> {
  await loadManifest();
  const parent = document.getElementById('game')!;
  const game = new Phaser.Game({
    type: Phaser.AUTO,
    parent,
    backgroundColor: '#1c1f24',
    scale: { mode: Phaser.Scale.RESIZE, width: parent.clientWidth || 800, height: parent.clientHeight || 600 },
    render: { antialias: true, roundPixels: false, mipmapFilter: 'LINEAR_MIPMAP_LINEAR' },
    input: { activePointers: 2 },
    callbacks: { preBoot: (g) => g.registry.set('assetKeys', allAssetKeys()) },
    scene: [MapScene],
  });
  // Expose for debugging and the smoke test.
  (window as unknown as { fifteenth: unknown }).fifteenth = { game, store };
  mountUI();
}

void boot();
