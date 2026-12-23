# Fifteenth: game design plan

Dec 15, 2026 · @Szymon

## Concept and core loop

Fifteenth is a browser tower defense game. The player is a contractor who defends facilities against enemy waves. Waves arrive on the 15th of every month, and the player builds and manages defenses between them.

1. A wave arrives on the 15th at each facility the player defends.
2. The player watches the wave and reacts.
3. The player spends the roughly 30 days until the next wave deciding what to buy, place, equip and sell.
4. The cycle repeats through the seasons and the years, until the last facility falls.

The goal is to survive as long as possible and beat the high score.

## Calendar and seasons

- The game starts on January 1st of year one. The first wave comes on January 15th.
- Each facility's wave falls on the 15th of each month, so the gap between waves is about 30 days.
- The seasons follow the months, starting in winter: winter (December to February), spring (March to May), summer (June to August), autumn (September to November).
- The game runs over several in-game years and ends when the last facility falls.
- Each season has its own boss (see Enemies).

## Economy

The game has no direct income. All gold comes from items that enemies drop.

- Each enemy has a chance to drop an item. Stronger enemies drop more often, and bosses always drop.
- Each item carries a bonus. Bonuses are either a base stat bonus or a special ability for certain machines.
- For each item, the player chooses one of two paths: equip it on a machine for its bonus, or sell it for gold.
- Gold pays for new machines at the shops and for new shops.
- Keeping items builds long-term power. Selling them funds expansion now. Too much of either is a loss.

### Item market

- The item market sells items for gold when the player has spare money. Buying costs more than the item's value, and selling pays less.
- Switching strategy by buying and selling items therefore costs gold, so the player can't freely swap bonuses each season.
- Draft prices: buy at 1.5 times base value, sell at 0.6 times base value. These numbers are placeholders to tune.

## Item shop

- There is one item shop for the whole game. It is separate from the machine shops.
- The item shop offers 15 items at a time. The offer rotates every month, so a good item is available only during the month it appears.
- Players sell dropped items for gold, then buy items here.
- Prices are fixed and do not change with the seasons. Buying costs more than the item's value, and selling pays less (draft values in the Economy section).

## Shops and production

Machines are bought from shops. The player starts with access to one shop.

- A shop builds its queue one machine at a time, in order. Each machine type has its own build time.
- Example: five machines that take three days each all arrive before the 15th. A sixth would arrive on the 18th, after the wave, so it can't be used for that wave.
- Ordering is therefore a timing decision: every order must arrive before the next wave to be useful.
- Money unlocks more shops in later months and seasons. Each extra shop works in parallel, so more machines arrive before each wave.
- A shop is a production service. The player orders the machines and money pays for them. The shop does not need the player's attention during production.

## Machines

### Placement

- Placement is free, not on a grid.
- Each machine has a footprint: a width and height on the x and y axes of the isometric view. Footprints differ by machine.
- Two footprints can't overlap. Edges may touch.
- A machine can only be placed if its range reaches the path. Otherwise placement is refused.
- There is no hard cap on machines. The range rule and the free space near the track limit them.
- Attack machines sit off the path. Barricades and path machines sit on it.

### Barricades

- A barricade spans the full width of the track. Enemies can't go around it and must destroy it to pass.
- A barricade starts at 100% health when built.
- Damage is permanent. Health carries over between days and waves, and there is no repair.

### Upgrades

- Machines never level up.
- A machine improves only when the player equips an item on it, or sells it and buys a better machine.

### Core machine types

| Machine | Placement | Role | Behavior | Build time |
| --- | --- | --- | --- | --- |
| Cannon | Off path | Single target | High damage per shot, slow fire | 3 days |
| Gatling | Off path | Swarm killer | Fast fire, low damage per shot | 2 days |
| Mortar | Off path | Area damage | Lobs a projectile that splashes several enemies; cannot hit flying enemies | 4 days |
| Arc tower | Off path | Chain damage | Lightning jumps between nearby enemies | 3 days |
| Frost emitter | Off path | Control | Slows every enemy in range | 3 days |
| Sniper | Off path | Long range | Very long range, high crit chance | 5 days |
| Anti-air | Off path | Flying enemies | Hits flying units such as the Ticking Gull and Gasmoth Shepherd | 3 days |
| Wall | On path | Tank | Full-width barricade | 1 day |
| Spiked barrier | On path | Tank with damage | Full-width barricade that hurts enemies pushing against it | 2 days |
| Gate | On path | Tank with control | Full-width barricade that slows enemies while they break through | 2 days |

