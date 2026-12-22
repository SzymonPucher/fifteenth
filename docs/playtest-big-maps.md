# Playtest report: big11
45 runs (3 seeds x 5 bots x 3 starts), cap 48 months, 2375.9s

## Months survived by strategy
| Bot | median | p25 | p75 | min | max | capped | facilities | win share |
|---|---|---|---|---|---|---|---|---|
| balanced | 13 | 12 | 19 | 4 | 49 | 11% | 1.0 | 6% |
| expansion | 43 | 37 | 49 | 25 | 49 | 33% | 1.4 | 94% |
| turtle | 18 | 13 | 18 | 13 | 22 | 0% | 1.0 | 0% |
| hoarder | 9 | 6 | 13 | 5 | 16 | 0% | 1.0 | 0% |
| random | 1 | 1 | 3 | 1 | 10 | 0% | 1.0 | 0% |

## By start
- drowned_harbor: median 18
- frostbound_mine: median 13
- clockwork_foundry: median 16

## Deaths by month
1:5  3:2  4:1  5:1  6:2  8:1  9:3  10:1  12:3  13:6  14:1  16:2  18:3  19:2  22:1  23:1  25:2  37:1  43:2  45:1

## Machine families used (share of runs)
gatling 89%, wall 89%, cannon 84%, frost 80%, scarecrow 76%, bell 64%, tar 62%, arc 60%, catapult 56%, spiked 53%, magnet 53%, antiair 49%, mortar 42%, gate 42%, sniper 36%, mines 20%, mirror 0%

Variants never fielded: mirror, long_cannon, twin_cannon, heavy_gatling, flak_gatling, heavy_mortar, scatter_mortar, storm_coil, static_net, spotter_tower, hanged_jester, claymore_layer, frost_mine_layer, tremor_layer, prism_array, twin_mirror, cracked_mirror

## Enemy leak share (which enemies cause falls)
orc_raider 24%, iron_sentinel 22%, sporecap_mite 15%, crab_hermit 15%, corpse 7%, orc_shield 4%, elf_skirmisher 4%, frostbound_stag_king 4%, rust_leech 2%, pale_ferryman 2%

Median gold at each wave: 5, 8, 6, 5, 5, 5, 8, 7, 6, 7, 8, 8, 4, 9, 9, 4, 14, 7
Items dropped per run: 636

## Events per run
shop_fire 3.62, salvage_cart 3.53, peddler 3.16, gambler 2.82, fair_wind 2.78, bonus_payout 2.64, storm 2.44, fog 2.44, machine_bulk 2.42, masons 2.38, scouts 2.31, merchant_caravan 2.31, guild_sale 1.93, thief 1.60, strike 1.56, inspector 1.47, gearwright 1.44, spore_bloom 1.31, wandering_engineer 0.62, harvest_rot 0.56, mine_plans 0.56, relic_map 0.51, sabotage 0.47, thief_caught 0.42, crown_grant 0.42, bell_tolls 0.40, ferry_omen 0.33, bell_shrine 0.09, new_post_walls 0.04, new_post_welcome 0.04, new_post_cache 0.02, crown_contract 0.02

## Flags
- Strategy "expansion" wins 94% of seeds
- Machine family "mirror" fought in only 0% of runs
- Enemy "ticking_gull" never caused a fall across 3814 spawns
- Enemy "cinder_wisp" never caused a fall across 50542 spawns