import type { Materials } from './items';

export interface VehicleDef {
  id: string;
  name: string;
  capacity: number; // max machine weight it can haul
  speed: number; // multiplier on haul work
  cost: Materials;
  research?: string;
  description: string;
}

export interface GearDef {
  id: string;
  name: string;
  cost: Materials;
  research: string;
  description: string;
}

export const VEHICLES: Record<string, VehicleDef> = {
  cart: { id: 'cart', name: 'Hand Cart', capacity: 18, speed: 1, cost: { wood: 6 }, description: 'Pushed by engineers. Light machines only.' },
  wagon: { id: 'wagon', name: 'Ox Wagon', capacity: 40, speed: 1, cost: { wood: 14, iron: 4 }, research: 'wagons', description: 'Hauls mid-weight machines.' },
  tractor: { id: 'tractor', name: 'Steam Tractor', capacity: 80, speed: 1.5, cost: { wood: 6, iron: 22 }, research: 'traction', description: 'A stronger drive: heavy loads, faster hauling.' },
};

export const GEAR: Record<string, GearDef> = {
  runners: { id: 'runners', name: 'Sled Runners', cost: { wood: 5 }, research: 'runners', description: 'In winter this vehicle hauls at full summer pace.' },
  chains: { id: 'chains', name: 'Snow Chains', cost: { iron: 5 }, research: 'chains', description: 'Grip in snow and mud: +0.25 to the season’s haul factor.' },
};
