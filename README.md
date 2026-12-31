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

Space next delivery / pause · Enter skip to the 15th · N one day · P place next machine · Q / E switch facility (between waves) · 0–4 battle speed · Esc cancel · Delete sell · 1–6 answer an event · mouse wheel zoom · drag to pan

On a touch screen one finger drags the map and two fingers zoom it (`src/render/gestures.ts`). While placing a machine, a tap brings the map closer and only shows the machine there. The arrows around it move it (hold one to keep moving) and Confirm at the bottom places it. `src/ui/placing.ts`

Machines from the depot can be placed during a wave too, also while it is paused. They fight at once (`joinBattle` in `src/core/battle/setup.ts`), and a road machine may take the place of a smashed one. Moving, selling and changing items stay between waves.

With several towns the waves of a 15th come one after another, in the order of the town tabs (`stepBattles` in `src/core/flow.ts`). The view stays on the town under attack and moves on by itself, and Skip ends only that town's wave. The report comes after the last one.

## Checks

```
npm test            # unit tests (Vitest)
npm run typecheck
npm run validate    # content: ids, references, ranges, maps, bosses, event chains
npm run smoke       # Playwright: a full wave in the real UI on desktop and phones
npm run playtest -- --seeds 4 --months 40 --label mysweep   # bot sweep, report in playtest-out/
npm run sim -- --bot balanced --start drowned_harbor --seeds 3
```

## Saving

The current run is kept in the browser's localStorage: a moment after every change, every five seconds during a wave, and when the page goes to the background or is closed. The title screen then offers to continue it; a finished run is not kept. A save holds the whole state, a wave in progress included. `src/core/save.ts` turns a run into text and back, `src/ui/saves.ts` stores it.

Saves have to survive updates. A new field of `Game` with a default in `newGame()` is filled in by itself; raise `SAVE_VERSION` only when an older save can no longer be read, because players lose their run then. Removing or renaming an id in `src/data` has the same effect on every run that uses it.

## Knowledge base

The title screen leads to a page with every monster, map, machine and item, what each does, a search and filters. It is written from the game's own data, so new content shows up in it by itself. `src/ui/knowledge.ts` is the page, `knowledge-cards.ts` what a card says, `knowledge-filters.ts` the search, filters and orders; `tests/knowledge.test.ts` checks that everything has a card and that no filter comes up empty. Each tab and card has an address (`#knowledge/monsters/orc_raider`). After changing a map picture run `python art/maps/previews.py`, which makes the small ones shown there.

A new enemy ability needs a sentence in `DOES` and a short name in `ABILITY_NAMES`, both in `src/ui/enemies.ts`; a test names those that are missing.

## Items, relics and plans

- 1,062 items: the first 500 come from the design CSV (`scripts/import-items.ts`), the rest from the lists in `scripts/item-lists.ts` (`scripts/gen-items.ts`); `npm run items` writes them all. Each has a picture of its own, rendered in Blender.
- 52 of them are **relics** (slot `town`): very rare, they go into one of a settlement's two relic places and work for the whole settlement. `src/core/town.ts` adds up what they do.
- 36 of the 105 buildings need a **plan**, which tougher enemies and bosses sometimes drop. They are listed in `scripts/plan-buildings.ts`; how they fight is in `src/core/battle/plans.ts`, and which plan turns up when in `src/core/plans.ts`. The chances are in `src/data/balance.json`.

## Upgrades

- Every machine family is a ladder: the first step up costs about 3 times the base machine, the next about 10 times, the last 25 to 40 times. Power grows more slowly than price (a twin cannon does 5 times the damage of a cannon for 10 times the gold), but it takes one good spot and one set of items where ten small guns would share the poor spots, so it is worth saving for.
- The numbers are in `scripts/gen-machines.ts` (multiples of the base machine) and `scripts/plan-buildings.ts`; `npx tsx scripts/gen-machines.ts` writes `src/data/machines.json`.
- Every shop machine has a trick of its own, so none is just a stronger copy: a siege bombard hits harder on attackers held at a wall, a static net silences healers, a flak battery's victims crash on those below. The tricks are numbers in `params`; what they do is in `src/core/battle/specials.ts`, what the shop says about them is `TRICKS` in `src/ui/html.ts`, and `tests/tricks.test.ts` checks both.
- `npm run lab -- all --purpose` shows what each machine is for: its worth against nine kinds of waves (swarm, armor, fast, fliers, healers, shields, diggers, giants, boss).
- `npm run lab -- shop` or `-- plans` (or a list of ids) tells what a machine is worth in play, as the gold it would take to get as strong with small guns instead. The `thrifty` bot never upgrades; `npm run playtest` shows how much longer the others last.

