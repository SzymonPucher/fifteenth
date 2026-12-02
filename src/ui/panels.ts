import { BALANCE } from '../data/balance';
import { BUILDINGS } from '../data/buildings';
import { COMPONENT_BY_ID } from '../data/components';
import { ENEMIES } from '../data/enemies';
import { ITEMS, ITEM_IDS, type Materials } from '../data/items';
import { RESEARCH, RESEARCH_BY_ID } from '../data/research';
import { PHASE_LABEL, dayPhase, daysInMonth } from '../sim/calendar';
import { costLabel } from '../sim/systems/factory';
import { effectiveBom } from '../sim/systems/orders';
import { dailyFoodConsumption, dailyFoodProduction, isSalvageDay } from '../sim/systems/population';
import { availableResearch } from '../sim/systems/research';
import type { GameState } from '../sim/types';
import { waveThreat } from '../sim/waves';
import { esc, fmt } from './dom';

export type Tab = 'month' | 'people' | 'factory' | 'machines' | 'research' | 'salvage' | 'log';

export const TABS: { id: Tab; label: string }[] = [
  { id: 'month', label: 'Month' },
  { id: 'people', label: 'People' },
  { id: 'factory', label: 'Factory' },
  { id: 'machines', label: 'Machines' },
  { id: 'research', label: 'Research' },
  { id: 'salvage', label: 'Salvage' },
  { id: 'log', label: 'Log' },
];

export function tabBadge(state: GameState, tab: Tab): number {
  if (tab === 'month') return state.schedule.warnings.length;
  if (tab === 'salvage') return state.salvageInbox.length;
  return 0;
}

const stepper = (key: string, value: number, canDec: boolean, canInc: boolean) =>
  `<span class="stepper"><button data-act="assign" data-arg="${key}:-1" ${canDec ? '' : 'disabled'}>−</button><b>${value}</b><button data-act="assign" data-arg="${key}:1" ${canInc ? '' : 'disabled'}>+</button></span>`;

function mats(m: Materials): string {
  return costLabel(m);
}