### Strange machines

- **Scarecrow decoy** (on path): enemies must stop and smash it before moving on. It shoots a little while they do.
- **Tar launcher** (off path): deals no damage. It makes the path sticky, slowing enemies.
- **Magnet crane** (off path): grabs the biggest enemy in range and drags it back along the path.
- **Bell tower** (off path): deals no damage. Each shot speeds up nearby machines for a few seconds.
- **Trapdoor mine layer** (on path): buries hidden mines in the path. Enemies can't see them until they pop.
- **Mirror machine** (off path): copies the damage type of the machine next to it.
- **Rotting-fruit catapult** (off path): kills nothing. Enemies that die while rotten drop better loot.

## Enemies

Enemies walk a path toward a facility's base. If any enemy reaches the base, that facility falls (see Facilities). Each enemy has a distinct silhouette, so players can read a wave at a glance.

### Generic factions

| Enemy | HP | Speed (tiles/s) | Armor | Special | Drop chance | Drop tier |
| --- | --- | --- | --- | --- | --- | --- |
| Orc Raider | 120 | 2.0 | 10% | None | 40% | 1 |
| Orc Shield-bearer | 200 | 1.2 | 25% | Blocks the first hit from each machine | 50% | 1 |
| Elf Skirmisher | 60 | 3.5 | 0% | 20% dodge chance | 35% | 1 |
| Iron Sentinel | 450 | 0.9 | 50% | Immune to poison and bleed | 60% | 2 |
| Cinder Wisp | 40 | 3.0 | 0% | Burns towers within 1 tile for 2 s; explodes for 15 damage on death; spawns in groups of 8 | 25% | 1 |

### Hybrid creatures

| Enemy | HP | Speed | Armor | Special | Drop chance | Drop tier |
| --- | --- | --- | --- | --- | --- | --- |
| Mossback Stagbeast | 900 | 0.8 | 35% | Moss trail slows machines in range by 20% for 3 s | 70% | 2 |
| Sporecap Mite | 25 | 2.2 | 0% | Burrows for 3 s; blinds nearby towers for 2 s on death; spawns in swarms of 12 | 10% | 0 (scrap) |
| Tidewright Crab-Hermit | 300 | 1.4 | 20% | Reflects 30% of the first damage type it takes, cycling every 2 s | 55% | 2 |
| Ticking Gull | 150 | 2.6 | 5% | Flying; resets nearby machine timers by 2 s on death | 45% | 2 |
| Hollow Choir member | 80 | 1.6 | 0% | Heals each other member for 10 HP every 3 s within 3 tiles; groups of 5 to 7 | 30% | 1 |
| Gasmoth Shepherd | 260 | 1.8 | 10% | Flying; lantern gives +25% speed to enemies within 3 tiles | 60% | 2 |
| Rust-Tongue Leech | 200 | 1.5 | 15% | Each hit on a machine removes 5% of its armor-piercing, up to 3 stacks for 10 s | 50% | 2 |
| Pale Ferryman | 700 | 0.7 | 30% | Carries 4 Corpse units (60 HP each) that spill out on death | 80% | 3 |

### Seasonal bosses

Each season has one boss. Bosses always arrive with an escort and always drop 100% of the time. Each boss has three phases, changing at 66% and 33% of its health.

| Boss | Season | HP | Speed | Armor | Key phase behavior |
| --- | --- | --- | --- | --- | --- |
| Thornmantle Oktal | Spring | 6000 | 0.6 | 40% | Tentacles pull one machine toward it every 8 s; cannon fires exploding spores; +50% speed below 33% |
| Glasshorn Serpent | Summer | 7500 | 1.1 | 30% | Reflects one damage type per phase; sheds glass shards that damage nearby towers |
| Hollow Bellwether | Autumn | 5000 | 0.5 | 25% | Summons 2 Choir members every 10 s; destroying its bell stops summons |
| Frostbound Stag-King | Winter | 8000 | 0.7 | 35% | Freezing aura slows machines in 3 tiles by 15%; summons mites below 50% |

### Scaling

- Year 2 HP is 1.5 times year 1. Year 3 HP is 2.5 times year 1.
- Speed rises 5% per year. Armor is capped at 60%.
- Within a year, HP rises 3% per wave.

All numbers are starting values for playtesting.

## Facilities and contracts

