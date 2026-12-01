# Implementation Plan — "THE FIFTEENTH" (working title)
### A painterly, slightly-isometric browser hybrid: Tower Defense × Factory Builder × Machine-Sandbox × light Roguelike

---

## Context

This is a **greenfield** project — the workspace is empty, there is no existing code to reuse or extend, so the whole stack is defined here. The goal is a long-horizon survival game for the browser where the player does **not** climb a fixed "tower 1 → tower 2" ladder. Instead the player **invents their own defensive machines** from unlocked components, **builds factory production lines** that manufacture those designs, and survives **wave after wave** under a strict, seasonal logistics calendar. The emotional hook is a painterly, melancholic-industrial world (Disco Elysium register) and a monthly ritual that culminates every **15th** in an **automatic, cinematic battle** the player can only watch — a verdict on how well they prepared.

The plan below is both a **game-design concept** and a **technical implementation plan (MVP → full game)**, matching the seven sections the brief requested.

### Locked decisions (confirmed with the user)
| Decision | Choice | Why it matters |
|---|---|---|
| **Rendering/engine** | **PixiJS v8 + TypeScript + Vite** | WebGL/WebGPU 2D with Canvas fallback; ideal for pre-rendered painted sprite modules, parallax layers, isometric depth sorting, and custom season/day-night shaders. |
| **Persistence** | **IndexedDB (full state) + a tiny cookie "slot key" + file export/import** | A save for grid + machine blueprints + factory + schedule + revealed waves is tens–hundreds of KB; cookies cap at ~4KB each and are sent on every request. We honor the *intent* of "resume on this browser/computer" without the size wall. |
| **MVP** | **Full monthly-cycle vertical slice** | Proves the whole core loop (design → produce → transport → assemble → 15th-day battle → service → salvage) connects before any system is deepened. |
| **Topology** | **Single-player, client-only, offline-first** | No backend; everything runs and saves in the browser. |

### Naming (all placeholders — easy to rename in a data file)
- **Working title:** *The Fifteenth* (PL: *Piętnasty*) — the dramatic beat of every month.
- **Town:** *Hearthfall*, at the mouth of **the Wilds**.
- **Enemies:** *the Procession* — creatures drawn down the valley by the town's forge-light, their nature shifting with the season.

---

## 1. World concept & theme

**Setting.** A last lit town in a cooling, half-industrial world. Hearthfall sits where a mountain valley opens onto the Wilds. The town's forges and furnaces throw warmth and light — and that light draws **the Procession** out of the dark each month. The people cannot flee (the valley is the only defensible choke), so they **out-engineer** the threat: craftspeople become engineers, fields feed soldiers, and scouts walk into the Wilds to learn what is coming before it arrives.

**Why the pillars exist in-fiction (keeps systems coherent):**
- **Monsters / the 15th:** the Procession gathers over a lunar-ish month and crests on the 15th — a predictable siege the town plans its whole life around.
- **Four seasons:** the Wilds breathe with the year — winter brings slow, armored, cold-loving horrors; summer brings fast swarms; spring/autumn are transitional. Weather also governs *the town's own labor* (frost slows outdoor assembly; snow chokes heavy transport).
- **Scouting:** the only way to see the future is to spend people and food to walk toward it — far scouts trade safety and provisions for **foreknowledge of future waves**.
- **Modular industrialization:** the town has lost the old finished war-machines; it only has **parts and principles**. So the player rebuilds capability by **designing** machines and **manufacturing** them — the sandbox *is* the fiction.

**Tone & art register.** Painterly, expressive, half-real, with visible brush texture; strong seasonal color grading and a day/night cycle. Hopeful-industrial melancholy, not grimdark. (See §6.)

**Long-game framing (light roguelike).** A "run" is *how many months Hearthfall survives*. Difficulty scales with elapsed months; each battle leaves **salvage** that nudges the tech path differently, so no two survivals feel identical.

---

## 2. Machine creator, blockades & factory production lines

This is the creative core. Three tightly-linked subsystems: **design → manufacture → deploy**.

