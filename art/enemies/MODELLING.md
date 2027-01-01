# Modelling an enemy

Every map has a source file `scripts/bestiary/<map>.txt`. The last column of a row describes how the enemy looks, moves and
attacks. Its model goes into `art/enemies/maps/<map>.py`, which ends with a dict of all its models:

```python
ENEMIES = {
    'pick_penguin': (pick_penguin, 128, 1.6, True),  # builder, cell px (always 128), nominal, has an attack animation
}
```

## What a builder does

- It takes nothing and returns `(rig, pose)`. `rig` is a `rig.Rig` from `art/enemies/rig.py`; read that file and a few models in
  `enemies.py` first (`crab_hermit`, `mossback_stagbeast`, `ticking_gull`, `rust_leech` show four kinds of bodies).
- The model faces **+X**, Z is up, Y is its left. Feet stand on z = 0. Flying ones keep their body around z = 0.62 to 0.8, feet clear of the ground.
- `pose(p, attack)` sets the bones for phase `p` in [0, 1). It must set **every bone it ever moves on every call**, because frames are not
  rendered in order. Both loops are seamless: p = 0.999 looks like p = 0. Use 16 frames per loop.
- Call `r.shadow(rx, ry)` once. Flying enemies have a smaller, softer footprint than their body.
- Flying enemies (`fly` in the bestiary) have no attack loop: pass `False`, 16 wing or drift frames. Everyone else has one.
- Size: a normal creature is about 1.0 to 1.3 units in its largest dimension with nominal 1.6. The game scales it by its toughness, so a mammoth is not modelled bigger than a penguin. Swarm creatures (group of 7 or more) are about 0.6 to 0.7 units, nominal 1.0.

## What makes it good

- It is seen at 60 to 110 pixels. **The silhouette has to tell the joke**: exaggerate the odd part (head, tool, shell) to a third or
  half of the figure. Thin parts below 0.03 units vanish.
- Two things at once must read at a glance: "gorilla" and "octopus", "sofa" and "caterpillar". If either is not clear in the picture, change it.
- Eyes, mouth or a face-like part on nearly everyone, on the +X side, large.
- 3 to 5 colours, from the palette at the top of `enemies.py` where it fits, plus whatever the description names. A light part against a dark one. Dark figures need a light accent, the grounds are dark (#4a5a63, #4b4740, #4a3a33, #35323d).
- Glow (`glow=1.0` to `2.0`) only for fire, lamps, eyes and magic. `alpha` for ghosts, glass, water; parts with alpha have no outline.
- Animation with weight: body bob, counter-swing, secondary motion a beat later (tails, tentacles, lids, chains). Something should always be moving that is not a leg. Walks step with alternating feet; hops squash and stretch; heavy ones shift from side to side. The attack has a wind-up, a fast strike (`swing(p)` in `enemies.py`) and a recovery.
- `bodies.py` has the common motions: `waddle`, `quadruped`, `hop`, `scuttle`, `flap`, `sway`, `serpent`, `wheel`, `bob`, `eyes`, `mouth`. `maps/frostbound_mine.py` shows them in use and is the bar to reach.
- Also in `bodies.py`: `topple` tips something heavy over the front or back edge of its foot instead of through the ground; `cord` and `lead` draw a rope, wire or leash that stays tied to a moving part in every pose (call `lead` last).
- The camera takes in the largest pose of the whole sheet. A strike that reaches far makes the creature small in every frame, so lean back in the wind-up and reach about a third of a body length.
- No two enemies of a map share a body plan with other colours. Share code for gaits and limbs, not looks.

## Weathered models

The full roster uses `PatinaRig` in
`patina.py`. It removes the ink shell, adds a cool backlight and gives opaque surfaces a grain that follows each
bone. Use `sweep` for tapered forms and `loft` for custom cross-sections. Each of these rigs samples 16 poses
per loop at the same playback speed, and sets its own three-quarter view for the 320 px portrait.

Use the helpers in `anatomy.py` for the original cast. The regional models use `CarvedRig` in
`carving.py` for layered surfaces, hinged details, face shapes and jointed legs. Return
`r, r.animate(pose, weight, yaw)` with this rig. The wrapper finishes the foot placement after
the torso moves. Weight changes the timing within the loop. Yaw turns the portrait in degrees.

The Shovel Flamingo, Sewing Mantis, Lullaby Nurse, Stapler Pup and Plough Goat use custom rigs
with `--samples 72` and `--quality 87 --alpha 100`. The remaining renders use `--portrait-samples 64`
and `--quality 84 --alpha 95 --method 3`. Use `--samples 24` for the original cast, 18 for
Ashfall Forge and 16 for the remaining regions.
Keep the 128 px cells for regular creatures. With two 16-frame loops the sheet is already
4096 px wide. The four original bosses use 256 px cells. The packer places each boss's
attack row directly below its walk row to fit a 4096 × 4096 texture, preserving frame order.

## Looking at it

```
blender -b --factory-startup -P art/enemies/render.py -- --out art/out/look --only pick_penguin,snowling --preview
python art/enemies/contact.py art/out/look art/out/look/_contact.png pick_penguin snowling
```

A preview has four facings (rows: toward +x, then turned) and five frames: three of the walk, two of the attack. `contact.py` puts up to a
dozen of them on one picture, with one frame at the size of the game. Look at the picture, fix what does not read, look again.
Only one render runs at a time on this machine (they wait for each other), so preview several enemies in one call.
For a first look `--samples 3` is enough and much faster; check once more at the usual quality when a model is done.

Do not run full renders or `pack.py`, and do not touch other files than your map's file: sheets are rendered and packed in one go at the end.