The player is a contractor. At the start of the run, the player defends one facility. Money buys contracts for more facilities.

- Each defended facility gets its own wave on the 15th of every month. With five facilities, that is five waves per 15th.
- Each wave pays out its own drops, so more facilities means more items, gold and bonuses.
- Machines and their placement are per facility. Moving a machine between facilities costs days and gold.
- Global inventory is shared across all facilities.

### Losing a facility

- If a facility falls, the run continues, unless it was the last facility.
- Lost with the facility: the income from the wave that destroyed it, the machines stationed there, and the items equipped on them.
- Kept: the global inventory, and income already banked or spent on other facilities.
- A lost facility's contract is gone for the rest of the run.
- The run ends when the last facility falls.

### Decisions this creates

- Which facility to start with.
- What to buy next.
- When to take on another contract.
- Which machines go to which facility.
- Which facility the player can afford to lose.

## Facility roster and map

The Greywater Reach is the region where the contractor works. It has six biomes and ten facilities. Three facilities are available at the start. The other seven are advanced and must be won by contract.

### Facilities

| # | Facility | Tier | Biome | Enemy mix | Seasonal boss |
| --- | --- | --- | --- | --- | --- |
| 1 | Drowned Harbor | Starting | Drowned Coast | Tidewright Crab-Hermits, Ticking Gulls, Pale Ferryman | None |
| 2 | Frostbound Mine | Starting | Frostmarch | Sporecap Mites, Iron Sentinels | Frostbound Stag-King (winter) |
| 3 | Clockwork Foundry | Starting | Clockwork Vale | Iron Sentinels, Cinder Wisps, Rust-Tongue Leeches | None |
| 4 | Ashfall Forge | Advanced | Ashlands | Cinder Wisp swarms, Orc Shield-bearers | Glasshorn Serpent (summer) |
| 5 | Sporehollow Depot | Advanced | Deepwood | Mossback Stagbeasts, Sporecap Mites, Gasmoth Shepherds | None |
| 6 | Bellhollow Chapel | Advanced | Gloam Hollows | Hollow Choir, Orc Raiders | Hollow Bellwether (autumn) |
| 7 | Glacier Citadel | Advanced | Frostmarch | Orc Shield-bearers, Iron Sentinels, Ticking Gulls | None |
| 8 | Thornmantle Warren | Advanced | Deepwood | Elf Skirmishers, Mossback Stagbeasts | Thornmantle Oktal (spring) |
| 9 | Sunken Reliquary | Advanced | Drowned Coast | Pale Ferryman, Ticking Gulls, Tidewright Crab-Hermits | None |
| 10 | Obsidian Spire | Advanced | Ashlands | Every enemy type | All four seasonal bosses in their seasons |

### Biomes

| Biome | Position on map | Character | Facilities |
| --- | --- | --- | --- |
| Frostmarch | North | Ice is always present on every tile. January is the harshest month. Summer is milder, but still cold. | 2, 7 |
| Ashlands | East | Volcanic heat, smoke and ash. | 4, 10 |
| Drowned Coast | West | Tides and salt water. | 1, 9 |
| Deepwood | South | Forest and spores, with roots and moss on the path. | 5, 8 |
| Clockwork Vale | Center | Industry, gears and steam. | 3 |
| Gloam Hollows | Northeast | Caves and low light. | 6 |

### Biome item affinity

Each item has one affinity biome, or none.

- In its affinity biome, an item's stats are raised by 25%.
- In its opposite biome, an item's stats are lowered by 20%. Heat items are weakened in Frostmarch, and cold items are weakened in Ashlands.
- Items with no affinity have no biome effect.
- Affinities: frost, slow and armor items favor Frostmarch. Burn, splash and fire rate items favor Ashlands. Chain, machine HP and drop items favor Deepwood. Armor-piercing, damage and production items favor Clockwork Vale. Critical, range and drop items favor Gloam Hollows.
- Holding a strong item for one biome makes the player want to take a contract in that biome next. The percentages are draft values for playtesting.

## Opening

1. The player picks one of the three starting facilities.
2. The run starts on January 1st at the chosen facility.
3. The player goes to the shops and buys machines.
4. Starting money is tuned to nearly run out by the January 15th wave. The player can buy many cheap machines, or a few expensive ones that take longer to build.
5. The first wave's drops provide the stable income from then on.

The opening is a strategy choice: the player decides how to spend the starting money before the first wave.

## Scoring

