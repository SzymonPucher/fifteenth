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
  { id: 'gearbox', name: 'Flywheel Gearbox', work: 10, requires: ['feeder'], description: 'Unlocks a stronger power source.' },
  { id: 'autogun', name: 'Rattle-gun', work: 18, requires: ['feeder', 'gearbox'], description: 'Unlocks the rapid-fire Rattle-gun.' },
  { id: 'smelting2', name: 'Hot Blast', work: 12, requires: [], description: 'Smelters run 50% faster.' },
  { id: 'farming2', name: 'Crop Rotation', work: 8, requires: [], description: 'Farm output +25%.' },
];

export const RESEARCH_BY_ID: Record<string, ResearchDef> = Object.fromEntries(RESEARCH.map((r) => [r.id, r]));
