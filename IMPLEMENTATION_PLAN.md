# Implementation Plan: *Fifteenth* (Factory-Defense)

## Goal Description

Design and architect **Fifteenth**, a long-form browser-based survival strategy game blending **Tower Defense**, **Factory Automation**, **Sandbox Machine Engineering** (in the spirit of *Minecraft* / *Space Engineers*), and **light Roguelike salvage** inside an expressive, painterly slightly isometric 2D aesthetic inspired by *Disco Elysium*.

Unlike conventional tower defense games built around linear upgrade ladders (`Turret I -> Turret II`), players freely invent their own combat machines, heavy transport rigs, path barricades, and scout equipment from modular components, construct custom factory production lines to manufacture those exact blueprints, manage a three-role populace and fragile food supply across a real four-season calendar, and watch their preparations play out automatically every **15th of the month** through a **purely automatic cinematic Director Camera** — with full progress persisted locally in **IndexedDB**.

---

## Confirmed Decisions & Execution Scope

> [!IMPORTANT]
> **Approved Configuration:**
> - **Tech Stack:** TypeScript 5 (strict) + Vite 6 + **PixiJS v8** (WebGL2 painterly slightly isometric renderer & custom GLSL shaders) + **React 19 / Zustand** (almanac & drafting-table HUD) + **Vitest** (+ `fake-indexeddb`) for headless simulation and persistence tests.
> - **Persistence:** **IndexedDB** (`iron_almanac_db`) with structured versioned save envelopes, checkpoint autosaving, and rolling pre-battle / previous-day recovery snapshots (replacing browser cookies).
> - **Current Execution Scope:** **Phase 1 — Full Month 1 Core Playable MVP** (`Jan 1 -> Jan 14 Evening Handover -> Jan 15 Automated Battle -> Jan 16–18 Servicing, Scavenging & Scouting -> ready for Month 2`). Phases 2–4 remain documented below as the compatible Post-MVP roadmap.
> - **Audio (MVP):** **Minimal** (silent by default with a lightweight, optional Web Audio stub for subtle almanac chimes/cannon cues; full ambient soundscapes deferred to Post-MVP).
> - **Day 15 Battle Camera:** **Purely Automatic Director Camera** (all gameplay and camera pan/zoom inputs are locked during Day 15 so battle day is a hands-off cinematic culmination of the month's logistics).

> [!NOTE]
> **Painterly Visual Pipeline Without External Art Bottlenecks:** To deliver the *Disco Elysium*-inspired painterly look with zero pixel art and zero flat minimalism from Day 1, Phase 1 uses a **procedural oil-and-gouache texture baker** (multi-pass bristle strokes, charcoal contours, underpainting washes cached into WebGL atlases) paired with custom GLSL canvas-weave, seasonal color-grading, and diurnal lighting shaders. Every sprite resolves through an `ArtRegistry` so hand-painted PNG/WebP art can replace procedural assets seamlessly later.

---

## 1. World Concept & Core Theme

### Setting: *The Bastion of Vespera*
Set in a bruised, late-industrial northern frontier rendered like an oil-and-charcoal painting, **Vespera** is the last inhabited crossing guarding a narrow river gorge between the **Sunken Mire** (an expanse of geothermal ash-flats and drowned pine forests) and the inhabited highlands beyond.

- **The Town & Industrial Basin:** Nestled inside a sheltered limestone bowl, Vespera consists of weathered slate-roofed cottages, terraced loam farm plots, an old stone Guildhall/Schoolhouse, and a broad, cleared alluvial flat — **the Factory Basin** — where citizens erect sawmills, smelters, beltways, and gantry yards.
- **The Old Causeway (Defense Corridor):** A single sunken cobble-and-timber road winds out of the northern gorge straight toward the city gate. Flanking shelves along this road form the buildable defensive grid; the road tiles themselves accept **Barricades**.
- **The Fifteenth-Day Tide (The Monsters):** Subterranean gas vents beneath the Mire swell rhythmically with the lunar-tidal cycle, peaking every **15th day of the month**. The pressure drives territorial, mutated frontier fauna and mineral-crusted abominations — **the Mire-Kind** — south down the Causeway in massive seasonal migrations.
- **Why Modular Industrialization?** Cut off from distant capitals, Vespera receives no standardized military hardware. Its stubborn **Guild of Caliper & Forge** must invent bespoke contraptions from salvaged iron, felled timber, brass hydraulics, and recovered beast-carapace — turning drafting-table sketches into improvised production lines before winter locks the mud solid.
- **Why Scouts Matter:** The Mire's fog hides migrating herds miles north of the gorge. Only **Scouts** packed with precious salted bread and dried roots can hike out beyond the cairns to chart which seasonal morphs are gathering months ahead.

---

## 2. Machine Designer, Barricades & Factory Production Lines

There are **no rigid linear turret tiers**. Every defensive weapon, path barricade, hauling rig, and advanced scout kit is designed or configured from unlocked components.

### 2.1 The Machine Designer (3D-Layered Isometric Blueprint Editor)

Players open the **Drafting Table** during preparation to create named blueprints across **four machine categories** (Month 1 MVP includes full Combat Machines, Path Barricades, and Starter Transport Rigs; advanced Scout Kit designer expands in Post-MVP):

| Category | Footprint Range | Height Layers (Z) | Core Function |
| :--- | :--- | :--- | :--- |
| **Combat Machine** | `1x1`, `2x2` (MVP); `2x3`, `3x3` (Post-MVP) | `Z = 0..2` (MVP); `Z = 0..3` (Post-MVP) | Stationary defensive contraption placed on grid pads flanking the Causeway. |
| **Path Barricade** | `1x1`, `2x1` (road-aligned) | `Z = 0..1` | Placed *directly on the enemy path* to physically halt wave progression for simulated battle time (e.g., 25–60 in-game minutes) while absorbing hits and stacking enemies into kill zones. |
| **Transport Rig** | `1x2`, `2x2` (MVP); `2x3` (Post-MVP) | `Z = 0..1` | Heavy hauler built in the factory to move finished Combat Machines & heavy Barricades from the Shipping Yard to roadside positions; customizable for tonnage and winter traction. |
| **Scout Equipment Kit** | Modular Loadout Slots *(Post-MVP full editor; basic Rations/Kit in MVP)* | N/A (Wearable/Packable) | Custom kits combining rucksack volume, hunting/field-cooking tools, winter furs, and long-range communication rigs. |

#### Modular Component Families
1. **Structural Frames & Foundations:**
   - *Timber Cribbing* (light, cheap, fast assembly, low recoil tolerance; MVP starter).
   - *Riveted Iron Frame* (heavy, strong recoil resistance, supports vertical piston towers; MVP researchable).
   - *Reinforced Steel Chassis* *(Post-MVP)* — supports heavy artillery & `Z = 3` towers.
2. **Elevation & Geometry Modules (Pistons & Supports):**
   - *Screw-Jack Column* (`+1 Z`, affordable mechanical lift; MVP starter).
   - *Hydraulic Piston Tower* (`+1` to `+2 Z`, raises weapon decks cleanly above front-row machines, barricades, and tall monsters; grants **Over-Fire Line of Sight** and **+15% range per Z tier**, at the cost of higher mass, base stability requirements, and extra post-battle seal wear; MVP).
   - *Cantilever Outrigger / Counterweight* *(Post-MVP)* — stabilizes heavy upper recoil.
3. **Offensive & Firing Modules:**
   - *Repeater Crossbow Rack*, *Volley Musket Battery* (MVP), plus *Flak Mortar*, *Rotary Autocannon*, *Oil-Pitch Sprayer*, *Harpoon Winch* *(Post-MVP)*.
4. **Ammunition Handling & Automation:**
   - *Wooden Ammo Hopper* (MVP), *Mechanical Belt Feeder* (MVP researchable), plus *Rotary Ammo Drum* & *Steam Auto-Loader* *(Post-MVP — reduces Day 15 Fighter operators needed)*.
5. **Barricade Modules:**
   - *Sharpened Stake Wall* (cheap, stalls light packs ~25 battle minutes; MVP).
   - *Braced Iron Cheval-de-Frise* (stalls armored beasts ~45 battle minutes, deals thorns damage; MVP).
   - *Oil-Soaked Tangle / Piston Ram Barrier* *(Post-MVP)*.
6. **Transport & Winterization Modules:**
   - *Ox/Draft Hitch* (MVP starter), *Iron Snow Chains / Sled Runners* (MVP winter research — halves winter haul penalty & raises frozen-road tonnage limit!), plus *Steam Traction Engine* & *Reinforced Heavy Axle* *(Post-MVP)*.
7. **Scout Survival & Communication Modules:**
   - *Base Ration Rucksack* (MVP — intel delivered upon return), plus *Snare & Field-Cooking Kit* (cuts field ration burn 35–55%), *Brass Heliograph*, and *Spark-Gap Radio* *(Post-MVP — instant wave telemetry)*.

#### Blueprint Validation & Live Telemetry
As components snap onto the `(x, y, z)` blueprint grid, the **Blueprint Compiler** validates:
- **Structural Continuity:** Every block must trace support to `Z = 0`; upper layers cannot exceed base frame load or recoil limits.
- **Ammo Continuity:** Firing modules must connect (directly or via an internal feeder/chute) to an ammo hopper or conveyor intake port.
- **Crew Access:** Non-automated firing stations require at least one reachable `Operator Seat` (occupied by a Fighter on Day 15).
- **Derived Stats Output:** Total Weight (`tons`), Footprint, Crew Slots, Ammo Type & Burn Rate, Estimated Production Engineer-Days, On-Site Assembly Days, Required Transport Tier, Weather Wear Rating, and the exact **Required Factory Process Graph**.

### 2.2 Factory Production Lines (Blueprint-to-Factory Compiler)

Designing a machine does not conjure it into existence — the player must build a factory line capable of executing the blueprint's **Bill of Materials (BOM)** and **Fabrication Process Graph**.

```mermaid
flowchart LR
    Raw["Raw Extraction\n(Manual Labor -> Automated Extractors)"] --> Refine["Refinement\n(Sawmill, Bloomery / Smelter)"]
    Refine --> Parts["Component Fabrication\n(Timber Workshop, Machining / Munitions Press)"]
    Parts --> Feed["Logistics\n(Manual Haulers -> 1x1 Conveyor Belts)"]
    Feed --> Gantry["Assembly Bay / Gantry\n(Assigned Blueprint + Engineers)"]
    Gantry --> Yard["Shipping Yard\n(Crated Machine)"]
    Yard --> Hauler["Transport Rig\n(Adapted to Mass & Season)"]
    Hauler --> Site["Causeway Grid Pad\n(On-Site Assembly by Engineers)"]
```

- **Month 1 MVP Factory Flow:**
  - Starts with manual Fighter gathering (Timber, Bog Iron) and hand-crafted bolts, transitioning quickly into `2x2` **Sawmill**, `2x2` **Bloomery Smelter**, `2x2` **Munitions Press**, `1x1` **Roller Conveyor Belts**, and a `2x2` **Assembly Bay** where Engineers manufacture player-designed blueprints and crate them into the Shipping Yard.
- **Production Line Matching Rule:** An `Assembly Bay` assigned Blueprint `X` displays the exact BOM & required upstream stations for `X` (e.g., `4x Planks`, `3x Iron Plates`, `1x Piston Assembly`). Items flow in via connected belts or manual runner tasks; assigned Engineers convert them into completion progress every work-hour.

---

## 3. Core Gameplay Loop, 4 Seasons & Strict Monthly Schedule

### 3.1 Gregorian Calendar & Real Month Lengths
- Starts on **Year 1, January 1, 06:00**.
- Uses exact real calendar month lengths: Jan (`31`), Feb (`28`, or `29` on leap years), Mar (`31`), Apr (`30`), May (`31`), Jun (`30`), Jul (`31`), Aug (`31`), Sep (`30`), Oct (`31`), Nov (`30`), Dec (`31`).
- **Month 1 Opening Scramble (`Jan 1 -> Jan 15`):** A tight 14-day survival window in dead Winter where players must allocate citizens, stabilize food, design & manufacture their first barricade and elevated combat machine, transport before the Day 11 cutoff, assemble on Days 12–14, survive Jan 15, and perform Day 16–18 servicing & scavenging.
- **Emergent Calendar Tension (Multi-Month):** Subsequent cycles span 28–31 days (Feb 15 -> Mar 15 being a brutal 28-day winter crunch!).

### 3.2 Four Seasons & Gameplay Modifiers
*(The calendar & seasonal modifier table are implemented in full in `src/sim/calendar.ts` & `catalog.ts`; Month 1 MVP actively exercises **Winter**, with Spring/Summer/Autumn visual palettes & full seasonal rosters expanding in Phase 2.)*

| Season | Calendar Months | Enemy Profile | Work & Assembly Pace | Heavy Transport | Food & Farming |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Winter** *(Active in MVP)* | Dec, Jan, Feb | **Rime-Back Stalkers & Glacier Brutes** (cold-resistant, slower, high armor; tall Brutes block `Z = 0` LoS). | Outdoor assembly `-35%` speed; indoor factory `-10%`; higher frost wear on pistons. | **Severe penalty (`-55%` speed / weight cap halved)** unless Transport Rig has Snow Chains or Sled Runners. | Fields frozen (`0%` field harvest); town survives on Granary reserves + low-yield winter root-cellar/foraging labor. |
| **Spring** *(Phase 2)* | Mar, Apr, May | **Bog-Leeches & Silt-Spitters** (fast low swarms + corrosive bile increasing wear). | Mud slows movement `-15%`; wet corrosion adds `+20%` maintenance wear. | Mud penalty (`-25%`) on unpaved approaches. | Planting season (high Fighter labor demand). |
| **Summer** *(Phase 2)* | Jun, Jul, Aug | **Cinder-Skitterers & Sun-Scorched Rams** (massive swarms & barricade chargers). | Peak outdoor assembly (`+10%`, long daylight). | Optimal dry roads (`100%` baseline). | Cultivation & early harvest; clear heliograph comms. |
| **Autumn** *(Phase 2)* | Sep, Oct, Nov | **Iron-Husk Juggers & Mist-Weavers** (heavy barricade crushers + fog cloakers). | Shortening days (`-10%` outdoor pace); rain rust. | Wet leaves/clay (`-15%`); final safe window for heavy winter deployments. | **Peak Harvest Window** to stockpile winter granary reserves. |

### 3.3 The Monthly Logistics Cycle (Days 1 to 31)

```mermaid
stateDiagram-v2
    [*] --> PrepPhase: Jan 1 (or Day 16 of Prev Month)
    state PrepPhase {
        [*] --> BuildAndProduce: Days 1-10 (Research, Factory Runs, Farming/Food, Scouting)
        BuildAndProduce --> TransportWindow: Latest Dispatch Deadline (e.g. Day 11)
        TransportWindow --> OnSiteAssembly: Days 12-14 (Engineers Assemble on Causeway Grid)
        OnSiteAssembly --> CrewHandover: Day 14 Evening (18:00-22:00)
    }
    CrewHandover --> BattleDay: Day 15 (06:00-20:00)
    state BattleDay {
        [*] --> AutomatedCombat: Controls & Camera Strictly Locked — Engineers Rest
        AutomatedCombat --> DirectorCamera: Purely Automatic Director Camera Tracks Action
        DirectorCamera --> BattleResolution: Wave Repelled or City Breached
    }
    BattleResolution --> PostBattleOps: Day 16 Dawn (Wear Applied + Corpses Spawned)
    PostBattleOps --> PrepPhase: Days 16-18 (Mandatory Servicing + Battlefield Scavenging)
```

#### Strict Logistics Deadlines & Rules
1. **Production & Research Duration:** Projects span **2–5 days** (barricades, crossbows, winter snow chains) up to **20–30 days** (late-game mega-machines). Speed scales with assigned Engineers:
   `effectiveRate = baseRate * (1 + 0.75 * (engineers - 1)) * seasonWorkModifier`.
2. **Transport Deadline Math:**
   - Every crated machine in the Shipping Yard calculates its **Latest Dispatch Day**:
     `deadlineDay = 14 - ceil(assemblyDays) - ceil(transportDays) + 1`.
   - *Example:* A machine requiring `1 day` haul + `3 days` outdoor assembly must depart **by Day 11 at the latest** (haul on Day 11; assembly across Days 12, 13, 14). In Winter without Snow Chains, a 2-day haul pushes the deadline back to **Day 10** (or **Day 9** with longer frost assembly)!
3. **Evening of Day 14 — Crew Handover (18:00–22:00):**
   - Engineers pack tools and return inside Vespera (guaranteed rest on Day 15).
   - Fighters leave workshops/fields, light warm oil lanterns along the Causeway, pitch archer field tents, top up machine ammo hoppers, and mount completed combat machines.
   - Any machine below `100%` assembly remains tarped and inoperable on Day 15.
4. **Day 15 — Automated Battle Day (06:00–20:00):**
   - **Zero Direct Intervention & Purely Automatic Camera:** All build, assignment, and manual camera pan/zoom controls are locked. Only playback speed (`1x` / `2x`) remains accessible.
   - **Barricades:** Physically halt advancing monster columns for simulated battle minutes (e.g., 25–45 battle minutes while monsters bash the barrier), concentrating foes beneath elevated piston fire and archer volleys.
5. **Days 16–18 — Mandatory Post-Wave Servicing & Scavenging:**
   - Fired/exposed machines accumulate **Wear (`0–100%`)** scaled by shots fired, component complexity (pistons wear faster than timber frames), battle damage, and Winter frost. Below `80%` condition, jam rates climb steadily; Engineers must be scheduled onto field maintenance routes before the next wave.
   - Slain monsters leave recoverable corpses/remnants for **Days 16–18** before Winter snow buries them. Fighters diverted to scavenge unlock Roguelike finds while straining the town's food balance.

---

## 4. Population System, Food Economy, Scouts & School

At the start of a run (`Jan 1, Year 1`), Vespera starts with **18 citizens** allocated across **3 strict roles**:

| Role | Core Responsibilities | Day 15 Behavior | Key Trade-off |
| :--- | :--- | :--- | :--- |
| **Fighters** *(Defenders / Farmers / Manual Laborers)* | 1. **Food Production** (winter root-cellar/foraging in Month 1; full Spring–Autumn farming in Phase 2).<br>2. **Manual Industry** (chopping timber, digging bog iron, manual bolts/parts before automation).<br>3. **Post-Battle Scavenging** (Days 16–18).<br>4. **Combat & Machine Operation** (archers + machine gunners). | Move out evening of Day 14; fight as archers or operate machines all Day 15. | Every hour spent mining, smelting, or scavenging steals labor from **food production**. Automating factories frees Fighters! |
| **Engineers** | Building factories & belts, researching techs, operating Assembly Bays, driving Transport Rigs, on-site assembly, and post-wave machine servicing. | **Rest day** inside Vespera (zero work on Day 15). | Too few = missed Day 11 deadlines & unserviced jamming guns. Too many = food shortage & under-crewed machines. |
| **Scouts** | Depart north into the Mire with packed granary rations to reveal future monthly waves (enemy archetypes, counts, elite traits). | Remain on expedition if deployed, or stay in reserve at base. | Withdraw upfront rations from the Granary and do zero base labor while deployed — but reveal upcoming threats early. |

### Key Workforce Mechanics
- **Food Economy:** Base consumption `1.0` Food/day per citizen (`1.2` on Day 15 combat or heavy scavenging; `1.8` upfront packed rations/day per deployed Scout). Month 1 starts with a Winter Granary reserve (`260 Food`) so players immediately feel the Winter deficit and must balance Fighter food-foraging/tending against manual logging, mining, scout rations, and Day 16 scavenging. Starvation (`Granary = 0`) penalizes work pace (`-40%`) and accuracy (`-25%`).
- **Scouts (MVP + Post-MVP Expansion):**
  - *Month 1 MVP:* Dispatch 1–4 Scouts with chosen ration days (`4–20 days`). More scouts + more rations travel farther north and reveal **Feb 15** (and **Mar 15** with deep rations) upon returning to base.
  - *Post-MVP (Phase 3):* Craftable **Hunting & Field-Cooking Kits** (cut ration burn 35–55% without removing base rations completely) and **Heliograph / Spark-Gap Radio** comms transmitting intel immediately upon sighting.
- **Guild Schoolhouse (3-Month Retraining):**
  - Data model and enrollment UI included in MVP (`graduationDate = addCalendarMonths(date, 3)`): enrolling any citizen locks them out of work, combat, and scouting for **3 exact calendar months** (while still eating `1.0` Food/day), surfacing their exact graduation date in the Calendar panel.

---

## 5. Roguelike Salvage, Isometric Grid, Logistics & Enemies

### 5.1 Roguelike Battlefield Remnants (Days 16–18)
Assigning Fighters to scavenge after the Jan 15 battle generates **2–3 randomized Salvage Finds**, each offering an actionable roguelike decision (*Take*, *Store*, or *Skip*):
1. **Ready-to-Bolt Component:** Unique 1-off part (e.g., *Chitin-Sealed Piston Cylinder* with zero winter seal wear, or *Frost-Hardened Crossbow Limbs*) placed straight into the Machine Designer's **Salvage Tray** — mountable without manufacturing it!
2. **Research Breakthrough Specimen:** Cuts remaining research time on a matching tech node by `45–60%`.
3. **Reverse-Engineerable Artifact:** Assigned to Engineers (`3–5` Engineer-days) to unlock a higher-tier component or building directly, **bypassing prerequisites**.

### 5.2 Unified Slightly Isometric Grid & Footprints
- **World Map (`48 x 36` logical tiles for crisp Month 1 MVP density; scalable to `64 x 48`):**
  - **Northern Causeway & Defense Terraces:** Winding `2`-tile-wide cobbled gorge road accepting `1x1` and `2x1` **Barricades**, bordered by flat buildable defense pads (`1x1`, `2x2`).
  - **City Gate, Cottages, Schoolhouse & Granary (Center-South):** Visual heart of Vespera.
  - **Winter Terraced Fields (East):** Snow-dusted plots for winter root-cellar/foraging (blooming across seasons in Phase 2).
  - **Open Factory Basin (South-West):** Broad `20 x 16` buildable industrial grid for `2x2` factories, `1x1` roller conveyors, and the Shipping Yard.
- **Elevation (`Z = 0..2` in MVP):** Machines elevated on Screw-Jack Columns or Hydraulic Pistons visibly rise above ground units and barricades, gaining **Over-Fire Line of Sight** past front-row machines and towering *Glacier Brutes*, plus `+15%` range per elevation tier.

### 5.3 Ammunition Economy
- Firing modules consume typed ammo (`Bolts`, `Blackpowder Rounds`).
- Early workshops & the `2x2` **Munitions Press** produce ammo continuously; on Day 14 evening, Fighters load stockpiled ammo into machine hoppers (or belts feed roadside buffers directly). Running dry mid-battle silences the weapon until the wave ends.

### 5.4 Month 1 MVP Winter Enemy Roster (Plus Post-MVP Seasons)
- **Month 1 Active (Winter):**
  1. ***Rime-Back Stalker*:** Armored frost-plated runner; resists light glancing hits; leaves frost wear on barricades it attacks.
  2. ***Glacier Brute* (Wave Elite):** Towering hunched ice-and-bone behemoth; blocks `Z = 0` ground line-of-sight behind it and smashes wooden stakes rapidly — rewarding **piston-elevated `Z >= 1` fire** and **braced iron barricades**!
- **Post-MVP Seasonal Expansions (Phase 2):** Spring (*Bog-Leech Pack*, *Silt-Spitter*), Summer (*Cinder-Skitterer*, *Sun-Scorched Ram*), Autumn (*Iron-Husk Jugger*, *Mist-Weaver*).

---

## 6. Visual Direction, Painterly Rendering Pipeline, Camera & UX

### 6.1 Painterly Slightly Isometric 2D Aesthetic (*Disco Elysium* Inspiration)
- **Strict Visual Standard:** Zero pixel art, zero flat minimalist vectors, zero floating UI icons standing in for world structures. Every structure, timber beam, piston, archer tent, and monster renders as a grounded, brush-textured oil-and-charcoal painting element with soft directional shadows.
- **Dimetric ("Slightly Isometric") Projection:**
  - `tileW = 96px`, `tileH = 52px`, `zStep = 36px`:
    - `screenX = (gridX - gridY) * (tileW / 2)`
    - `screenY = (gridX + gridY) * (tileH / 2) - z * zStep`
  - Showcases piston elevation clearly while keeping conveyor belts and multi-tile footprints effortless to read.
- **Hybrid Painterly Rendering Pipeline (PixiJS v8 + WebGL2):**
  1. **Procedural Impasto Atlas Baker (`painterlyAtlas.ts`):** Pre-bakes layered Canvas2D gouache washes, directional bristle strokes, and charcoal ink contours into PixiJS textures at startup (with `ArtRegistry` overrides for future hand-painted PNG/WebP sheets).
  2. **Soft Blended Terrain Chunks:** Snow-crusted cobbles, frost-bitten mud, and factory earth painted with feathered organic transitions; subtle chalk drafting gridlines appear *only* during placement mode.
  3. **Custom GLSL Post-Processing (`shaders.ts`):** World-anchored subtle canvas-linen texture, Winter Prussian-blue/ochre color grading, drifting painted snow particles, and 24-hour diurnal lighting with warm additive oil-lantern pools (especially dramatic during the **Day 14 Evening Handover**).

### 6.2 Tactile Almanac & Drafting-Table UX
- **Top Almanac Ribbon:** `Year 1 · Jan 11 · Winter`, Day/Night brass dial, Speed (`Pause`, `1x`, `2x`, `4x`), Wave Countdown badge, Food Balance readout (`Granary + Projected Daily Net`), Role counts, and IndexedDB Save status (`Saved · Jan 11`).
- **Machine Designer Overlay:** Slightly isometric `Z`-layer drafting board (`Layer 0 / 1 / 2`), component & Salvage trays, live structural/ammo validation, and derived Factory BOM + Production/Assembly Day estimates.
- **Logistics Calendar Drawer:** Shows Days `1–31` with vermilion wax-sealed **Day 15**, active tasks, explicit **Latest Dispatch Day** warnings (e.g., Day 11 cutoff), assembly timelines, servicing tasks, scout ETAs, and School graduations.
- **Population & Scout Ledger:** Role allocations, Fighter work sliders (Food / Manual Gathering / Scavenging), School 3-month enrollment, and Scout expedition dispatch + revealed Feb 15 Wave Dossier.
- **Salvage Sheet (Days 16–18):** Illustrated field-journal cards for post-battle roguelike choices.
- **Minimal Audio (MVP):** Muted/minimal by default with an optional subtle audio toggle providing lightweight procedural Web Audio cues (day-bell chime, blueprint snap, distant Day 15 artillery thud).

### 6.3 Day 15 Purely Automatic Director Camera
During Day 15 (`phase === 'battle'`), **manual camera pan, drag, and zoom are completely locked** alongside all build/edit UI. The spring-damped **Director Camera** autonomously orchestrates the battle broadcast:
- **Opening Establishing Sweep (06:00):** Smooth glide from Vespera's walls up the lantern-lit Causeway into the misty gorge as the first *Rime-Back Stalkers* emerge.
- **Event-Driven Shot Scorer (evaluated every 1.5s, min hold 3.5s for cinematic stability):**
  - `+100`: Wave first contact with a **Barricade** (zooms in to `1.35x` as monsters stack up and hammer stakes).
  - `+90`: Elevated **Piston Machine** unleashes a volley over front-line units or a *Glacier Brute*.
  - `+85`: Elite *Glacier Brute* entry or kill (subtle `0.65x` 0.8s impact slow-mo + gentle camera shake).
  - `+80`: Critical drama — barricade shatters, unserviced machine jams, or ammo hopper runs empty.
  - `+60`: Archer camp volleys firing from field tents.
- **Dusk Closing Shot:** Pulls back over the snow-and-ash battlefield as the last monster falls, transitioning cleanly into **Day 16 Dawn** when player controls and camera unlock.

---

## 7. Detailed Technical Architecture, IndexedDB Persistence & Roadmap

### 7.1 High-Level System Architecture

```mermaid
flowchart TB
    subgraph BrowserApp["Browser Application (Vite + TypeScript)"]
        UI["React 19 + Zustand HUD\n(Almanac, Drafting Table, Calendar, Ledger)"]
        Renderer["PixiJS v8 WebGL2 Renderer\n(Painterly Atlas Baker, Iso Scene, Shaders, Auto Director Cam)"]
        Sim["Pure Deterministic Simulation Core (src/sim)\n(Calendar, Economy, Factory, Blueprint Compiler, Combat)"]
        Persist["IndexedDB Persistence Engine (src/persistence)\n(Compact Codec + Versioned Envelopes + Rolling Backups)"]
    end

    UI <-->|"Commands & Read-Only Snapshots"| Sim
    Renderer <--|"Interpolated Render State"| Sim
    Sim <-->|"Checkpoint & Debounced Autosave"| Persist
    Persist <-->|"Async Transactions (saves + blueprints stores)"| IDB[("Browser IndexedDB\n(iron_almanac_db)")]
```

**Separation Guarantee:** `src/sim/` contains **zero imports** from React, PixiJS, or browser DOM APIs, enabling fast, deterministic Vitest unit and full-month soak tests directly in Node.

### 7.2 Core Data Models (`src/sim/types.ts`)

```typescript
export type Season = 'winter' | 'spring' | 'summer' | 'autumn';
export type CitizenRole = 'fighter' | 'engineer' | 'scout';
export type MachineCategory = 'combat' | 'barricade' | 'transport' | 'scout_kit';

export interface GameDate {
  year: number;       // starts at 1
  month: number;      // 1..12
  day: number;        // 1..31 (Gregorian + leap year)
  hour: number;       // 0..23.99
}

export interface BlueprintModule {
  id: string;
  componentId: string;
  x: number;          // local footprint X (0..2)
  y: number;          // local footprint Y (0..2)
  z: number;          // elevation tier (0..3)
  rotation: 0 | 1 | 2 | 3;
  isSalvageUnique?: boolean;
}

export interface MachineBlueprint {
  id: string;
  name: string;
  category: MachineCategory;
  footprintW: number; // 1..3
  footprintH: number; // 1..3
  modules: BlueprintModule[];
  compiled: CompiledBlueprintStats; // recomputed deterministically on load/edit
}

export interface CompiledBlueprintStats {
  valid: boolean;
  validationErrors: string[];
  massTons: number;
  maxElevationZ: number;
  crewSlots: number;
  requiredTransportTier: number;
  productionEngineerDays: number;
  baseAssemblyDays: number;
  baseWearPerWave: number;
  bom: Record<string, number>;
  requiredStations: string[];
  weapons: WeaponMountSpec[];
  barricadeDelayMinutes: number;
  ammoCapacity: number;
}

export interface GridEntity {
  id: string;
  kind: 'factory' | 'belt' | 'combat_machine' | 'barricade' | 'city_building';
  defId: string;
  x: number;
  y: number;
  w: number;
  h: number;
  rotation: 0 | 1 | 2 | 3;
  state: 'constructing' | 'active' | 'assembling' | 'damaged' | 'needs_service';
  progress: number;   // 0..1
  condition: number;  // 0..100 maintenance condition
  ammoStored: Record<string, number>;
  assignedBlueprintId?: string;
}

export interface ScheduledTask {
  id: string;
  type: 'research' | 'produce' | 'transport' | 'assemble' | 'service' | 'reverse_engineer';
  targetId: string;
  assignedEngineers: number;
  workRemaining: number; // engineer-hours
  workTotal: number;
  startedOn: GameDate;
  deadlineDay?: number;  // logistics cutoff (e.g. Day 11)
}

export interface Citizen {
  id: string;
  name: string;
  role: CitizenRole;
  assignment: string;    // 'food' | 'manual_gather' | 'scavenge' | taskId | expeditionId
  schoolRetrain?: {
    targetRole: CitizenRole;
    graduationDate: GameDate; // exact +3 calendar months
  };
}

export interface ScoutExpedition {
  id: string;
  scoutIds: string[];
  departedOn: GameDate;
  rationsRemaining: number;
  maxDaysOut: number;
  daysElapsed: number;
  hasHuntingKit: boolean;
  commsType: 'none' | 'heliograph' | 'radio';
  pendingIntelWaveIndices: number[];
  transmittedWaveIndices: number[];
}

export interface GameState {
  schemaVersion: number;
  rngSeed: number;
  date: GameDate;
  phase: 'preparation' | 'handover' | 'battle' | 'game_over';
  bastionHp: number;
  bastionMaxHp: number;
  resources: Record<string, number>;
  unlockedTechIds: string[];
  salvageInventory: SalvageItem[];
  blueprints: MachineBlueprint[];
  cratedMachines: CratedMachine[];
  gridEntities: GridEntity[];
  citizens: Citizen[];
  tasks: ScheduledTask[];
  expeditions: ScoutExpedition[];
  revealedWaves: Record<number, WaveForecast>;
  battlefieldRemnants: BattlefieldRemnant[];
  stats: { wavesSurvived: number; totalKills: number };
}
```

### 7.3 IndexedDB Persistence Architecture (`src/persistence/`)

Moving saves to **IndexedDB** eliminates browser cookie size caps, prevents HTTP header bloat, and allows generous multi-slot and rolling-backup persistence.

#### Database Schema (`iron_almanac_db`, Version `1`)
1. **Object Store `saves` (`keyPath: 'slotId'`):**
   - `active_run`: Primary auto-saved campaign state.
   - `backup_prev_day`: Automatically rotated snapshot from the start of the previous calendar day.
   - `backup_pre_battle`: Automatically captured at **Day 14, 18:00** right before battle lock, guaranteeing clean recovery if anything unexpected occurs.
   - `manual_1`..`manual_3`: Optional player-triggered named save slots.
2. **Object Store `blueprint_library` (`keyPath: 'id'`):**
   - Stores reusable player-designed machine blueprints so favorite contraptions can optionally persist across runs.

#### Save Envelope & Integrity (`src/persistence/idbStorage.ts`)
```typescript
export interface SaveEnvelope {
  slotId: string;
  schemaVersion: number;
  savedAt: number;            // epoch ms
  checksum: string;           // lightweight FNV-1a integrity hash of canonical state
  summary: {
    year: number;
    month: number;
    day: number;
    season: Season;
    wavesSurvived: number;
    bastionHp: number;
    citizenCount: number;
  };
  payload: SerializedGameState; // derived fields (like compiled blueprint stats) stripped & recompiled on load
}
```
- **Automatic Save Triggers:**
  1. Every calendar day rollover (`06:00`), rotating `active_run -> backup_prev_day`.
  2. Upon saving a Machine Blueprint, placing/removing a building, dispatching transport/scouts, or resolving Day 16 Salvage.
  3. At Day 14 Handover (`backup_pre_battle`) and immediately upon Day 15 Victory (`active_run`).
  4. Debounced save on `visibilitychange` (`document.visibilityState === 'hidden'`).
- **Corruption Recovery & Migration:** On startup, `loadActiveRun()` validates `schemaVersion` (running pure migration transforms if upgraded) and verifies `checksum`. If `active_run` is missing or invalid, it automatically falls back to `backup_prev_day` or `backup_pre_battle` with a clear non-intrusive Almanac notice.
- **Export / Import JSON:** Also exposes a lightweight JSON file export/import button in the Save Drawer for easy manual backups.

### 7.4 Phased Roadmap (MVP Now -> Post-MVP Expansion)

#### Phase 1 — Month 1 Core Playable MVP *(Immediate Execution Target)*
*Delivers the complete, playable January 1 -> January 18+ survival loop:*
- Project scaffolding (Vite 6 + TypeScript 5 + PixiJS v8 + React 19 + Zustand + Vitest + `fake-indexeddb`).
- Headless simulation core: Gregorian calendar (`Jan 1, Year 1`), Winter season modifiers, 24h Day/Night clock, 3 Citizen roles + starting allocation, Food Granary economy, manual Fighter gathering vs food work, starter Research queue, and School 3-month enrollment tracking.
- **Machine Designer:** `1x1` & `2x2` footprints, `Z = 0..2` layers (Timber/Iron Frames, Screw-Jack & Hydraulic Pistons, Crossbow Rack, Volley Musket, Ammo Hopper, Belt Feeder, Stake & Braced Iron Barricades, Starter Ox-Cart Transport Rig + Winter Snow Chains).
- **Factory & Logistics Pipeline:** `2x2` Sawmill, Bloomery Smelter, Munitions Press, Assembly Bay, `1x1` Roller Conveyors, Shipping Yard, **Latest Dispatch Day** warnings (e.g., Day 11), Transport to Causeway pad, On-Site Assembly (`Days 12–14`), and **Day 14 Evening Crew Handover**.
- **Day 15 Automated Battle:** Locked controls + **Purely Automatic Director Camera**, physical barricade wave-halt timers, piston-elevated LoS & range bonus over ground units/*Glacier Brutes*, ammo consumption & dry-fire, archer fallback, and 2 Winter enemy archetypes (*Rime-Back Stalker* & *Glacier Brute*).
- **Day 16–18 Post-Battle Loop:** Mandatory machine wear & Engineer servicing, Fighter battlefield scavenging with all **3 Roguelike Salvage types**, and Scout expeditions revealing the **Feb 15** wave.
- **Painterly Slightly Isometric Renderer v1:** Procedural impasto-textured terrain, modular multi-Z machine rendering, snow particles, Day/Night lighting + Day 14 lantern glow, and minimal optional Web Audio cues.
- **IndexedDB Persistence:** Full save/load/autosave + rolling backup recovery verified across reloads.

#### Phases 2–4 — Post-MVP Roadmap *(Deferred Until After Month 1 MVP Verification)*
- **Phase 2 (Full 4 Seasons & Deep Automation):** Spring/Summer/Autumn visual palettes, weather shaders (rain, heat haze, fog/leaves), seasonal farming cycle, full 8+ enemy roster, advanced conveyors/splitters/extractors/`3x3` Heavy Gantries, Field Ammo Belt Feeders, Steam Traction Transport Rigs.
- **Phase 3 (Deep Scouting & Sandbox Expansion):** Scout Hunting/Field-Cooking Kits, Heliograph & Spark-Gap Radio instant comms, `3x3` Mega-Chassis, Oil-Pitch Sprayers, Harpoon Winches, Steam Auto-Loaders, full Tech Tree with Reverse-Engineering bypasses.
- **Phase 4 (Long-Run Balance & Full Soundscape):** Endless multi-year wave generator, seasonal disaster events, full procedural ambient/combat Web Audio soundscape, 60 FPS large-factory profiling.

---

## Proposed Changes (Phase 1: Month 1 Playable MVP)

Once approved, Phase 1 will initialize `c:\Users\Admin\Projekty\Factory-Defense` with the following modular structure:

### Project Configuration & Tooling
#### [NEW] [package.json](file:///c:/Users/Admin/Projekty/Factory-Defense/package.json)
Scripts (`dev`, `build`, `preview`, `test`, `typecheck`) and dependencies (`pixi.js`, `react`, `react-dom`, `zustand`) plus dev dependencies (`vite`, `typescript`, `vitest`, `fake-indexeddb`, `@vitejs/plugin-react`).
#### [NEW] [tsconfig.json](file:///c:/Users/Admin/Projekty/Factory-Defense/tsconfig.json)
Strict TypeScript configuration with clean path aliases (`@sim/*`, `@render/*`, `@ui/*`, `@persist/*`).
#### [NEW] [vite.config.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/vite.config.ts)
Vite 6 configuration with React plugin, path aliases, and Vitest test setup.
#### [NEW] [index.html](file:///c:/Users/Admin/Projekty/Factory-Defense/index.html)
Entry HTML loading painterly serif/almanac typography and mounting the full-viewport PixiJS canvas + React HUD.

---

### Headless Simulation Core (`src/sim/`)
#### [NEW] [types.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/types.ts)
Canonical state interfaces (`GameState`, `GameDate`, `MachineBlueprint`, `GridEntity`, `Citizen`, `ScheduledTask`, `ScoutExpedition`, `WaveForecast`, `SalvageItem`, `BattleState`).
#### [NEW] [calendar.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/calendar.ts)
Gregorian calendar math (leap years, exact month days, exact `+3 calendar months` School graduation, season lookup, and logistics `deadlineDay` computation).
#### [NEW] [catalog.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/catalog.ts)
Month 1 component library (frames, pistons, weapons, ammo hoppers, barricades, winter transport), starter factory buildings, research tree, seasonal modifiers, Winter enemies, and roguelike salvage pools.
#### [NEW] [blueprintCompiler.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/blueprintCompiler.ts)
Validates `(x, y, z)` custom machine designs (structural support, piston limits, recoil tolerance, ammo path, crew seats) and synthesizes BOM, required factory stations, production days, assembly days, and combat/barricade specs.
#### [NEW] [economy.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/economy.ts)
Three-role workforce scheduler, food economy & winter deficit forecast, manual Fighter work vs food vs scavenging, Engineer scaling math, School retraining enrollment, and Scout expedition/ration resolution.
#### [NEW] [factory.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/factory.ts)
Multi-tile grid placement validation, factory crafting & `1x1` conveyor item movement, Assembly Bay blueprint production, Transport Rig dispatch (with Winter penalty & Snow Chains check), on-site assembly, and post-wave servicing.
#### [NEW] [battleSim.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/battleSim.ts)
Deterministic Day 15 combat simulation: wave spawning, pathing, **barricade halt timers**, elevated piston LoS/range bonuses, ammo consumption & dry-fire, wear jam rolls, archer camp combat, weighted Director Camera event stream, and Day 16 wear + corpse/salvage generation.
#### [NEW] [engine.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/sim/engine.ts)
Top-level simulation controller managing time progression, Day 14 evening handover, Day 15 locked battle phase, Day 16–18 recovery loop, and deterministic command dispatch.

---

### IndexedDB Persistence Engine (`src/persistence/`)
#### [NEW] [codec.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/persistence/codec.ts)
Strips derived/recomputable fields (recompiling blueprints deterministically on load), produces canonical serializable payloads, computes FNV-1a integrity checksums, and handles schema version migrations.
#### [NEW] [idbStorage.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/persistence/idbStorage.ts)
Async IndexedDB wrapper (`iron_almanac_db`) managing `saves` (`active_run`, `backup_prev_day`, `backup_pre_battle`, `manual_*`) and `blueprint_library`, automatic corruption fallback, and JSON export/import.

---

### Painterly Slightly Isometric Renderer (`src/render/`)
#### [NEW] [isoMath.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/render/isoMath.ts)
Dimetric `(gridX, gridY, z) <-> (screenX, screenY)` projection, inverse tile picking, and composite depth-sort key calculation.
#### [NEW] [painterlyAtlas.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/render/painterlyAtlas.ts)
Procedural Canvas2D oil/gouache/charcoal texture generator baking Winter terrain, cobble Causeway, factory workshops, modular machine parts, pistons, barricades, lanterns, and Winter monsters into PixiJS textures (with `ArtRegistry` overrides).
#### [NEW] [shaders.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/render/shaders.ts)
Custom PixiJS v8 GLSL filters for world-anchored canvas-weave glazing, Winter palette grading, and 24-hour diurnal lighting + warm lantern glow.
#### [NEW] [directorCamera.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/render/directorCamera.ts)
Spring-damped camera controller supporting smooth pan/zoom during Preparation and **purely automatic Event-Driven Director Mode** during Day 15 battles.
#### [NEW] [WorldStage.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/render/WorldStage.ts)
Main PixiJS v8 scene manager rendering layered terrain, placement previews, multi-tier piston machines, Day 14 lantern handover, snow particles, and Day 15 projectiles/effects.
#### [NEW] [minimalAudio.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/render/minimalAudio.ts)
Lightweight, muted-by-default Web Audio API cue helper (optional subtle almanac chime / artillery thud) keeping MVP audio minimal.

---

### Painterly HUD & Interactive Editors (`src/ui/`)
#### [NEW] [store.ts](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/store.ts)
Zustand store bridging simulation snapshots, command dispatch, IndexedDB autosave status, and modal state.
#### [NEW] [AlmanacBar.tsx](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/AlmanacBar.tsx)
Top parchment-and-brass ribbon: Date (`Year 1 · Jan 1 · Winter`), Day/Night dial, Speed controls, Wave countdown, Food forecast, Population counts, Audio toggle, and IndexedDB Save drawer trigger.
#### [NEW] [MachineDesignerModal.tsx](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/MachineDesignerModal.tsx)
Interactive slightly isometric `Z`-layered drafting table for Combat Machines, Barricades, and Transport Rigs with live validation, Salvage Tray, and Factory BOM/station readout.
#### [NEW] [LogisticsCalendarPanel.tsx](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/LogisticsCalendarPanel.tsx)
Monthly Gantt schedule displaying Days `1–31`, Day 15 seal, **Latest Dispatch Day warnings** (e.g., Day 11), assembly days (`12–14`), servicing tasks, scout ETAs, and School graduation dates.
#### [NEW] [PopulationAndScoutPanel.tsx](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/PopulationAndScoutPanel.tsx)
Citizen role setup, Fighter job priority sliders (Food / Manual Gathering / Scavenging), School 3-month retraining enrollment, and Scout Expedition planner + revealed Feb 15 Wave Dossier.
#### [NEW] [SalvageModal.tsx](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/SalvageModal.tsx)
Post-battle roguelike salvage cards (Ready-to-Bolt Component / Research Boost / Reverse-Engineer Artifact).
#### [NEW] [App.tsx](file:///c:/Users/Admin/Projekty/Factory-Defense/src/ui/App.tsx)
Root layout combining the PixiJS world canvas, painterly HUD overlays, and the locked Day 15 Battle Banner.

---

## Verification Plan

### Automated Tests (`Vitest`)
Run after Phase 1 implementation:
```bash
npm run typecheck
npm test
npm run build
```
Test suites under `src/sim/__tests__/` and `src/persistence/__tests__/`:
1. **`calendar.test.ts`:** Verifies Gregorian month lengths, leap-year February (28 vs 29 days), 4-season mapping, exact `+3 calendar month` School graduation dates, and `deadlineDay` cutoff math (including Winter transport penalties).
2. **`blueprintCompiler.test.ts`:** Verifies `(x, y, z)` structural validation (floating blocks rejected, piston height & recoil rules enforced, ammo continuity checked) and BOM/station/combat/barricade stat synthesis.
3. **`month1Loop.test.ts`:** Runs a complete headless simulation from `Jan 1 -> Jan 14 handover -> Jan 15 battle -> Jan 18 recovery`, asserting food economy, production -> transport -> assembly timing, Day 15 combat lock + barricade halt duration + piston LoS/range advantage + ammo dry-fire + Engineer rest, Day 16 wear generation, Scout wave reveal, and all 3 Roguelike Salvage types.
4. **`idbStorage.test.ts`:** Uses `fake-indexeddb` to verify real IndexedDB transactions for `active_run`, `backup_prev_day`, `backup_pre_battle`, and `blueprint_library`, validating full round-trip state equivalence, checksum verification, and automatic fallback to backup slot if `active_run` is corrupted.

### Manual Verification (Browser via `npm run dev`)
1. **Painterly Slightly Isometric Visual Check:** Open `http://localhost:5173`, confirm smooth 60 FPS slightly isometric rendering with impasto/charcoal textures, snow particles, diurnal lighting transitions, multi-tile placement previews, and zero pixel art or flat minimalism.
2. **End-to-End Month 1 Survival Loop:**
   - Allocate starting citizens (Fighters/Engineers/Scouts), balance food vs manual gathering, and dispatch a Scout expedition with rations.
   - Design a custom **Piston-Elevated Combat Machine** and a **Path Barricade** in the Machine Designer.
   - Build the required factory line, produce the blueprint, dispatch transport before the highlighted deadline (e.g., Day 11), and verify on-site assembly finishes by Day 14.
   - Watch **Day 14 Evening Handover** (Engineers return; Fighters pitch tents & man machines under glowing lanterns).
   - Watch **Day 15 Automated Battle** — verify all gameplay and camera controls are locked, the **Purely Automatic Director Camera** smoothly frames barricade clashes, piston volleys, and *Glacier Brute* encounters, and barricades physically halt incoming monsters.
   - On **Days 16–18**, verify machine wear & Engineer servicing, Fighter battlefield scavenging with Roguelike Salvage rewards, and Scout return revealing the Feb 15 wave.
3. **IndexedDB Persistence Check:** Inspect `Application -> IndexedDB -> iron_almanac_db` in DevTools to verify `active_run` and rolling backups exist, close the browser tab completely, reopen `http://localhost:5173`, and verify the exact game date, custom blueprints, factory grid, population, and resources restore cleanly.