- The high score is whole months survived, counted from January 1st. The month in which the run ends counts in full.
- Waves survived is shown alongside the score.
- Damage dealt and time spent per facility are not tracked, so runs that deal less damage but survive longer can score well.
- Each month counts once, however many facilities the player runs, so expanding does not add to the score.

## Facility maps and paths

Each facility has its own map with a unique path shape and terrain style.

- **Path shape:** the path is never straight or gently curved. It winds through the map, moving left to right, up, and sometimes back, so enemies cover ground that the player can shape with machines.
- **Why the path bends:** the terrain forces the route. Enemies follow the path because it is the only way through, so the convolutions come from the landscape, not from a path drawn on top of it.
- **Uniqueness:** a cold map and a hot map have different route shapes and different terrain features.
- **Terrain features:** each map has features that shape both the route and the machine spots. Examples:
  - **Canyon:** enemies pass through a canyon. Machines sit on top of the canyon walls and shoot down at them.
  - **Dunes:** enemies move between high dunes. Machines are placed on the dune crests and along the route.
  - **Ice ridges:** in Frostmarch, frozen ridges bend the route and offer high ground for machines.
- **Building spots:** machines are placed freely (see Machines), but high ground and terrain edges are the strongest spots.

Open question: the desert example is not one of the six biomes in the Greywater Reach. Add a desert biome, or use dunes only in a future region?

## Seasonal effects

Each season changes the rules of play, so the calendar matters at every facility. Each season hits facilities according to their biome: a frost mine feels winter much harder than a coastal harbor does. The table shows the base effect; the biome sets how strongly it applies. Values are drafts for playtesting.

| Season | Effect on machines | Effect on enemies | Effect on economy |
| --- | --- | --- | --- |
| Winter | Machines fire more slowly in the cold | Frost-biome enemies are tougher. January is the harshest month | None |
| Spring | Build times stretch in the mud | Enemies move more slowly on wet ground | None |
| Summer | Production runs faster | Fire enemies are stronger in the heat | None |
| Autumn | None | None | Drop chances rise slightly, rewarding a hard winter |

### Interaction with items

- Heat items are strongest in summer. Cold items are strongest in winter.
- Biome affinity (see Facility roster and map) still applies, so a season can make an item's biome matter more or less.
- Seasons do not change the item shop prices (see Item shop).

## Random events

Random events add variety to each run. A run can go differently each time it starts.

### Triggers

- **Periodic:** an event can occur about every couple of game days.
- **On expansion:** an event can occur when the player moves into a new facility or takes a new contract.
- **Player action:** some events follow from an earlier choice.

### Kinds of event

- **Positive:** an extra item, a bonus gold payout, or a favorable shop offer.
- **Negative:** a bottleneck, such as a shop shutdown for two days that delays every order at that shop by two days.
- **Choice events:** the event presents options, and the chosen option affects what happens later.

### Underlying campaign

- Choices in events can link together into a chain. Early choices unlock or close later events, so a run forms its own story.
- The chain gives each run a different shape. Two runs with the same facilities can play out differently.

### Decisions and open questions

- Choice events offer two or three options each, sometimes more when earlier choices have earned them, so play stays quick on a phone.
- Decided in December 2026: most events are stories told once per run, with longer texts and choices that come back later. Everyday events (a storm, a sale) stay, but are about one in five.
- Events are drawn from a pool and rolled fresh each run. Chains can link an early choice to a later event, but each chain is rolled again in every run.

## Wave schedule (single-facility draft, to rework)

This schedule was built for one facility with one wave per month. Each facility now needs its own schedule, with its own enemy mix, on the 15th of each month. Use this table as the starting pattern for the first facility.

- Year 1 introduces at most one new enemy type per wave.
- Bosses arrive every season from April of year one, always with an escort.
- Year 3 combines enemies, and wave 36 (December, year 3) is a full mix with no boss.