### 2.1 Machine Creator (sandbox blueprint editor)
- The player builds a **blueprint** on a small internal **construction grid** (separate from the world grid) by snapping **components** together at typed **ports**.
- **Component categories** (each unlocked via research or salvage):
  - *Structural:* wooden frames, beams, plates, bracing — define footprint, weight, and support.
  - *Elevation:* **pistons / jacks** that raise part of the machine to a higher z-level — lets guns **fire over blockades and other machines** (height = real gameplay advantage, and the headline visual).
  - *Weapon modules:* bows/ballistae → cannons/auto-guns; each defines damage, range, arc, rate of fire, ammo type.
  - *Ammo handling:* magazines, **ammo feeders**, belts internal to the machine (feed rate caps sustained fire).
  - *Power/drive:* hand-crank → mechanical → engine; powers weapons, feeders, and mobility.
  - *Mobility / transport kit:* wheels, sleds, **winter runners / chains / stronger drives** for cold-season hauling.
  - *Scout gear (later):* hunting/cooking kits (extend scout autonomy) and **comms transmitters** (instant wave reports).
- **Live validation & derived stats.** As the player edits, the editor computes:
  - *Structural validity* (is every piece supported?), *functional validity* (has power + an ammo path + at least one weapon?).
  - *Derived combat stats:* DPS, range, elevation, firing arc.
  - *Logistics stats:* **weight → transport difficulty**, **build time**, **ammo consumption/min**, **service cost** (what breaks, how fast), **bill of materials**.
- Blueprints are **named, saved, cloned, and versioned**. Salvaged "ready components" can be dropped straight onto a blueprint (see §5).

### 2.2 Blockades (time, not damage)
- A second class of placeable: **blockades** (barricades, pit-traps, felled-log tangles, ice dams in winter) that **do not kill** but **stall the Procession's march** for a window (e.g., "~half an hour" of battle-time) before they're broken through.
- Strategic role: buy **dwell time** inside your machines' firing arcs. They have their own blueprint-lite (materials, build/assembly time, HP, stall duration, season synergies — e.g., ice dams stronger in winter).

### 2.3 Factory production lines (make the design real)
- A blueprint is only a drawing until a **factory line** can produce it. The factory is a **Factorio-lite** build area on the world grid:
  - *Buildings* (unlocked/researched): extractors/mines, **smelter (huta)**, press/machining (**obróbka**), **assembler (składanie)**, **welder (spawanie)**, ammo plant, parts stores.
  - *Logistics:* **conveyors (taśmociągi)**, splitters, buffers move intermediate items between buildings.
  - *Recipes:* raw → intermediate → part → **finished machine / ammo**. A blueprint's bill-of-materials defines the **production order** the line must satisfy.
- **Manual before automation.** Early game, **Fighters** hand-mine ore, run a crude furnace, and hand-assemble weapons — slow, labor-hungry. Research unlocks machines that replace that labor (the automation arc).
- **Ammo is continuous.** Lines also run **ammo** production; machines **consume ammo every battle**, so ammo logistics is a standing constraint, not a one-off.

> **Design rule:** the Creator produces *requirements*; the Factory produces *throughput*. The fun is reconciling an ambitious design with the line (and time, and season) you actually have.

---

## 3. Core loop, four seasons & monthly schedule

### 3.1 Calendar & seasons
- Game starts **Jan 1, Year 1**. Real month lengths (Jan 31, Feb 28/29 leap, …) mapped onto **winter → spring → summer → autumn**.
- **Seasons change three things** (data-driven multipliers so balancing is easy):
  1. **Enemies** — composition, resistances, behavior per season (winter: slow/armored/cold; summer: fast swarms; etc.).
  2. **Labor pace** — frost slows **outdoor assembly & manual work**; mild seasons speed it.
  3. **Heavy transport** — **winter hauling is much harder**; heavy machines need **chains / runners / stronger drives**, or they miss their deadline.

### 3.2 The monthly rhythm (the heartbeat)
Each month is one full loop. Days are the sim's main planning unit; the 15th runs a fine-grained real-time battle.

| Days | Phase | Who | What happens |
|---|---|---|---|
| **1 → ~10** | **Plan / Research / Produce** | Engineers | Research components & buildings (2–5 days → up to a month); factory produces machines + ammo. Pace scales with **assigned engineers × season**. Scouts may already be out revealing future waves. |
| **by day 11** | **Heavy transport deadline** | Engineers | Finished machines hauled to their plots by the path using season-appropriate transport. *If assembly takes A days, transport must finish by day `14 − A`.* |
| **12 → 14** | **On-site assembly** | Engineers | Machines/blockades assembled on the world grid. The **scheduler** tracks each item's timeline and **warns** if it can't be battle-ready by the 14th. |
| **eve of day 14** | **Crew swap** | both | Engineers return to base; **Fighters deploy** — archers raise camps/tents, operators mount the machines. |
| **day 15** | **THE BATTLE (automatic)** | Fighters operate | Big wave all day. **Player changes nothing.** **Dynamic camera** chases the action — machines & blockades in play, enemies arriving and dying — the cinematic payoff. |
| **16 → …** | **Service & salvage** | Engineers + Fighters | Machines **must be serviced** (cost scales with components used + weather); **Fighters search the battlefield** (1–2 days) for roguelike salvage (§5). Then the next month's planning begins. |

