export type ResearchCategory = 'military' | 'industry' | 'logistics' | 'town';

export interface ResearchDef {
  id: string;
  name: string;
  work: number; // engineer-days
  requires: string[];
  category: ResearchCategory;
  description: string;
}

export const RESEARCH_CATEGORIES: { id: ResearchCategory; name: string }[] = [
  { id: 'military', name: 'Arms & defences' },
  { id: 'industry', name: 'Industry & automation' },
  { id: 'logistics', name: 'Logistics' },
  { id: 'town', name: 'Town & wilds' },
];

export const RESEARCH: ResearchDef[] = [
  // military
  { id: 'pistons', name: 'Piston Jacks', work: 20, requires: [], category: 'military', description: 'Unlocks the Piston Jack: raise weapons to fire over the line.' },
  { id: 'ballista', name: 'Torsion Ballista', work: 24, requires: [], category: 'military', description: 'Unlocks the Ballista weapon.' },
  { id: 'feeder', name: 'Belt Feeders', work: 16, requires: [], category: 'military', description: 'Unlocks the Belt Feeder ammo component.' },
  { id: 'gearbox', name: 'Flywheel Gearbox', work: 30, requires: ['feeder'], category: 'military', description: 'Unlocks a stronger power source.' },
  { id: 'autogun', name: 'Rattle-gun', work: 54, requires: ['feeder', 'gearbox'], category: 'military', description: 'Unlocks the rapid-fire Rattle-gun.' },
  { id: 'piledriver', name: 'Steam Rams', work: 30, requires: ['pistons'], category: 'military', description: 'Unlocks the Pile Driver: a blunt melee weapon that needs no ammunition.' },
  { id: 'fortify', name: 'Fortified Barricades', work: 20, requires: [], category: 'military', description: 'Blockades are built 30% stronger.' },
  { id: 'icedams', name: 'Ice Dams', work: 12, requires: [], category: 'military', description: 'Unlocks the Ice Dam blockade (winter only).' },
  { id: 'cannon', name: 'Field Artillery', work: 54, requires: ['steel', 'machining'], category: 'military', description: 'Unlocks the Field Cannon, the Shell Hoist and the Shell Foundry.' },
  { id: 'optics', name: 'Brass Optics', work: 30, requires: ['machining'], category: 'military', description: 'Unlocks the Range-finder.' },
  { id: 'mortar', name: 'Siege Mortars', work: 48, requires: ['cannon', 'optics'], category: 'military', description: 'Unlocks the long-range Mortar.' },
  { id: 'boiler', name: 'Steam Boilers', work: 42, requires: ['gearbox', 'steel'], category: 'military', description: 'Unlocks the Steam Boiler (powers 12).' },
  // industry
  { id: 'smelting2', name: 'Hot Blast', work: 24, requires: [], category: 'industry', description: 'Smelters and blast furnaces run 50% faster.' },
  { id: 'machining', name: 'Machining', work: 20, requires: [], category: 'industry', description: 'Unlocks the Machine Shop: iron and timber into precision parts.' },
  { id: 'steel', name: 'Crucible Steel', work: 42, requires: ['smelting2'], category: 'industry', description: 'Unlocks the Steelworks and Steel Plating.' },
  { id: 'automation', name: 'Steam Automation', work: 66, requires: ['smelting2', 'gearbox'], category: 'industry', description: 'Unlocks the Steam Drill and Saw Mill: no labour needed.' },
  { id: 'deep_seams', name: 'Deep Seams', work: 36, requires: ['automation'], category: 'industry', description: 'Drills and mines bring up 40% more ore.' },
  { id: 'blastfurnace', name: 'Blast Furnace', work: 60, requires: ['automation', 'steel'], category: 'industry', description: 'Unlocks the Blast Furnace: automated iron.' },
  { id: 'cartridges', name: 'Cartridge Presses', work: 54, requires: ['automation', 'machining'], category: 'industry', description: 'Unlocks the Cartridge Works: automated bolts.' },
  { id: 'assembly_line', name: 'Assembly Lines', work: 48, requires: ['machining'], category: 'industry', description: 'Unlocks the Assembly Hall: faster fabrication.' },
  { id: 'welding', name: 'Arc Welding', work: 36, requires: ['steel'], category: 'industry', description: 'Unlocks the Welding Shop: cheaper machine service.' },
  // logistics
  { id: 'wagons', name: 'Ox Wagons', work: 16, requires: [], category: 'logistics', description: 'Unlocks the Ox Wagon (hauls machines up to weight 40).' },
  { id: 'runners', name: 'Sled Runners', work: 24, requires: ['wagons'], category: 'logistics', description: 'Fit runners to a vehicle: full haul pace in winter.' },
  { id: 'chains', name: 'Snow Chains', work: 18, requires: ['wagons'], category: 'logistics', description: 'Fit chains to a vehicle: better grip in snow and mud.' },
  { id: 'traction', name: 'Steam Traction', work: 60, requires: ['wagons', 'gearbox'], category: 'logistics', description: 'Unlocks the Steam Tractor: heavy hauls, faster.' },
  { id: 'ammo_trains', name: 'Ammunition Trains', work: 30, requires: ['wagons'], category: 'logistics', description: 'Munition convoys to the front carry twice as much per crew-day.' },
  { id: 'oilcloth', name: 'Oilcloth Tarps', work: 12, requires: [], category: 'logistics', description: 'Munitions stacked at the front no longer go damp in wet seasons.' },
  // town
  { id: 'farming2', name: 'Crop Rotation', work: 16, requires: [], category: 'town', description: 'Farm output +25%.' },
  { id: 'cellars', name: 'Root Cellars', work: 16, requires: [], category: 'town', description: 'Food spoils at a third of the rate.' },
  { id: 'hunting', name: 'Hunting Kits', work: 20, requires: [], category: 'town', description: 'Scouts live partly off the land: expeditions need half the provisions.' },
  { id: 'comms', name: 'Signal Mirrors', work: 48, requires: ['hunting'], category: 'town', description: 'Scouts flash reports home: waves are revealed as soon as scouts reach their range, not on return.' },
  { id: 'salvage_rigs', name: 'Salvage Rigs', work: 16, requires: [], category: 'town', description: 'Search parties turn up finds 50% more often.' },
  { id: 'field_lab', name: 'Field Laboratory', work: 36, requires: ['salvage_rigs'], category: 'town', description: 'Research notes from the battlefield are worth twice as much, and strange mechanisms turn up more often.' },
];

export const RESEARCH_BY_ID: Record<string, ResearchDef> = Object.fromEntries(RESEARCH.map((r) => [r.id, r]));
