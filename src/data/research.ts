export interface ResearchDef {
  id: string;
  name: string;
  work: number; // engineer-days
  requires: string[];
  description: string;
}

export const RESEARCH: ResearchDef[] = [
  { id: 'pistons', name: 'Piston Jacks', work: 10, requires: [], description: 'Unlocks the Piston Jack: raise weapons to fire over the line.' },
  { id: 'ballista', name: 'Torsion Ballista', work: 12, requires: [], description: 'Unlocks the Ballista weapon.' },
  { id: 'feeder', name: 'Belt Feeders', work: 8, requires: [], description: 'Unlocks the Belt Feeder ammo component.' },
  { id: 'wagons', name: 'Ox Wagons', work: 8, requires: [], description: 'Unlocks the Ox Wagon (hauls machines up to weight 40).' },
  { id: 'runners', name: 'Sled Runners', work: 8, requires: ['wagons'], description: 'Fit runners to a vehicle: full haul pace in winter.' },
  { id: 'chains', name: 'Snow Chains', work: 6, requires: ['wagons'], description: 'Fit chains to a vehicle: better grip in snow and mud.' },
  { id: 'gearbox', name: 'Flywheel Gearbox', work: 10, requires: ['feeder'], description: 'Unlocks a stronger power source.' },
  { id: 'autogun', name: 'Rattle-gun', work: 18, requires: ['feeder', 'gearbox'], description: 'Unlocks the rapid-fire Rattle-gun.' },
  { id: 'traction', name: 'Steam Traction', work: 20, requires: ['wagons', 'gearbox'], description: 'Unlocks the Steam Tractor: heavy hauls, faster.' },
  { id: 'icedams', name: 'Ice Dams', work: 6, requires: [], description: 'Unlocks the Ice Dam blockade (winter only).' },
  { id: 'smelting2', name: 'Hot Blast', work: 12, requires: [], description: 'Smelters run 50% faster.' },
  { id: 'farming2', name: 'Crop Rotation', work: 8, requires: [], description: 'Farm output +25%.' },
  { id: 'cellars', name: 'Root Cellars', work: 8, requires: [], description: 'Food spoils at a third of the rate.' },
  { id: 'hunting', name: 'Hunting Kits', work: 10, requires: [], description: 'Scouts live partly off the land: expeditions need half the provisions.' },
  { id: 'comms', name: 'Signal Mirrors', work: 16, requires: ['hunting'], description: 'Scouts flash reports home: waves are revealed as soon as scouts reach their range, not on return.' },
  { id: 'automation', name: 'Steam Automation', work: 22, requires: ['smelting2', 'gearbox'], description: 'Unlocks the Steam Drill and Saw Mill: no labour needed.' },
];

export const RESEARCH_BY_ID: Record<string, ResearchDef> = Object.fromEntries(RESEARCH.map((r) => [r.id, r]));