| Wave | Date | Season | Enemies | Threat |
| --- | --- | --- | --- | --- |
| 1 | Jan 15, Y1 | Winter | Orc Raiders | Low |
| 2 | Feb 15, Y1 | Winter | Orc Raiders, Elf Skirmishers | Low |
| 3 | Mar 15, Y1 | Spring | Elf Skirmishers, Iron Sentinels | Low to medium |
| 4 | Apr 15, Y1 | Spring | BOSS Thornmantle Oktal, Orc escort | High |
| 5 | May 15, Y1 | Spring | Cinder Wisps swarm, Orc Raiders | Medium |
| 6 | Jun 15, Y1 | Summer | Elf Skirmishers, Cinder Wisps | Medium |
| 7 | Jul 15, Y1 | Summer | BOSS Glasshorn Serpent, Elf escort | High |
| 8 | Aug 15, Y1 | Summer | Iron Sentinels, Orc Raiders | Medium |
| 9 | Sep 15, Y1 | Autumn | Mossback Stagbeast, Orc Raiders | Medium |
| 10 | Oct 15, Y1 | Autumn | BOSS Hollow Bellwether, Sentinel escort | High |
| 11 | Nov 15, Y1 | Autumn | Sporecap Mites swarm, Elf Skirmishers | Medium |
| 12 | Dec 15, Y1 | Winter | Iron Sentinels, Cinder Wisps | Medium |
| 13 | Jan 15, Y2 | Winter | BOSS Frostbound Stag-King, Mites | High |
| 14 | Feb 15, Y2 | Winter | Ticking Gull, Orc Raiders | Medium |
| 15 | Mar 15, Y2 | Spring | Tidewright Crab-Hermit, Elf Skirmishers | Medium |
| 16 | Apr 15, Y2 | Spring | BOSS Thornmantle Oktal, Elf escort | High |
| 17 | May 15, Y2 | Spring | Hollow Choir, Cinder Wisps | Medium to high |
| 18 | Jun 15, Y2 | Summer | Iron Sentinels, Mossback Stagbeast | Medium to high |
| 19 | Jul 15, Y2 | Summer | BOSS Glasshorn Serpent, Crab-Hermit escort | High |
| 20 | Aug 15, Y2 | Summer | Gasmoth Shepherd, Elf Skirmishers | Medium |
| 21 | Sep 15, Y2 | Autumn | Rust-Tongue Leech, Iron Sentinels | Medium to high |
| 22 | Oct 15, Y2 | Autumn | BOSS Hollow Bellwether, Choir | High |
| 23 | Nov 15, Y2 | Autumn | Sporecap Mites, Ticking Gull, Orc Raiders | High |
| 24 | Dec 15, Y2 | Winter | Pale Ferryman, Orc Raiders | High |
| 25 | Jan 15, Y3 | Winter | BOSS Frostbound Stag-King, Ferryman corpses, Mites | Very high |
| 26 | Feb 15, Y3 | Winter | Ticking Gull, Rust-Tongue Leech, Orc shields | High |
| 27 | Mar 15, Y3 | Spring | Crab-Hermit, Iron Sentinels, Cinder Wisps | High |
| 28 | Apr 15, Y3 | Spring | BOSS Thornmantle Oktal, Gasmoth charms, Elves | Very high |
| 29 | May 15, Y3 | Spring | Hollow Choir, Mites swarm, Stagbeast | High |
| 30 | Jun 15, Y3 | Summer | Elf Skirmishers, Cinder Wisps, Leech | High |
| 31 | Jul 15, Y3 | Summer | BOSS Glasshorn Serpent, Sentinels, Gull | Very high |
| 32 | Aug 15, Y3 | Summer | Orcs, Elves, Sentinels, Wisps, Stagbeast | Very high |
| 33 | Sep 15, Y3 | Autumn | Pale Ferryman, Hollow Choir, Leech | Very high |
| 34 | Oct 15, Y3 | Autumn | BOSS Hollow Bellwether, full swarm | Very high |
| 35 | Nov 15, Y3 | Autumn | Ticking Gull, Crab-Hermit, Mites, Gasmoth | Very high |
| 36 | Dec 15, Y3 | Winter | Every type at once, no boss | Extreme |

## Item list

The draft item list has 500 items. Rarity sets how strong an item is and how often it drops. The full list is in the attached file fifteenth\_items\_v3.csv.

| Rarity | Count | Stats per item | Base value (gold) | Drop weight | Source |
| --- | --- | --- | --- | --- | --- |
| Common | 240 | 1 stat, +2% to +5% | 5 to 15 | 50 | Generated |
| Uncommon | 150 | 1 or 2 stats, +5% to +10% | 30 to 60 | 28 | Generated |
| Rare | 70 | 2 stats, +5% to +16% | 120 to 190 | 14 | Hand-written, one effect each |
| Epic | 30 | 2 or 3 stats, +15% to +35% | 300 to 507 | 6 | Hand-written, one effect each |
| Legendary | 10 | 2 or 3 stats, +15% to +60% | 800 to 1430 | 2 | Hand-written, unique effect |