export function renderMonth(s: GameState): string {
  const cal = s.calendar;
  const dim = daysInMonth(cal.month, cal.year);
  const out: string[] = [];
  const toBattle = BALANCE.schedule.battleDay - cal.day;
  out.push(`<h2>${esc(PHASE_LABEL[dayPhase(cal.day)])}</h2>`);
  out.push(`<div class="muted small">${toBattle > 0 ? `${toBattle} day(s) until the Fifteenth.` : toBattle === 0 ? 'Today is the Fifteenth.' : 'The battle is behind you. Service, salvage, plan ahead.'}</div>`);
  // month strip
  const pct = (d: number) => ((d - 1) / dim) * 100;
  out.push(`<div class="timeline" title="Day 11: haul deadline · Day 14: ready · Day 15: battle">`);
  for (let d = 2; d <= dim; d++) out.push(`<i style="left:${pct(d)}%"></i>`);
  out.push(`<div class="mark" style="left:${pct(11)}%;background:var(--warn)"></div><div class="mark" style="left:${pct(15)}%"></div><div class="now" style="left:${pct(cal.day + 0.5)}%"></div></div>`);
  out.push(`<div class="legend"><span style="--c:var(--ink)">today</span><span style="--c:var(--warn)">day 11 haul</span><span style="--c:var(--accent)">day 15 battle</span></div>`);

  if (s.schedule.warnings.length) {
    out.push(`<h3>Warnings</h3><ul class="warnings">${s.schedule.warnings.map((w) => `<li>${esc(w)}</li>`).join('')}</ul>`);
  }

  out.push(`<h3>Production schedule</h3>`);
  if (s.schedule.items.length === 0) out.push(`<div class="muted small">No machine orders. Open <b>Machines</b>, pick a blueprint and click <b>Order</b>, then choose a plot by the road.</div>`);
  for (const it of s.schedule.items) {
    const o = s.productionOrders.find((x) => x.id === it.orderId);
    if (!o) continue;
    const stageLabel = { materials: 'awaiting materials', fabricate: 'in the workshop', transport: 'being hauled', assemble: 'assembling on site', done: 'done' }[it.stage];
    out.push(`<div class="card"><div class="row"><b>${esc(it.name)}</b><span class="pill ${it.status}">${it.status.replace('-', ' ')}</span></div>
      <div class="small muted">${stageLabel} · ${o.stage === 'assemble' ? `${fmt(o.remaining, 1)} assembly day(s) left` : o.stage === 'materials' ? '' : `${fmt(o.remaining, 1)} work left`} · ready ~day ${it.projectedReadyDay >= 99 ? '?' : it.projectedReadyDay}</div>
      <div class="small muted">Haul by day ${it.transportDeadline} · assembly ${o.assemblyDays}d · plot ${o.plot.join(',')}</div>
      ${it.note ? `<div class="small warn">${esc(it.note)}</div>` : ''}</div>`);
  }

  const ammoNeed = s.machines.reduce((a, m) => a + m.stats.ammoPerMinute, 0);
  out.push(`<h3>Defences for the 15th</h3>
    <div class="row"><span>Machines on the line</span><b>${s.machines.length}</b></div>
    <div class="row"><span>Archers (all Fighters)</span><b>${s.population.fighters} · ${fmt(s.population.fighters * BALANCE.battle.archerDpsPerFighter, 1)} dps</b></div>
    <div class="row"><span>Machine damage</span><b>${fmt(s.machines.reduce((a, m) => a + m.stats.dps, 0), 1)} dps</b></div>
    <div class="row"><span>Ammunition / appetite</span><b class="${s.stock.ammo < ammoNeed ? 'warn' : ''}">${fmt(s.stock.ammo)} / ${fmt(ammoNeed)} per min</b></div>`);

  out.push(`<h3>Scout reports</h3>`);
  for (const w of s.revealedWaves.filter((x) => !(x.monthIndex === cal.monthIndex && cal.day > BALANCE.schedule.battleDay))) {
    out.push(`<div class="card"><div class="row"><b>${esc(w.label)}</b><span class="small muted">${w.total} creatures · threat ${fmt(waveThreat(w))}</span></div>
      <div class="small">${Object.entries(w.counts).map(([id, n]) => `${n}× ${esc(ENEMIES[id]?.name ?? id)}`).join(' · ')}</div></div>`);
  }
  if (s.lastBattle) {
    const b = s.lastBattle;
    out.push(`<h3>Last battle (${esc(b.label)})</h3><div class="card small">
      Felled <b>${b.kills}/${b.enemies}</b> · reached gate <b class="${b.leaked ? 'bad' : 'good'}">${b.leaked}</b> · hearth −${b.hearthDamage}${b.casualties ? ` · ${b.casualties} Fighters lost` : ''}<br>
      ${b.machinesFought} machine(s), ${b.shots} shots, ${b.ammoUsed} ammunition, ${b.salvagePoints} salvage left on the field</div>`);
  }
  return out.join('');
}

