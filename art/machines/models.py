"""The machines by id, each with the function that builds it."""
import engines
import guns
import hearth
import road
import strange
import turrets
import wonders
import works

_FAMILIES = {
    guns.cannon: ('cannon', 'long_cannon', 'twin_cannon', 'siege_bombard'),
    guns.gatling: ('gatling', 'rotary_gun', 'heavy_gatling', 'flak_gatling'),
    guns.tally: ('tally',),
    guns.mortar: ('mortar', 'heavy_mortar', 'scatter_mortar', 'incendiary_mortar'),
    turrets.sniper: ('sniper', 'marksman_nest', 'railgun', 'spotter_tower'),
    turrets.antiair: ('antiair', 'skyhook', 'flak_battery', 'dual_purpose'),
    strange.arc: ('arc', 'storm_coil', 'lance_coil', 'static_net'),
    strange.frost: ('frost', 'cold_snap', 'glacier_engine', 'shatter_emitter'),
    strange.tar: ('tar', 'pitch_cannon', 'oil_sprayer', 'glue_mortar'),
    strange.mirror: ('mirror', 'prism_array', 'twin_mirror', 'cracked_mirror'),
    engines.magnet: ('magnet', 'grapple_crane', 'lodestone_engine', 'crusher_crane'),
    engines.bell: ('bell', 'carillon', 'war_drum', 'chime_of_haste'),
    engines.catapult: ('catapult', 'carrion_sling', 'plague_trebuchet', 'gilded_rot'),
    road.wall: ('wall', 'stone_wall', 'palisade', 'iron_bulwark'),
    road.spiked: ('spiked', 'thornrow', 'blade_wheel', 'caltrop_fence'),
    road.gate: ('gate', 'portcullis', 'sluice_gate', 'bell_gate'),
    road.scarecrow: ('scarecrow', 'straw_knight', 'powder_dummy', 'hanged_jester'),
    road.mines: ('mines', 'claymore_layer', 'frost_mine_layer', 'tremor_layer'),
    # Built from plans
    hearth.flame: ('dragon_furnace', 'naphtha_hose', 'phoenix_brazier'),
    hearth.beam: ('sun_lens', 'rime_lance', 'ghost_lantern'),
    hearth.gust: ('great_bellows', 'storm_fan', 'whirlwind_jar'),
    works.roller: ('boulder_chute', 'barrel_rack', 'clockwork_ram'),
    works.saw: ('road_saw', 'trip_hammer', 'thresher'),
    works.execute: ('road_guillotine', 'headsman', 'reaper_clock'),
    works.toll: ('toll_house', 'salvage_yard', 'field_mint'),
    works.mender: ('repair_crane', 'field_forge', 'mender_shrine'),
    wonders.fear: ('fog_horn', 'wailing_siren', 'pipe_organ'),
    wonders.cloud: ('spore_house', 'choking_stack', 'miasma_still'),
    wonders.salvo: ('firework_cart', 'rocket_rack', 'star_battery'),
    wonders.swarm: ('wasp_hive', 'bomb_dovecote', 'clockwork_kennel'),
}
MACHINES = {i: f for f, ids in _FAMILIES.items() for i in ids}


def build(mid):
    return MACHINES[mid](mid)