### Slots

Each item belongs to one slot. Each slot draws its stats from its own pool.

| Slot | Items | Stat pool |
| --- | --- | --- |
| Weapon | 100 | Damage, fire rate, range, armor-piercing, critical chance, splash radius, burn damage, chain targets |
| Core | 100 | Fire rate, production speed, machine HP, range, critical chance, damage |
| Plating | 100 | Machine HP, armor, slow, range, gold per kill |
| Sensor | 100 | Range, critical chance, drop chance, gold per kill, slow, production speed |
| Power | 100 | Damage, burn damage, fire rate, chain targets, splash radius, machine HP |

### Notes

- Three hand-written items use a stat outside their slot pool on purpose: Stagbeast Antler Coil, Coil of the Octopus-Bear and Tracker of the Rust-Tongue.
- Commons and uncommons are generated and have no special effects.
- Shop prices are a draft: buy at 1.5 times base value, sell at 0.6 times base value.

## Numbers to tune and next steps

The structure of the game is settled. The numbers below are open and are set during playtesting with automated sweeps.

| Item | Status |
| --- | --- |
| Enemy HP, speed, armor and drop rates | Starting values in the Enemies section |
| Item stat values, base values and drop weights | Draft values in the Item list section |
| Buy and sell multipliers in the item market | Draft: 1.5 and 0.6 |
| Machine build times and costs | Starting values in the Machines section |
| Machine transfer cost between facilities (days and gold) | Open: amounts not set |
| Contract price for each new facility | Open: not set |
| Starting money and starting machines | Open: not set |
| Wave schedule for each facility | Open: needs a separate schedule per facility |
| Enemy mix for each facility | Open: not assigned |

### Next steps

1. Rework the wave schedule so each facility has its own enemy mix and its own wave on the 15th.
2. Set transfer costs, contract prices and starting values.
3. Build a prototype with the data model in the Machines section.
4. Run automated sweeps to tune the numbers for fun.

## Platform and controls

Fifteenth runs in a web browser and must play on three kinds of device.

- **Phone, landscape:** the map fills the screen width, with machine and item controls at the edges.
- **Phone, portrait:** the map scales to the screen width, with controls placed in a panel below or above it.
- **Computer, mouse and keyboard:** the full map is visible, with hover information and keyboard shortcuts.

### Implications

- The layout adapts to the screen size and orientation, and the game can switch between landscape and portrait without a restart.
- Touch targets are large enough for fingers, and placement works by touch-drag.
- On a computer, hovering a machine or enemy shows its stats. On a phone, tapping does the same.
- Mouse and keyboard controls are supported, with keyboard shortcuts for placing machines and switching facilities.

## Art direction

The game has a dark fantasy look with a painterly, watercolor (aquarelle) finish, with a mood similar to Disco Elysium. All art assets are generated with AI.

- **Look:** dark fantasy subjects painted in watercolor, with visible brush texture and soft edges.
- **Consistency:** every asset follows one style guide, with a shared palette and lighting direction, so machines, enemies and facilities look like one world.
- **Readability:** each enemy keeps a distinct silhouette, and machines remain identifiable at phone size.
- **Production:** AI-generated assets are reviewed for style and readability before they enter the game.

Open question: which palette and lighting direction to fix in the style guide.

## Build brief

This section is written for the coding agent that builds the game. The first build is feature-rich and modular, so later changes are easy. It is designed to run for hours without the player present.

### Tech stack

- **Language:** TypeScript, strict mode.
- **Build tool:** Vite.
- **Rendering and input:** Phaser 3. It handles mouse, touch and keyboard, and supports scene switching and responsive scaling for phone and desktop.
- **Tests:** Vitest for the simulation, plus Playwright for browser smoke tests.
- **Data:** JSON files for machines, items, enemies, facilities, biomes, events and balance settings.
- **Persistence:** the high score is stored in localStorage. Nothing else needs saving in v1.
- **Assets:** AI-generated watercolor art, stored under assets/. Every asset has a placeholder, so the game runs before art is final.

### Architecture

The game is split into layers. Only the first layer knows about Phaser.

