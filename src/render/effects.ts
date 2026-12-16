// Short-lived battle effects (shots, blasts, pulses, chains, deaths, drops, floating text) drawn from core Fx events.
import Phaser from 'phaser';
import type { Fx } from '../core/battle';
import { DAMAGE_COLORS, PALETTE as P, RARITY_COLORS } from '../ui/palette';
import { hex } from './color';
import { iso, isoCircle } from './iso';

export interface LiveFx {
  g: Phaser.GameObjects.GameObject;
  until: number;
  update?: (t: number) => void;
}

/** Create the visuals for one battle event and push them onto `out`. Events with no visual are ignored. */
export function spawnFx(scene: Phaser.Scene, world: Phaser.GameObjects.Container, f: Fx, now: number, out: LiveFx[]): void {
  switch (f.k) {
    case 'shot': {
      const a = iso(f.x1, f.y1);
      const b = iso(f.x2, f.y2);
      const gr = scene.add.graphics().setDepth(4000);
      const col = hex(f.behavior === 'tar' ? P.ink : f.behavior === 'rot' ? P.moss : DAMAGE_COLORS[f.type] ?? P.paper);
      const life = f.behavior === 'mortar' || f.behavior === 'tar' || f.behavior === 'rot' ? 380 : 110;
      world.add(gr);
      const arc = f.behavior === 'mortar' || f.behavior === 'tar' || f.behavior === 'rot' || f.behavior === 'catapult';
      out.push({
        g: gr, until: now + life, update: (t) => {
          const k = 1 - (now + life - t) / life;
          gr.clear();
          if (arc) {
            const x = a.x + (b.x - a.x) * k;
            const y = a.y + (b.y - a.y) * k - Math.sin(k * Math.PI) * 60 - 20;
            gr.fillStyle(col, 1);
            gr.fillCircle(x, y, 5);
          } else {
            gr.lineStyle(f.behavior === 'sniper' ? 3 : 2, col, 1 - k);
            gr.lineBetween(a.x, a.y - 22, b.x, b.y - 10);
          }
        },
      });
      break;
    }
    case 'boom': {
      const c = iso(f.x, f.y);
      const gr = scene.add.graphics().setDepth(c.y + 5);
      world.add(gr);
      const col = hex(DAMAGE_COLORS[f.type] ?? P.ochre);
      out.push({
        g: gr, until: now + 320, update: (t) => {
          const k = 1 - (now + 320 - t) / 320;
          gr.clear();
          gr.fillStyle(col, 0.45 * (1 - k));
          gr.fillPoints(isoCircle(f.x, f.y, f.r * (0.4 + 0.6 * k), 18).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
        },
      });
      break;
    }
    case 'pulse': {
      const gr = scene.add.graphics().setDepth(10);
      world.add(gr);
      const col = hex(DAMAGE_COLORS[f.type] ?? P.frost);
      out.push({
        g: gr, until: now + 450, update: (t) => {
          const k = 1 - (now + 450 - t) / 450;
          gr.clear();
          gr.lineStyle(3, col, 0.7 * (1 - k));
          gr.strokePoints(isoCircle(f.x, f.y, f.r * k, 32).map((p) => new Phaser.Math.Vector2(p.x, p.y)), true);
        },
      });
      break;
    }
    case 'chain': {
      const gr = scene.add.graphics().setDepth(4500);
      world.add(gr);
      gr.lineStyle(3, hex(P.frost), 0.9);
      const pts = f.pts.map(([x, y]) => iso(x, y));
      gr.beginPath();
      gr.moveTo(pts[0].x, pts[0].y - 30);
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1];
        const b = pts[i];
        gr.lineTo((a.x + b.x) / 2 + (Math.random() - 0.5) * 14, (a.y + b.y) / 2 - 18 + (Math.random() - 0.5) * 14);
        gr.lineTo(b.x, b.y - 14);
      }
      gr.strokePath();
      out.push({ g: gr, until: now + 140 });
      break;
    }
    case 'death': {
      const c = iso(f.x, f.y);
      const gr = scene.add.graphics().setDepth(c.y);
      world.add(gr);
      out.push({
        g: gr, until: now + 420, update: (t) => {
          const k = 1 - (now + 420 - t) / 420;
          gr.clear();
          gr.fillStyle(hex(P.ink), 0.4 * (1 - k));
          gr.fillEllipse(c.x, c.y - 6 - k * 10, 26 + k * 26, 12 + k * 10);
        },
      });
      break;
    }
    case 'drop': {
      const c = iso(f.x, f.y);
      const gr = scene.add.graphics().setDepth(5500);
      world.add(gr);
      const col = hex(RARITY_COLORS[f.rarity]);
      const big = f.rarity === 'epic' || f.rarity === 'legendary';
      out.push({
        g: gr, until: now + 1100, update: (t) => {
          const k = 1 - (now + 1100 - t) / 1100;
          gr.clear();
          const y = c.y - 20 - k * 40;
          const s = big ? 11 : 7;
          gr.fillStyle(col, 1 - k * 0.6);
          gr.lineStyle(2, hex(P.ink), 1 - k);
          gr.fillPoints([new Phaser.Math.Vector2(c.x, y - s), new Phaser.Math.Vector2(c.x + s, y), new Phaser.Math.Vector2(c.x, y + s), new Phaser.Math.Vector2(c.x - s, y)], true);
          gr.strokePoints([new Phaser.Math.Vector2(c.x, y - s), new Phaser.Math.Vector2(c.x + s, y), new Phaser.Math.Vector2(c.x, y + s), new Phaser.Math.Vector2(c.x - s, y)], true);
        },
      });
      break;
    }
    case 'text': {
      const c = iso(f.x, f.y);
      const col = f.tone === 'crit' ? P.ochreLight : f.tone === 'heal' ? P.good : f.tone === 'gold' ? P.gold : P.paper;
      const tx = scene.add.text(c.x, c.y - 40, f.text, { fontFamily: 'Georgia, serif', fontSize: f.tone === 'crit' ? '18px' : '14px', color: col, stroke: P.ink, strokeThickness: 4 }).setOrigin(0.5).setDepth(7000);
      world.add(tx);
      out.push({ g: tx, until: now + 700, update: (t) => { const k = 1 - (now + 700 - t) / 700; tx.setY(c.y - 40 - k * 24).setAlpha(1 - k); } });
      break;
    }
    default:
      break;
  }
}