export function renderPeople(s: GameState): string {
  const p = s.population;
  const a = p.assign;
  const freeF = p.fighters - a.labor - a.salvage;
  const usedE = a.research + a.workshop + a.field;
  const freeE = p.engineers - usedE;
  const prod = dailyFoodProduction(s);
  const cons = dailyFoodConsumption(s);
  const net = prod - cons;
  const days = net < 0 ? Math.floor(s.food.stock / -net) : Infinity;
  const needLabor = s.factory.buildings.reduce((n, b) => n + BUILDINGS[b.type].workers, 0);
  return `
  <h2>Food</h2>
  <div class="row"><span>Granary</span><b>${fmt(s.food.stock, 1)}</b></div>
  <div class="row"><span>Farmed per day (${freeF} Fighters in the fields)</span><b class="good">+${fmt(prod, 1)}</b></div>
  <div class="row"><span>Eaten per day (incl. scout provisions)</span><b class="bad">−${fmt(cons, 1)}</b></div>
  <div class="row"><span>Balance</span><b class="${net < 0 ? 'bad' : 'good'}">${net >= 0 ? '+' : ''}${fmt(net, 1)}/day${net < 0 ? ` · ${days} days left` : ''}</b></div>
  ${p.starvingDays > 0 ? `<div class="card bad small">The town is starving (${p.starvingDays} days): all work at half pace, people will die.</div>` : ''}

  <h2 style="margin-top:14px">Fighters · ${p.fighters}</h2>
  <div class="small muted">Farm by default. On the 15th every Fighter defends the gate as an archer and crews the machines.</div>
  <div class="row"><span>Factory labour <span class="small muted">(buildings need ${needLabor})</span></span>${stepper('labor', a.labor, a.labor > 0, freeF > 0)}</div>
  <div class="row"><span>Battlefield search <span class="small muted">(days 16–17)</span></span>${stepper('salvage', a.salvage, a.salvage > 0, freeF > 0)}</div>
  <div class="row"><span>Farming</span><b>${freeF}${isSalvageDay(s) ? '' : a.salvage ? ` <span class="small muted">(+${a.salvage} searchers farm until the search)</span>` : ''}</b></div>

  <h2 style="margin-top:14px">Engineers · ${p.engineers}</h2>
  <div class="small muted">Rest on the 15th. Past ${BALANCE.work.softCap} on one job, extra hands add only ${BALANCE.work.overCapEfficiency * 100}%.</div>
  <div class="row"><span>Research</span>${stepper('research', a.research, a.research > 0, freeE > 0)}</div>
  <div class="row"><span>Workshop (fabrication)</span>${stepper('workshop', a.workshop, a.workshop > 0, freeE > 0)}</div>
  <div class="row"><span>Field (haul, assemble, service)</span>${stepper('field', a.field, a.field > 0, freeE > 0)}</div>
  <div class="row"><span>Idle</span><b class="${freeE > 0 ? 'warn' : ''}">${freeE}</b></div>

  <h2 style="margin-top:14px">Scouts · ${p.scouts}</h2>
  <div class="small muted">Carry provisions into the Wilds and report the next ${s.scouts.reach} month(s) of the Procession. Expeditions, reskilling school and long-range scouting arrive in a later phase.</div>`;
}

export function renderFactory(s: GameState): string {
  const out: string[] = [];
  out.push(`<h2>Depot stock</h2>`);
  for (const it of ITEM_IDS) out.push(`<div class="row"><span>${ITEMS[it].name}</span><b>${fmt(s.stock[it])}</b></div>`);
  out.push(`<h3>How the line works</h3><div class="small muted">Fighters staff buildings (People → Factory labour). Buildings keep their output until a <b>conveyor</b> carries it on. Typical line: Hand Mine → Smelter → Depot, Lumber Camp → Depot, Depot → Ammunition Press → Depot. The Workshop takes materials straight from the Depot.</div>`);
  out.push(`<h3>Buildings</h3>`);
  const conv = s.factory.conveyors;
  const name = (id: number) => {
    const b = s.factory.buildings.find((x) => x.id === id);
    return b ? BUILDINGS[b.type].name : '?';
  };
  for (const b of s.factory.buildings) {
    const def = BUILDINGS[b.type];
    if (!def.recipe) continue;
    const outs = conv.filter((c) => c.from === b.id);
    const ins = conv.filter((c) => c.to === b.id);
    const needsInput = Object.keys(def.recipe.inputs).length > 0;
    const held = Object.entries(b.outBuf).filter(([, v]) => (v ?? 0) > 0).map(([k, v]) => `${fmt(v ?? 0)} ${k}`).join(', ');
    const produced = Object.entries(b.producedLastDay).map(([k, v]) => `${v} ${k}`).join(', ');
    const problems: string[] = [];
    if (b.staffing < 1) problems.push(b.staffing === 0 ? 'no workers' : `understaffed (${Math.round(b.staffing * 100)}%)`);
    if (outs.length === 0) problems.push('output not connected');
    if (needsInput && ins.length === 0) problems.push('no input conveyor');
    out.push(`<div class="card"><div class="row"><b>${def.name}</b><span class="small muted">${def.workers} workers</span></div>
      <div class="small">${esc(def.description)}</div>
      <div class="small muted">Yesterday: ${produced || 'nothing'}${held ? ` · holding ${held}` : ''}</div>
      ${outs.length ? `<div class="small muted">→ ${outs.map((c) => name(c.to)).join(', ')}</div>` : ''}
      ${problems.length ? `<div class="small warn">${problems.join(' · ')}</div>` : ''}</div>`);
  }
  if (!s.factory.buildings.some((b) => BUILDINGS[b.type].recipe)) out.push(`<div class="muted small">Nothing built yet. Use the tools on the left: place a Lumber Camp on the woods and a Hand Mine on an ore seam.</div>`);
  out.push(`<h3>Conveyors (${conv.length})</h3>`);
  for (const c of conv) out.push(`<div class="row small"><span>${name(c.from)} → ${name(c.to)}</span><span class="muted">${c.tiles.length} tiles · moved ${c.movedLastDay}</span></div>`);
  return out.join('');
}

