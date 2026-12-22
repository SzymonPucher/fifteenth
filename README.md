# Fifteenth

A browser tower defense about contracts and calendars. Waves come on the 15th of every month at every facility you hold. Between waves you order machines from your shops, equip them with items that enemies drop, and decide when to take on another facility. One leak and a facility falls; the run ends when the last one does. Your score is the number of months you lasted.

The design is in [docs/design-plan.md](docs/design-plan.md); the build log and balance notes are in [PROGRESS.md](PROGRESS.md).

## Run it

```
npm install
npm run dev        # http://localhost:5173
npm run build      # static build in dist/
```

On Windows the native Rollup binary can be blocked; package.json overrides Rollup with its WASM build, so no extra step is needed.

## Keys

Space next delivery / pause · Enter skip to the 15th · N one day · P place next machine · Q / E switch facility · 0–4 battle speed · Esc cancel · Delete sell · 1–3 answer an event · mouse wheel zoom · drag to pan

## Checks

```
npm test            # unit tests (Vitest)
npm run typecheck
npm run validate    # content: ids, references, ranges, maps, bosses, event chains
npm run smoke       # Playwright: a full wave in the real UI on desktop and phones
npm run playtest -- --seeds 4 --months 40 --label mysweep   # bot sweep, report in playtest-out/
npm run sim -- --bot balanced --start drowned_harbor --seeds 3
```

## Layout

- `src/core` game rules, pure TypeScript and deterministic (seed + action log replays a run)
- `src/data` machines, enemies, items, facilities, biomes, events, balance numbers
- `src/render` Phaser isometric map scene and asset loading
- `src/ui` DOM panels, HUD, dialogs and input
- `src/playtest` bot strategies, sweeps, metrics and flags
- `art/enemies` Blender models and animation of the enemies, written in Python; see below
- `art/machines` the same for the machines
- `public/assets` SVG placeholders, one per asset id; to replace one, put the PNG or WebP in `public/assets` and map the id to its file name under `final` in `manifest.json` (for example `"machine_cannon": "machine_cannon.webp"`)

## Enemy sprites

The enemies are modelled and animated by script in Blender (5.3 or later) and rendered to sprite sheets: eight facings, a walk loop and an attack loop. `enemies.py` holds the models and poses, `rig.py` the modelling kit, camera and light. To change one, edit it, then:

```
blender -b --factory-startup -P art/enemies/render.py -- --out art/out --only orc_raider
blender -b --factory-startup -P art/enemies/pack.py -- --src art/out --assets public/assets
```

Add `--preview` to the first command for a quick look at a few frames. The second writes the WebP files and their entries in `public/assets/manifest.json`; an enemy without a sheet falls back to its SVG placeholder.

## Machine sprites

Machines are drawn in two layers: a base that stands still and a top that turns toward the target and plays its firing frames. Guns have 32 facings (24 or 16 for the slow, heavy ones), machines that stand on the road one picture per road heading, and machines that act all around, such as bells and frost emitters, a single one. They are modelled by script in Blender (5.3 or later):

- `guns.py`, `turrets.py`, `strange.py`, `engines.py` and `road.py` hold the models with their firing poses, and `models.py` the list of them
- `kit.py` has the parts they share, on top of the enemies' `rig.py`
- `paint.py` has the painted materials: worn iron, brass, grained wood, stained stone
- `studio.py` has the camera, the light and the ink lines

To change one, edit it, look at it, then render and pack it:

```
blender -b --factory-startup -P art/machines/look.py -- look.png guns:cannon/cannon 0,0.25
blender -b --factory-startup -P art/machines/render.py -- --out art/out/machines --only cannon
blender -b --factory-startup -P art/machines/pack.py -- --src art/out/machines --assets public/assets --only cannon
```

`look.py` takes the picture to write, `file:builder/id` (more with commas) and how far each copy is turned, in full circles. Without `--only`, the other two do every machine; rendering them all takes about two hours on a laptop. `render.py --facts` refreshes only the timing, muzzle positions, flashes and recoil and keeps the pictures. `pack.py` writes one WebP sheet and one portrait per machine, plus `public/assets/machines.json` with where every picture is.

In the game, `src/render/machines.ts` draws them and adds recoil and muzzle flashes (`flash.ts`), and `src/render/aim.ts` holds the turning and timing. A sheet has about 80 to 112 pixels per tile, enough for the closest view on a phone; `src/render/density.ts` makes the map draw in real screen pixels.