- The Tally Gun stands outside the ladders: the dearest machine in the shop (4,000 gold, from month 12). Each attacker it kills itself adds 10% of its base damage until the wave ends (`tally` in `params`).

## Build times

- The shops are meant to limit what gets built, so orders have to be planned ahead or more shops opened. A cannon takes 15 days, the biggest machines 35. `BUILD_TIME` in `scripts/gen-machines.ts` multiplies every build time; run the generator after changing it.
- A new run starts with a gatling, a cannon and a palisade waiting to be placed (`startingMachines` in `src/data/balance.json`), because the shops can add only one or two machines before the first wave.

## Several towns

- One town alone is not meant to last: what its waves bring in levels off (`dropSoftCap`, `dropFalloff`, `waveGoldSoftCap`), while they get tougher every month. More towns bring in more, and sharing machines makes them count twice.
- With several towns the enemy picks one each month for its **main force**, bosses included; the others only see a **raid**: few attackers (`raidShare`) with rich loot (`raidLoot`). The scouts name the town as soon as the last wave is over. A new town is left alone for its first waves (`firstMarch`), and the same town is seldom picked twice in a row (`sameTargetChance`). See `pickTarget` and `planWave` in `src/core/waves.ts`.
- Every town counts its own waves from 1, however late its contract is signed. Contracts get dearer with every month and every town (`contractMonthlyGrowth`, `contractCostGrowth`).
- Machines travel for a few gold and `transferDays` days. The Machines tab sends many at once, and a machine that comes back takes its old place by itself.
- Bots to compare ways to play: `turtle` stays in one town, `mover` goes from town to town and takes its machines along, `balanced` and `expansion` hold several towns and send machines to where the main force goes, `settler` holds several but never moves a machine.

## Events

- `src/data/events.json` holds the 28 everyday events, which may come again. `src/data/stories/*.json` holds 205 stories, each told once per run; 62 of them only follow from an earlier choice. `beasts.json` has two for every town about the creatures that come there.
- A story has a `trigger` (`periodic`, `expansion` for a new settlement, `chain` for one that only an earlier choice brings), optional limits (`minMonth`, `months`, `seasons`, `biomes`, `facilities`) and options. An option has a label, an `outcome` to read, `effects`, and maybe a `cost` in gold or an item it `gives` away.
- To let a choice matter later: `{ "type": "schedule", "event": "...", "days": 30, "spread": 10 }` brings a chain event, and `{ "type": "flag", "flag": "..." }` is remembered. Events (`requiresFlags`, `forbidsFlags`) and single options (`requires`, `forbids`) can depend on flags.
- Gold is written as for the first month and grows with the run. A `find` is an uncommon item at first and a rare one later, a `treasure` rare and then epic (`findMonth`, `treasureMonth`).
- In `src/data/balance.json`: `genericEventShare` is how often an everyday event comes instead of a story, `genericEventRest` how many days one stays away after it came.
- Events that could weaken the defence do not come up in the first month. `npm run validate` checks that every story can be reached and every flag is used.

## Enemies

