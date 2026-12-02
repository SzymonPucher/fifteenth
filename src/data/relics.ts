/** Relics: permanent, run-long boons. Bosses always leave theirs; minor ones turn up in searches. */
export interface RelicDef {
  id: string;
  name: string;
  source: 'boss' | 'search';
  description: string;
}

export const RELICS: Record<string, RelicDef> = {
  antler_crown: { id: 'antler_crown', name: 'Antler Crown', source: 'boss', description: 'Hung over the gate: the hearth’s maximum rises by 25 and it is restored in full.' },
  brood_sac: { id: 'brood_sac', name: 'Dried Brood-sac', source: 'boss', description: 'Burned as bait, it draws the dead together: every kill leaves 1 more salvage.' },
  reeve_lantern: { id: 'reeve_lantern', name: 'Reeve’s Lantern', source: 'boss', description: 'Engineers read by its light: research runs 20% faster.' },
  rime_heart: { id: 'rime_heart', name: 'Rime Heart', source: 'boss', description: 'Frost obeys it: hauling and on-site assembly never fall below 85% pace.' },
  wyrm_scale: { id: 'wyrm_scale', name: 'Wyrm Scale', source: 'boss', description: 'Nailed to every blockade: they are built 40% stronger.' },
  gunners_charm: { id: 'gunners_charm', name: 'Gunner’s Charm', source: 'search', description: 'Machines fire 10% faster.' },
  surveyors_chain: { id: 'surveyors_chain', name: 'Surveyor’s Chain', source: 'search', description: 'Scout expeditions reveal one month further.' },
  quartermasters_ledger: { id: 'quartermasters_ledger', name: 'Quartermaster’s Ledger', source: 'search', description: 'Munition convoys carry 50% more.' },
};

export const SEARCH_RELICS = Object.values(RELICS).filter((r) => r.source === 'search').map((r) => r.id);