1. **core/ (pure logic, no rendering):** calendar, economy, shops, machines, enemies, pathing, barricades, facilities, events, scoring. It takes a seed and a sequence of player actions, and returns the state. Being pure is what makes automated playtests possible.
2. **data/:** all content as JSON. Adding a machine, item, enemy or event means adding a file entry, not changing code.
3. **render/:** Phaser scenes that draw the core state. It reads state and sends player actions, and never changes the state directly.
4. **input/:** maps mouse, touch and keyboard to the same player actions.
5. **ui/:** panels for shops, items, facility selection, and the event dialog.
6. **sim/:** headless runner that plays full runs from the command line.
7. **playtest/:** bots, sweeps, metrics and reports (see Playtesting).

### Modularity rules

- Each machine, enemy, item, event and facility is a data entry with a behavior module chosen by its `behavior` field. Special machines such as the mirror machine each get their own module.
- Random numbers come only from a seeded generator, so any run can be replayed exactly.
- Balance numbers live in one balance file, so tuning never touches code.
- No module imports the rendering layer. The UI and renderer depend on core, never the reverse.
- Every player action is a plain object, so the same log of actions can replay a run or drive a bot.

### Content generation

The build agent designs content in bulk, then checks it automatically.

- **Scope:** hundreds of machines (base types and variants), the 500-item list in the Item list section, enemy variants, and event pools.
- **Pipeline:** propose entries, validate against the JSON schema, check the balance budget for the entry's rarity or tier, reject duplicate names, then add the entries to data/.
- **Balance budget:** each rarity or tier has a stat budget. An entry that exceeds its budget is rejected or sent back for rewriting.
- **Naming:** names must be unique across the data set. Flavor text stays short, one line per entry.
- **Review:** the build agent logs every batch it adds, so the player can review the batch later.

### Playtesting loop

The build agent improves the game by playing it.

1. **Bots:** several bot strategies play full runs in the headless runner. Examples are expansion-first, turtle (few facilities, many machines), item-hoarder, and random.
2. **Sweeps:** each configuration runs many seeded games, so results are statistically meaningful.
3. **Metrics:** median and spread of days survived (score), share of runs won by each strategy, machines placed and used per run, gold over time, event frequency, and how often each enemy type leaks or is never useful.
4. **Flags:** a strategy that wins most runs, a machine that is never picked, an enemy that never threatens, or a score curve that flattens too early.
5. **Tuning:** the agent proposes changes to the balance file or the data entries, applies them, and reruns the sweeps. A change is kept only if the flags improve and no new flags appear.
6. **Report:** each cycle writes a short report: what was flagged, what changed, and the metrics before and after.

### Milestones

- **M0 Skeleton:** project setup, seeded RNG, calendar, and a headless run that advances dates.
- **M1 Core loop:** one facility, one shop, machine placement with footprints and the range rule, enemies, and waves.
- **M2 Economy:** drops, gold, item shop with monthly rotation, equip and sell.
- **M3 Facilities:** all ten facilities, contracts, loss rules, machine transfer costs, and per-biome seasons.
- **M4 Systems:** barricades, special machines, random events and event chains, and scoring.
- **M5 Content:** the generated machine and item sets, passing their validation.
- **M6 Playtesting:** bots, sweeps and the tuning loop, run until the flags clear.
- **M7 Presentation:** the phone and desktop layouts, the watercolor art pass, and the map view.

### Acceptance criteria for v1

- A full run plays from January 1st to a game over with no errors, in the headless runner and in the browser.
- Every machine, enemy, item, event and facility is reachable through normal play.
- The same seed produces the same run.
- The game plays on a phone in portrait and landscape, and on desktop with mouse and keyboard.
- The playtest report shows no unresolved flags.

### Running unattended

The build agent should commit after each milestone, write its progress to a log file, and leave the repository in a runnable state at every commit. If a step fails, it records the failure and moves to the next step that does not depend on it.

## Art pipeline

All art is generated with Gemini, then reviewed and placed in the game. The look is dark fantasy in a watercolor finish, with a Disco Elysium mood (see Art direction).

### Style guide first

1. Generate a set of 5 to 10 reference images in the target look: a machine, an enemy, a facility, a biome, and a barricade.
2. Pick the best references and save them in assets/style/.
3. Write one fixed prompt prefix that describes the look: medium, palette, lighting, edge quality and mood. Every asset prompt starts with this exact prefix.
4. Keep the seed or reference-image settings the same for each category, where Gemini allows it. Check Gemini's current options for this, since they change.

### Asset list

- Machines: one sprite per machine type, plus variants.
- Enemies: one sprite per enemy type and boss, designed for a distinct silhouette.
- Facilities: one image per facility, plus a biome tile set for each of the six biomes.
- Terrain: path tiles, canyon walls, dunes, ice ridges, and other map features.
- UI: icons for items, gold, days and seasons.

