"""The sixty-eight machines by id, each with the function that builds it."""
import guns
import road
import strange
import strange2

_FAMILIES = {
    guns.cannon: ('cannon', 'long_cannon', 'twin_cannon', 'siege_bombard'),
    guns.gatling: ('gatling', 'rotary_gun', 'heavy_gatling', 'flak_gatling'),
    guns.mortar: ('mortar', 'heavy_mortar', 'scatter_mortar', 'incendiary_mortar'),
    guns.sniper: ('sniper', 'marksman_nest', 'railgun', 'spotter_tower'),
    guns.antiair: ('antiair', 'skyhook', 'flak_battery', 'dual_purpose'),
    strange.arc: ('arc', 'storm_coil', 'lance_coil', 'static_net'),
    strange.frost: ('frost', 'cold_snap', 'glacier_engine', 'shatter_emitter'),
    strange.tar: ('tar', 'pitch_cannon', 'oil_sprayer', 'glue_mortar'),
    strange.mirror: ('mirror', 'prism_array', 'twin_mirror', 'cracked_mirror'),
    strange2.magnet: ('magnet', 'grapple_crane', 'lodestone_engine', 'crusher_crane'),
    strange2.bell: ('bell', 'carillon', 'war_drum', 'chime_of_haste'),
    strange2.catapult: ('catapult', 'carrion_sling', 'plague_trebuchet', 'gilded_rot'),
    road.wall: ('wall', 'stone_wall', 'palisade', 'iron_bulwark'),
    road.spiked: ('spiked', 'thornrow', 'blade_wheel', 'caltrop_fence'),
    road.gate: ('gate', 'portcullis', 'sluice_gate', 'bell_gate'),
    road.scarecrow: ('scarecrow', 'straw_knight', 'powder_dummy', 'hanged_jester'),
    road.mines: ('mines', 'claymore_layer', 'frost_mine_layer', 'tremor_layer'),
}
MACHINES = {i: f for f, ids in _FAMILIES.items() for i in ids}


def build(mid):
    return MACHINES[mid](mid)