export function renderMachines(s: GameState): string {
  const out: string[] = [];
  out.push(`<div class="row"><h2>Blueprints</h2><button class="primary" data-act="creator" data-arg="">New design</button></div>`);
  for (const bp of s.blueprints) {
    const st = bp.stats;
    const { bom, salvaged } = effectiveBom(s, bp.cells);
    out.push(`<div class="card"><div class="row"><b>${esc(bp.name)} <span class="small muted">v${bp.version}</span></b>${st.valid ? '' : '<span class="pill late">invalid</span>'}</div>
      <div class="small">${fmt(st.dps, 1)} dps · range ${fmt(st.maxRange, 1)} · elevation ${st.elevation} · weight ${st.weight}</div>
      <div class="small muted">Costs ${mats(bom)}${salvaged.length ? ` (+${salvaged.length} salvaged part)` : ''} · workshop ${st.fabricateWork}d · haul ${st.transportWork} · assembly ${st.assemblyDays}d · ${st.ammoPerMinute} ammo/min</div>
      <div class="row" style="justify-content:flex-start;gap:6px"><button data-act="order" data-arg="${bp.id}" ${st.valid ? '' : 'disabled'}>Order…</button><button data-act="creator" data-arg="${bp.id}">Edit</button><button data-act="delete-bp" data-arg="${bp.id}">Delete</button></div></div>`);
  }
  out.push(`<h3>Orders (${s.productionOrders.length})</h3>`);
  if (!s.productionOrders.length) out.push(`<div class="small muted">None.</div>`);
  for (const o of s.productionOrders) {
    out.push(`<div class="row small"><span><b>${esc(o.name)}</b> · ${o.stage} · plot ${o.plot.join(',')}</span><button data-act="cancel-order" data-arg="${o.id}">Cancel</button></div>`);
  }
  out.push(`<h3>On the line (${s.machines.length})</h3>`);
  if (!s.machines.length) out.push(`<div class="small muted">No machines deployed yet.</div>`);
  for (const m of s.machines) {
    out.push(`<div class="card" data-act="focus-machine" data-arg="${m.id}" style="cursor:pointer"><div class="row"><b>${esc(m.name)}</b><span class="small ${m.condition < 50 ? 'bad' : m.condition < 100 ? 'warn' : 'good'}">${Math.round(m.condition)}% condition</span></div>
      <div class="small muted">Plot ${m.origin.join(',')} · ${fmt(m.stats.dps, 1)} dps · range ${fmt(m.stats.maxRange, 1)} · ${m.battles} battle(s)</div>
      ${m.serviceRemaining > 0 ? `<div class="small warn">Needs service: ${fmt(m.serviceRemaining, 1)} field-days${m.servicePaid ? '' : `, ${m.stats.serviceIron} iron`}</div>` : ''}
      <div class="row" style="justify-content:flex-end"><button data-act="dismantle" data-arg="${m.id}">Dismantle</button></div></div>`);
  }
  const inv = Object.entries(s.componentInventory).filter(([, n]) => n > 0);
  out.push(`<h3>Parts store (salvaged)</h3>`);
  out.push(inv.length ? inv.map(([id, n]) => `<div class="row small"><span>${esc(COMPONENT_BY_ID[id]?.name ?? id)}</span><b>${n}</b></div>`).join('') : `<div class="small muted">Empty. Battlefield searches can turn up ready-made parts, which replace their material cost and even let you use parts you haven't researched.</div>`);
  return out.join('');
}