### 3.3 Two simulation modes
- **Planning mode** (days 1–14, 16–end): day-granular continuous sim; player freely edits assignments, blueprints, factory, deployment; the sim resolves research/production/transport/assembly progress per day.
- **Battle mode** (day 15): fixed-step real-time deterministic sim (e.g., 20 Hz logic) with **no player input** and the cinematic camera. Fast-forward / skip supported; fully replayable from a seed.

---

## 4. Population system (3 roles) & school

Start-of-game, the player assigns residents to **three roles**. Headcount pools (with optional named "notables" for flavor later).

### 4.1 The three roles
1. **Fighters (defenders / operators / farmers / laborers)** — the workhorse role.
   - *Combat:* fight directly early (archers); later **operate** the defense machines during the 15th-day battle.
   - *Food:* when not fighting, they **farm** — feeding the **whole population plus scout provisions**. Over-committing them (e.g., long battlefield searches) risks **food shortfall**.
   - *Manual labor:* before automation, they hand-mine, run the early furnace, hand-assemble weapons/guns.
   - *Salvage:* 1–2 days after battle, assigned to **search the battlefield**.
2. **Engineers** — build factories, **research**, transport, assemble, and **service** machines. They **rest on the 15th** (the battle is their day off / exam).
3. **Scouts** — far reconnaissance + provisioning.
   - *Provisions & range:* scouts must carry **food** (a drain on the town); **more scouts + more provisions → farther range → more future waves revealed** (months, even ~a year, ahead).
   - *Late-game gear:* **hunting/cooking tools** (extend field autonomy — they supplement, don't replace, town provisions) and **comms devices** (**instant** wave reports instead of reporting on return).

### 4.2 Food economy (the central tension)
- Daily **food produced** (Fighters farming) vs **food consumed** (whole population + provisions carried by active scout expeditions). Shortfall → penalties (slower work, morale, eventually population loss). This is the knob that couples all three roles.

### 4.3 School (reskilling)
- Changing a resident's role sends them to **school for 3 months (~90 days)** — **fully removed** from work, scouting, and combat during that time, then they emerge in the new pool. Makes role allocation a real, costly commitment.

### 4.4 Scaling
- All timed work (research, production, transport, assembly, service) scales with **assigned headcount × season multiplier**, with diminishing returns past a per-task cap (so the player can't dump everyone on one job).

---

## 5. Roguelike salvage, isometric grid, logistics & enemies

### 5.1 Battlefield salvage (the roguelike pull)
- After a battle, remains generate a **loot pool** sized by kills/wave. Fighters assigned to **search** roll outcomes the player can use or ignore, steering their build:
  - a **ready machine component** → attach directly to an existing blueprint;
  - a **research accelerant** → speeds a specific research;
  - a **discovered item** → disassemble to **skip part of the tech tree**.
- Random but **steerable** (choose a search focus); optional (skip searching to keep Fighters farming).

### 5.2 Isometric grid & placement
- **Slightly-isometric** world grid; tiles addressed by `(col,row)` with an **elevation** value.
- **Modules occupy footprints:** 1×1, 2×2, etc. The grid stores **occupancy, terrain type** (affects transport & season effects), and **elevation** (pistons raise z → render above + firing advantage).
- **Zones on one map:** the **city/homes**, a large open **factory yard**, the **path corridor** flanked by **build plots** for machines/blockades, and the **Wilds edge** where the Procession enters and walks the path to the city.

### 5.3 Logistics
- **In-factory:** conveyors route items between buildings (throughput = a real constraint).
- **Town-to-front:** transport machines haul finished builds to plots under seasonal difficulty (winter needs chains/runners).
- **Ammo:** produced continuously, stockpiled, consumed per battle — a standing supply line.

### 5.4 Enemies (the Procession)
- **Data-driven** enemy defs: hp, armor, speed, **resistances/behaviors keyed to season**, special abilities, and **salvage table**.
- Waves authored as **seasonal templates** scaled by elapsed months; **scouts reveal upcoming waves** so planning is informed, not blind.
- Long-run scaling + occasional **monthly "boss"** for camera drama.

---

## 6. Visual direction, camera & UX

### 6.1 Painterly art (and how to afford it)
- **No pixel art, no sterile minimalism, no floating icons** — every object is a painted, textured thing.
- **Pipeline that avoids combinatorial asset blow-up:**
  - Paint each module/building/component once as a **neutral albedo** sprite (atlased).
  - Use **shaders** for variation instead of hand-painting every case: **season tint + snow/wetness overlays**, **day/night lighting ramps**, optional **normal maps** so torches, sunset, and **muzzle flashes** light sprites dynamically.
  - **Parallax painted background plates** per season for depth; particle layer for snow/rain/embers/impacts.
  - AI-assisted painting is viable for first-pass module art, then hand-touched for key hero assets.
- **Isometric depth** sorted by `(row + col + elevation)`, so a piston-raised gun correctly renders above — and shoots over — what's in front of it.

### 6.2 Dynamic battle camera (the 15th)
- A **"cinematographer" system** scores on-screen events (a machine opening fire, a cluster dying, a blockade breaking, a boss cresting) and **smoothly pans/zooms/cuts** between the best beats. It **reads** sim state and never affects it (keeps the battle deterministic/replayable). Player controls: skip, slow-mo, free-look toggle.

### 6.3 UX surfaces (HTML/DOM overlay over the Pixi canvas)
- **Machine Creator** — snap-grid, port highlighting, live validity + derived-stats panel.
- **Factory view** — building palette, conveyor drawing, recipe/throughput readouts, bottleneck hints.
- **Calendar / scheduler** — a **Gantt-like month view** showing each item's research→produce→transport→assemble timeline and a clear **"will it make the 15th?"** status.
- **Population panel** — role pools, assignments, **food balance meter**, school timers.
- **Scout reports** — map of revealed future waves per month/season.
- **Battle HUD** — minimal; ammo/stall timers, camera controls.
- **Clarity:** day/night + season are readable at a glance via grading; warnings (food shortfall, missed deadline, low ammo) are prominent and early.

---

## 7. Technical architecture, saves & phased implementation

### 7.1 Stack
- **TypeScript (strict)**, **Vite** build/dev server.
- **PixiJS v8** renderer (WebGL/WebGPU, Canvas fallback) for the world; **HTML/DOM overlay** (lightweight — hand-rolled or a thin framework) for complex UI panels. Keep **simulation state framework-agnostic**.
- **Deterministic simulation**: seeded RNG, fixed-step battle ticks — required for exact save/load and replayable, camera-driven battles.
- **Testing:** **Vitest** for headless sim/economy/schedule/save tests; Playwright (later) for UI smoke.
- **Compression:** `fflate` (gzip) for save payloads. Optional **Web Worker** for heavy battle resolution to keep UI at 60fps.

### 7.2 Project structure
```
src/
  engine/   renderer, iso camera, input, asset/atlas loader, shaders
  sim/      deterministic core + systems (time, research, production,
            logistics, transport, population, food, battle, salvage)
  data/     component/building/enemy/recipe/research defs (JSON/TS, data-driven)
  ui/       creator, factory, calendar, population, scout, battle HUD
  save/     serialize, compress, indexeddb, cookie-key, migrations, export/import
  scenes/   planning scene, battle scene, menus
```

### 7.3 Core data model (serializable, versioned)
- `GameState { version, seed, calendar{day,month,year,season}, grid, factory, blueprints[], productionOrders[], schedule, population, food, research, scouts, revealedWaves[], salvageInbox, rngState }`
- **Grid:** typed arrays/maps for occupancy, terrain, elevation; modules as `{blueprintId, footprint, origin, z, operatorState}`.
- **Blueprint:** internal construction-grid graph of `components[]` + `ports/links[]`; cached **derived stats** + **bill of materials**.
- **Schedule:** per-item timelines with computed **transport/assembly deadlines** vs day 14; drives the calendar UI + warnings.
- **Simulation architecture:** lightweight **ECS/systems** operating on plain serializable data (no live object graphs that can't be saved). Every system is a pure-ish `(state, dt) → state'`.

### 7.4 Save system (IndexedDB + cookie key)
- Full `GameState` → stable serialize → **gzip** → stored in **IndexedDB** under a **slot id**. Handles MBs comfortably.
- A **small cookie (<1KB)** holds: active slot id, last-played timestamp, **schema version**, and a `hasSave` flag — so the launcher shows **Continue** and knows which slot to load. (This is the "cookie" requirement satisfied correctly; IndexedDB is the real store.)
- **Autosave** at day boundaries and immediately **before/after** the battle; multiple manual slots; **export/import to a downloadable file** for backup/transfer between browsers.
- **Schema versioning + migration functions**; the stored **seed + rngState** make battles exactly replayable.
- *Rationale captured in the plan so it isn't re-litigated:* strict cookies (~4KB each, ~50 max, sent every request) cannot hold this state — hence the cookie-as-pointer design.

### 7.5 Performance
- Sprite **atlasing + batching**, offscreen **culling**, **object pooling** (projectiles/enemies/particles), **spatial partition** (grid/quadtree) for targeting, **LOD** for crowds when zoomed out, sim decoupled from render via fixed timestep, optional Worker for battle math. Target **60fps on mid hardware**.

### 7.6 Phased implementation (MVP → full game)

**Phase 0 — Foundations.** Repo + Vite/TS/Pixi; isometric grid renderer + camera + input; atlas/asset loader; deterministic clock + seeded RNG; state store; **save skeleton** (IndexedDB + cookie key) with round-trip test.

**Phase 1 — MVP vertical slice (the chosen milestone).** One season (summer); a handful of components; a **basic Machine Creator**; one defense lane; a **minimal factory** (2–3 buildings + conveyors) producing **one machine + ammo**; population as **simple pools with a food balance**; the **monthly schedule** gates (research/produce/transport/assemble with the day-11 / day-14 deadlines); **15th-day auto-battle with dynamic camera**; **service + salvage**. ➜ *Proves the entire loop end-to-end.*

**Phase 2 — Seasons & logistics.** All 4 seasons + effects (assembly speed, transport difficulty, enemy variation); transport machines + **winter gear**; **blockades**.

**Phase 3 — Population & scouting.** Full 3-role depth; **school (3-month reskill)**; **scout expeditions** revealing future waves; hunting/comms upgrades; real food pressure.

**Phase 4 — Factory & research depth.** Full research tree; more buildings/components; **manual→automated** extraction arc; richer ammo logistics.

**Phase 5 — Roguelike & content.** Salvage richness; enemy variety/resistances by season; monthly bosses; long-run scaling + balancing.

**Phase 6 — Art & polish.** Painterly pipeline at scale; season/day-night shaders; parallax; battle-camera cinematics; audio; UX polish; performance pass; save robustness (export/import, migrations); accessibility; tutorialization.

---

## Verification (how to test end-to-end)
Because this is greenfield, verification is built in from Phase 0:
- **Dev loop:** `vite` dev server; a debug **"fast-forward to the 15th"** button and a **season/weather override** to exercise edge cases quickly.
- **Deterministic replay test:** same seed + inputs ⇒ identical battle outcome (guards the camera/replay and save integrity).
- **Headless sim tests (Vitest):** schedule deadlines (day-11 transport / day-14 assembly math), food balance, production throughput, research timing, salvage rolls.
- **Save/load round-trip tests:** serialize → gzip → IndexedDB → restore equals original; cookie slot-key resolves Continue; export/import file works; migration from an older schema version.
- **Playable walk-through:** complete one full month (design → produce → transport → assemble → watch the 15th → service → salvage) in the browser.
- **Performance profiling:** battle with a heavy enemy count holds 60fps on mid hardware (pooling/culling/LOD verified).

## Risks & notes
- **Scope is very large** — Phase 1 is deliberately a thin full-loop slice so the fun is validated before deepening; each later phase is independently shippable.
- **Painterly art at scale is the biggest cost** — mitigated by neutral-albedo sprites + shader-driven season/day-night/snow variation (paint once, vary in-engine) and AI-assisted first-pass module art.
- **Determinism discipline** — all sim state must stay serializable and seed-driven; no un-saveable live object graphs. Enforced from Phase 0.
- **Balancing a deep sandbox** — keep all tuning in **data files** (component/enemy/recipe/season multipliers) so iteration doesn't touch engine code.
