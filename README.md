# The Fifteenth

A painterly, slightly-isometric browser game: tower defense × factory builder × machine design, with a light roguelike pull. Hearthfall is the last lit town at the mouth of the Wilds; every month, on the **15th**, the Procession comes down the valley and the battle plays itself.

The full design is in [`implementation-plan.md`](implementation-plan.md). This repository currently implements **Phase 0 (foundations)**, **Phase 1 (the MVP monthly loop)**, **Phase 2 (seasons & logistics)** and **Phase 3 (population & scouting)**.

## Run it

Requires Node.js 18+ (20 or 22 recommended).

```bash
npm install
npm run dev        # opens http://localhost:5173
```

Other scripts:

| Command | What it does |
|---|---|
| `npm test` | Headless Vitest suite: RNG, saves (IndexedDB + cookie), blueprint validation, schedule gates, food, factory, deterministic battle, full-month replay |
| `npm run typecheck` | Strict TypeScript check |
| `npm run build` | Type-check and produce a static build in `dist/` (works from any static host) |

## How to play (one month)

1. **Feed the town.** Fighters farm unless you move them to factory labour (People tab). Watch the food balance.
2. **Build a factory** (left toolbar). Lumber Camp on woodland, Hand Mine on an ore seam, Bloomery Smelter, Ammunition Press. Link buildings with **Conveyors**: click the source, then the destination. Goods only count once they reach the Depot. Typical line: Mine → Smelter → Depot, Lumber → Depot, Depot → Press → Depot.
3. **Design a machine** in the Machine Creator: frames on the base layer, weapons/cranks/magazines on top. Every weapon needs power and must touch a magazine (or a feeder chain). Pistons (research) raise weapons for range.
4. **Order it** onto a plot beside the road (Machines → Order…). Workshop engineers fabricate it, field engineers haul it and assemble it. Haul must finish by **day 14 − assembly days** (day 11 for 3-day builds); it must be ready by **day 14**. The Month tab shows the schedule and warns early.
5. **The 15th** plays automatically with a cinematic camera (speed, free look, skip). All Fighters man the archer camp at the gate; machines fire while their ammunition lasts.
6. **Aftermath.** Machines need service (iron + field engineers). Assign Fighters to search the battlefield on days 16–17 for salvage: ready parts, research notes, or finds that skip research.

Camera: drag to pan, mouse wheel to zoom, WASD / arrow keys. Right-click or Esc cancels a tool. "Skip to the 15th" is the debug fast-forward from the plan.

## Saves

Full `GameState` → stable JSON → gzip (`fflate`) → **IndexedDB** slot. A tiny cookie (`fifteenth_slot`, < 1 KB) only points at the slot to **Continue**, with timestamp and schema version. Autosave runs at every day boundary and immediately before and after each battle. Save/Load/Export/Import are in the bottom-left menu (`.f15` files). Schema migrations live in `src/save/migrations.ts`.

## Project layout

```
src/
  engine/   renderer (PixiJS v8), iso projection, camera, input, asset/atlas loader stub,
            season grade "shader", painted placeholder art, battle cinematographer, world view
  sim/      deterministic core: seeded RNG, fixed-step clock, calendar, grid, blueprint
            validation/stats, store, day loop; systems/ = population+food, research,
            factory+conveyors, orders (fabricate/haul/assemble/service) + scheduler,
            battle (20 Hz fixed step), salvage
  data/     all tuning: items, buildings+recipes, components, enemies+wave templates,
            research, seasons, map layout, balance knobs
  ui/       DOM overlay: HUD, side panels, Machine Creator, battle HUD, menus, styles
  save/     serialize (stable), compress, indexeddb, cookie-key, migrations, save manager
  scenes/   planning scene, battle scene
tests/      Vitest suites (run headless in Node)
```

Design rules kept from the plan:

- **Determinism.** All randomness comes from `rngState` inside `GameState` (mulberry32). Waves and battles are derived from the seed + month, so scouts reveal exactly what arrives and a battle replays identically. Tests assert this.
- **Serializable state only.** `GameState` is plain data; systems mutate it in a fixed order per day. The renderer and UI only read it.
- **Data-driven tuning.** Balance lives in `src/data/`, not in engine code.
- **Art drop-in.** `AssetLibrary` loads `public/assets/atlas.json` (a Pixi spritesheet) when it exists; until then everything is drawn procedurally.

## Phase 2: seasons & logistics

- **Four seasons** (real month lengths). Each season has its own Procession (summer swarms, autumn mire-crawlers, winter armoured Frost-wights, spring lantern-moths that fly over blockades), seasonal enemy hp/speed/armour shifts, and its own labour, outdoor-assembly, hauling and farming multipliers (`src/data/seasons.ts`). Snow, rain, leaves and summer motes, plus snow cover in winter.
- **Transport vehicles** (Haul tab): Hand Cart (carries weight 18), Ox Wagon (40), Steam Tractor (80, faster). A machine heavier than any vehicle is blocked and the scheduler says so. **Winter gear**: Sled Runners (full pace in winter) and Snow Chains (+0.25 haul factor in snow/mud).
- **Blockades** on the road: Timber Barricade, Felled-log Tangle (stronger in wet seasons), Pit Trap (slows, doesn't stop) and Ice Dam (winter only, melts in spring). Enemies stop and batter them; broken ones are gone, damaged ones need repair.
- A **boss**, The Antlered One, leads every third month from the sixth.

## Phase 3: population & scouting

- **Starting roles**: assign 30 residents between Fighters, Engineers and Scouts when a run begins.
- **School**: retraining a resident takes 90 days; students leave all work but still eat.
- **Scout expeditions**: choose scouts and provisions (taken from the granary). More of both reaches farther and reveals more months ahead; reports arrive on return. Journeys past 20 days can lose scouts. **Hunting Kits** halve provisions; **Signal Mirrors** report halfway.
- **Food pressure**: winter harvests a quarter, stock above 100 slowly spoils (Root Cellars slow it), starvation halves work and then kills.
- Research tree grew to 16 projects, including Steam Automation (Steam Drill, Saw Mill: no labour).

## What came in Phase 1 and what's next

Phase 1: the run starts 1 June, Year 1 (summer, to learn the loop before winter arrives), a 10-component Machine Creator with live validation and derived stats, one defence lane, a 4-building factory with conveyors, three population pools with a food balance, research (7 projects), the day-11 / day-14 / day-15 schedule gates with projections and warnings, the automatic 15th-day battle with a dynamic camera, service, salvage, autosave/continue, export/import, and game over.

Next (Phases 4\u20136 in the plan): a fuller research tree and more buildings/components, richer ammo logistics, more salvage and enemy variety, long-run balancing, then painted art, shaders, audio and polish.