export function renderResearch(s: GameState): string {
  const r = s.research;
  const avail = availableResearch(s);
  const out: string[] = [];
  out.push(`<h2>Research</h2><div class="small muted">${s.population.assign.research} engineer(s) assigned. Progress goes to the focused project.</div>`);
  for (const def of RESEARCH) {
    const done = r.completed.includes(def.id);
    const prog = r.progress[def.id] ?? 0;
    const can = avail.includes(def.id);
    const focused = r.current === def.id;
    out.push(`<div class="card"><div class="row"><b>${esc(def.name)}</b>${done ? '<span class="pill on-track">done</span>' : focused ? '<span class="pill at-risk">in progress</span>' : can ? `<button data-act="research" data-arg="${def.id}">Focus</button>` : '<span class="small muted">locked</span>'}</div>
      <div class="small">${esc(def.description)}</div>
      ${!done ? `<div class="bar" style="width:100%"><i style="width:${Math.min(100, (prog / def.work) * 100)}%"></i></div><div class="small muted">${fmt(prog, 1)} / ${def.work} engineer-days${def.requires.length ? ` · needs ${def.requires.map((q) => RESEARCH_BY_ID[q].name).join(', ')}` : ''}</div>` : ''}</div>`);
  }
  return out.join('');
}

export function renderSalvage(s: GameState): string {
  const out: string[] = [];
  out.push(`<h2>Battlefield salvage</h2>`);
  out.push(`<div class="row"><span>Remains on the field</span><b>${s.salvage.pool}</b></div>`);
  out.push(`<div class="row"><span>Searchers (People tab)</span><b>${s.population.assign.salvage}</b></div>`);
  out.push(`<div class="small muted">After the 15th, Fighters assigned to search comb the field on days 16 and 17 instead of farming. Each find is optional: claim it or leave it.</div>`);
  out.push(`<h3>Finds (${s.salvageInbox.length})</h3>`);
  if (!s.salvageInbox.length) out.push(`<div class="small muted">Nothing waiting.</div>`);
  for (const it of s.salvageInbox) {
    const what = it.kind === 'component' ? 'Ready component: goes to the parts store.' : it.kind === 'accelerant' ? `Research notes: +${BALANCE.salvage.accelerantWork} progress.` : 'Disassemble to complete that research outright.';
    out.push(`<div class="card"><b>${esc(it.label)}</b><div class="small muted">${what} Found ${esc(it.foundOn)}.</div>
      <div class="row" style="justify-content:flex-end;gap:6px"><button data-act="discard" data-arg="${it.id}">Leave it</button><button class="primary" data-act="claim" data-arg="${it.id}">Claim</button></div></div>`);
  }
  return out.join('');
}

export function renderLog(s: GameState): string {
  return `<ul class="log">${s.log.map((l) => `<li class="${l.tone}"><small>${esc(l.date)}</small>${esc(l.text)}</li>`).join('')}</ul>`;
}

export function renderTab(s: GameState, tab: Tab): string {
  switch (tab) {
    case 'month': return renderMonth(s);
    case 'people': return renderPeople(s);
    case 'factory': return renderFactory(s);
    case 'machines': return renderMachines(s);
    case 'research': return renderResearch(s);
    case 'salvage': return renderSalvage(s);
    case 'log': return renderLog(s);
  }
}
