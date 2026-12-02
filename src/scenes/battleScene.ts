import { Cinematographer } from '../engine/cinematographer';
import { BATTLE_TICK_HZ, FixedStepClock } from '../sim/clock';
import { beginBattle, finishBattleDay } from '../sim/day';
import { runBattleToEnd, stepBattle, type BattleSim } from '../sim/systems/battle';
import { BattleHud } from '../ui/battleHud';
import { showReport } from '../ui/menus';
import type { Game } from '../game';

/** Day 15: the automatic battle. The player only watches (speed, skip, free look). */
export class BattleScene {
  private sim!: BattleSim;
  private clock = new FixedStepClock(1000 / BATTLE_TICK_HZ);
  private cine: Cinematographer;
  private hud!: BattleHud;
  private finished = false;
  private freeLook = false;
  private hearthAtStart = 0;
  private outro = 0;

  constructor(private game: Game) {
    this.cine = new Cinematographer(game.camera);
  }

  async enter(): Promise<void> {
    const state = this.game.store.state;
    await this.game.save('autosave'); // before the battle
    this.sim = beginBattle(state);
    this.hearthAtStart = state.hearth.integrity;
    this.finished = false;
    this.outro = 0;
    this.clock.speed = 1;
    this.clock.reset();
    this.game.input.enabled = false;
    this.game.input.freeLook = false;
    this.game.camera.smoothing = 2.2;
    this.game.view.sync(state);
    this.game.view.clearBattle();
    const start = this.sim.path[0];
    this.game.focusWorld(start.x, start.y, 1.1, true);
    this.hud = new BattleHud((act, arg) => this.act(act, arg));
  }

  private act(act: string, arg: string): void {
    if (act === 'speed') this.clock.speed = Number(arg);
    else if (act === 'freelook') {
      this.freeLook = !this.freeLook;
      this.game.input.freeLook = this.freeLook;
      this.game.camera.smoothing = this.freeLook ? 0 : 2.2;
    } else if (act === 'skip') {
      runBattleToEnd(this.sim);
    }
  }

  update(dtSec: number): void {
    if (!this.sim) return;
    if (!this.sim.done) {
      const steps = this.clock.advance(dtSec * 1000);
      for (let i = 0; i < steps && !this.sim.done; i++) stepBattle(this.sim);
    }
    if (!this.freeLook) this.cine.update(this.sim, dtSec);
    this.game.view.renderBattle(this.sim, dtSec);
    this.hud.render(this.sim, this.sim.done ? 'The horn sounds. It is over.' : this.cine.caption, this.clock.speed, this.freeLook, this.hearthAtStart);
    if (this.sim.done && !this.finished) {
      this.outro += dtSec;
      if (this.outro > 1.2) this.finish();
    }
  }

  private finish(): void {
    this.finished = true;
    const store = this.game.store;
    store.update((st) => finishBattleDay(st, this.sim));
    const report = store.state.lastBattle!;
    this.game.save('autosave'); // after the battle
    showReport(report, () => {
      this.exit();
      if (store.state.status === 'lost') this.game.gameOver();
      else this.game.toPlanning();
    });
  }

  exit(): void {
    this.hud?.destroy();
    this.game.view.clearBattle();
    this.game.input.enabled = true;
    this.game.input.freeLook = true;
    this.game.camera.smoothing = 0;
  }
}