### Files and naming

- Sprites are PNG with transparent backgrounds. Backgrounds and facility art are PNG or WebP.
- Names follow the data id, for example enemy\_orc\_raider.png and machine\_cannon.png. Data files refer to assets by these names.
- Each category has a placeholder shape in code, so the game runs before any art is final.

### Review

- Each batch is checked against the style guide before it is placed. A batch that breaks the look is regenerated with the same prefix.
- Enemy silhouettes are checked at phone size, since readability matters more than detail there.

## Asset priority and placeholders

### Generation order

1. **Priority 1, enemies and machines:** all 14 enemy types, the 4 seasonal bosses, the 17 machines (10 core, 7 strange), and the 3 barricade types. These are needed first, because the player must read them at a glance.
2. **Priority 2, world:** the 10 facility images, the 6 biome tile sets, and the terrain pieces (path tiles, canyon walls, dunes, ice ridges).
3. **Priority 3, interface:** 5 item slot icons, 5 rarity frames, the gold, day and season icons, and event art. Items are shown by slot icon and rarity frame, so the 500 items do not each need their own image.

### Placeholder art

Until the Gemini images exist, the build session draws every asset as a placeholder in SVG, which Claude Code can write as plain text files.

- Each asset has an SVG placeholder with the same name as its final image, for example enemy\_orc\_raider.svg.
- The loader uses the PNG or WebP if it exists, and falls back to the SVG if it does not. No code changes are needed when art arrives.
- Placeholders are simple vector silhouettes in the role color: tanks are wide and heavy, fast enemies are thin, bosses are the largest shape on screen. Each enemy must be distinct at phone size, so placeholders double as a silhouette test.
- SVG is the right format here, not HTML, since game sprites are drawn into the canvas, and SVG loads directly into Phaser.

### Placeholder quality bar

Placeholders should be close to finished, so the game is enjoyable to play and test before any AI art exists.

- **Format:** every SVG uses one viewBox per category (for example 256 by 256 for enemies and machines), with the subject centered and a margin of about 8 percent.
- **Palette:** colors come from the same token set as the UI and the style guide, so placeholders and art share one palette.
- **Silhouette first:** each enemy and machine is a single, readable shape with a dark outline. Shading uses gradients or one darker shape, never more than three tones.
- **No text inside SVGs:** labels belong to the UI, so they can be translated and resized.
- **Clean files:** no embedded images, no external references, minimal path data, and optimized output.
- **Check by rendering:** the build agent renders each SVG to PNG at phone size and at desktop size, then checks that it reads at a glance. A placeholder that fails is redrawn before it is used.
- **Test set:** all 14 enemies, 4 bosses and 17 machines are checked as a group. Their silhouettes must be distinct from one another, as the enemy design rules require.

### Sprite sheets

Several assets are generated on one sheet, then cut into single files. This uses fewer generations and keeps a category consistent.

- **Sheet layout:** a fixed grid per category, for example 4 by 4 cells for enemies, 4 by 4 for machines, and 6 by 4 for item icons. The prompt states the grid and asks for each subject to sit centered in its cell, with empty space between subjects.
- **Background:** a flat, plain background color that appears nowhere in the art, so the cut can remove it cleanly. Transparency is added by the cut step.
- **Prompt:** the same locked prefix as the style guide, followed by the grid description and the list of subjects in reading order.
- **Manifest:** a JSON file lists each sheet, its grid, and the asset id of every cell, in reading order. The cut step uses the manifest, never the position of an image.
- **Cut step:** a script splits each sheet by the grid, removes the background, trims each subject, pads it to the category size, and saves it as a PNG named by its asset id.
- **Check:** the cut step flags any cell whose subject touches the cell edge, or that is empty, so those can be regenerated alone.
- **Scope:** machine and enemy sprites use sheets for the first pass. Bosses, which are large, get one image each.
- **Item icons:** the 5 slot icons and 5 rarity frames go on one sheet each.

### Art order of work

1. **Build with placeholders:** the whole game is built and playtested using the SVG placeholders. Gameplay, balance and playtest results do not wait for art.
2. **Generate art last:** only after the game is complete and playtested, the Gemini art is generated, cut and placed, asset by asset, in priority order.
3. **Swap, do not rebuild:** each finished image replaces its placeholder by asset ID, with no code changes. The game is rechecked after each batch.