- Every town has 30 kinds of attackers, at least 23 of them its own (nobody comes to more than three towns), and most of those have something in common: nothing flies at Frostbound Mine and most of it hates fire, almost everything at Glacier Citadel flies, Thornmantle Warren is fast and frail, Sporehollow Depot slow, huge and full of others. The contract panel and the title screen say what (`trait`).
- The lists are in `scripts/bestiary/<town>.txt`: one line per enemy with its numbers, abilities, names, flavor and how it looks. `npm run enemies` writes them into `enemies.json`, `facilities.json` and the Polish files; the first lines of `scripts/gen-enemies.ts` explain the format. The first eighteen enemies are written by hand in `enemies.json`.
- The order of a list is the order in which the town meets them: one new kind in each of the first three months, then two, all of them by month 16.
- A wave has at most five kinds, its boss included (`MAX_KINDS` in `src/core/waves.ts`). When a story sends another kind into a full wave, the weakest kind gives way to it. Those that others carry or call for do not count.
- What they do is in `src/core/battle/oddities.ts` (spit, breathe, sprint, jump walls, get up again, let others out, cover each other and so on); the first eighteen have theirs in `enemies.ts` and `damage.ts`. `takes` says how much of a kind of damage gets through. A new ability needs its share in `ODD_COST` (`src/core/waves.ts`), so that waves stay fair, and a sentence in `src/ui/enemies.ts`.
- `tone` and `burst` choose the colour of what an enemy spits, breathes and trails and what it falls apart into (`src/render/oddfx.ts`).

## Languages

The game speaks English and Polish; the title screen switches between them. English is written in the code and in `src/data`; Polish menus sit beside it as `L('English', 'Polski')`, and Polish names and stories are in `src/i18n/pl`. A new item, machine, enemy or event needs its entry there too (`tests/i18n.test.ts` checks that none is missing).

## Layout

- `src/core` game rules, pure TypeScript and deterministic (seed + action log replays a run)
- `src/data` machines, enemies, items, facilities, biomes, events, balance numbers
- `src/render` Phaser isometric map scene and asset loading
- `src/ui` DOM panels, HUD, dialogs and input
- `src/playtest` bot strategies, sweeps, metrics and flags
- `art/enemies` Blender models and animation of the enemies, written in Python; see below
- `art/machines` the same for the machines
- `art/items` the same for the item icons
- `public/assets` SVG placeholders, one per asset id; to replace one, put the PNG or WebP in `public/assets` and map the id to its file name under `final` in `manifest.json` (for example `"machine_cannon": "machine_cannon.webp"`)

## Enemy sprites

The enemies are modelled and animated by script in Blender (5.3 or later) and rendered to sprite sheets: eight facings, a walk loop and an attack loop. `maps/<town>.py` holds the models and poses of a town's own enemies, `enemies.py` those of the first eighteen, `bodies.py` ways to walk, hop, flap and crawl, `rig.py` the modelling kit, camera and light. `MODELLING.md` tells how to make one that reads at the size of the game. To change one, edit it, then:

```
blender -b --factory-startup -P art/enemies/render.py -- --out art/out/sheets --only orc_raider
python art/enemies/pack.py --src art/out/sheets
```

Add `--preview` to the first command for a quick look at a few frames, and `--map frostbound_mine` for all of a town's own; `contact.py` puts previews on one picture. It renders on the graphics card if Blender can use it (about 20 seconds a sheet), else on the processor. The second command writes the WebP files and their entries in `public/assets/manifest.json`. The game loads only the sheets of the wave to come, and shows the still portrait until a sheet is there.

## Item icons

`icons.py` builds every icon from what the item is (a part such as a barrel, a lens or a gear), its name (paint, metal, dents, frost, thorns and so on) and its rarity; `relics.py` has one model for each relic. `finish.py` holds the finishes and `nouns.py` the parts. To make them again after a change:

```
blender -b --factory-startup -P art/items/icons.py -- --out art/out/items --only ITM-501,ITM-502
blender -b --factory-startup -P art/items/pack.py -- --src art/out/items --assets public/assets
```

The first keeps pictures that are already there, so delete the ones to redo. The second writes one WebP atlas per slot and `src/data/item-icons.json`, and names the pairs that look most alike. All 1,062 take a few hours on a laptop.

## Machine sprites

Machines are drawn in two layers: a base that stands still and a top that turns toward the target and plays its firing frames. Guns have 32 facings (24 or 16 for the slow, heavy ones), machines that stand on the road one picture per road heading, and machines that act all around, such as bells and frost emitters, a single one. They are modelled by script in Blender (5.3 or later):

- `guns.py`, `turrets.py`, `strange.py`, `engines.py` and `road.py` hold the models with their firing poses, and `models.py` the list of them
- `hearth.py`, `works.py` and `wonders.py` the same for the buildings that need a plan, and `movers.py` what those send down the road: boulders, barrels, rams, wasps, pigeons and hounds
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
