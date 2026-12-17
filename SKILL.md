---
name: fivem-weapon-workflow
description: Build or fix add-on weapons for FiveM / GTA V Enhanced the way Rockstar builds theirs - a weapon is a skinned .ydr (not a yft) with the game's weapon skeleton, a palette shader for tints, separate magazine / scope / suppressor component drawables, box collision, weapons.meta + weaponcomponents.meta + weaponarchetypes.meta + weaponanimations.meta, an audio chain (dat151 / dat54 / awc), and vanilla animation clips that overwrite the weapon's bone positions. Includes CodeWalker tools that dump any vanilla weapon (ydr, ytd, ycd clips, metas, audio) to check against, the animation-track rule that decides where bones may sit, the legal checklist for a real-gun-inspired weapon, a symptom table, and the order to build one from references to a GitHub release. Use when making or fixing a FiveM weapon (model, textures, tints, magazines, scopes, sound, reload / fire animations, weapon metas, weapon wheel, ammo) or when unsure how Rockstar does something on their guns; dump vanilla instead of guessing.
---

# FiveM weapon workflow

Settle weapon conventions against Rockstar's own guns, not forum lore. The facts below were measured from vanilla
assault rifle dumps (`w_ar_assaultrifle`, its mags, its clip dictionaries, its metas and audio) with the bundled
`weapdump` tool. The worked example is an original rifle, `quill-rifle` (Blender + Sollumz scripts, procedural textures,
synthesised sound, meta generator, release script). It is **not public yet and not yet proven in game** (see "Not
verified yet" below); paths such as `blender/spec.py` and `tools/genmeta.py` in this guide point into it.

**Rockstar's way is the default.** Before inventing a structure, dump the vanilla weapon of the same kind and copy it;
deviate only for a measured reason. **Test in game once, when the weapon already looks right in a textured preview**:
early in-game tests of a grey box are wasted restarts (the user's rule).

Companion skills: `blender` (Blender 5 + Sollumz facts), `fivem-prop-workflow` (mapscan, ydr/ytd/ytyp basics, Alchemist),
`fivem-vehicle-workflow` (same "check vanilla" method, audio file formats), `fivem-local-harness` (drive the game for the
one test), `repo-licensing` (before publishing), `parts-library` (reusable custom parts), `stop-check` (exit gate).

**Texture cap (user rule, every asset): no texture you ship is larger than 1024x1024.** Get sharpness from a densely packed atlas (pack by part shape, share mirrored halves, leave no empty space), never from a bigger file.

**Modular by default (user rule, every weapon): players must be able to make the gun theirs.** Ship swappable parts
(each kind the gun naturally has: magazine, barrel or muzzle, stock, handguard or grip, optic) and skins (the 8 palette
tints at least, plus patterned skins). Plan them at the design step so the model is split at those joints. A patterned
skin the way the game does it: a `CWeaponComponentVariantModelInfo` on the `gun_root` attach point (`CreateObject`
false, `Model` = the re-textured weapon model, `ExtraComponents` swapping each part's model), as
`COMPONENT_ASSAULTRIFLE_VARMOD_LUXE` does (drop its `TintIndexOverride` so the tint stays the player's).
Built in quill-rifle, **not checked in game**:
- Paint patterns into the palette column (diffuse alpha), not into colour: three camouflage columns, their colours per
  tint row, so every pattern comes in every tint and the mesh, normal and spec maps stay as they are.
- Apply after wear: move only texels still at their part's own column (within half a column; a column and a half down
  for wood and its stain), so bare metal, dirt and stamped marks show through. Compute the pattern from the position on
  the gun so it runs across parts.
- Export the same blend again per skin as `<model>_<skin>` (+ `_hi`) with its own texture set. Each skin adds every
  painted model's textures again: check the resource size (quill-rifle: about 17 MB per skin over both generations).

**How many attachments fit** (read from the game's weapon metas, Dec 2026; none of it pushed to its limit in game):
- At most **7 attach points** on any vanilla weapon (Mk2 rifles use all 7), and **11 parts on one point** (their camos).
  The YimMenu Weapon-Editor docs say not to go past 12 per bone. Only one part per point is on the gun at once.
- A vanilla skin swaps at most 7 parts (`ExtraComponents`); more is untried.
- `CWeaponComponentInfo` pool: FiveM allows `increase_pool_size` up to 2048.
- Shaders that exist for the odd parts: `weapon_normal_spec_cutout_palette.sps` (tintable netting / wraps as a cheap
  cut-out shell), `weapon_emissivestrong_alpha.sps` (lit reticles).

## Order of work

1. **Design and legal** ([references/legal.md](references/legal.md)): original name, no maker marks, own measurements.
   Reference photos stay out of the repo.
2. **Dump the vanilla weapon** you are replacing in role (rifle, pistol, SMG ...) with `scripts/weapdump` (below).
3. **Model**: one skinned mesh on the weapon skeleton, frame +X forward / +Z up, bore at z 0.0414 for rifles. Components
   (mag, scope, suppressor) are their own small drawables.
4. **Textures**: grey detail diffuse (alpha = palette column) + normal + spec + a 128x32 palette (row = tint).
   Check the look (below) before anything else: a preview that reads as a toy is not ready.
5. **Export** with Sollumz 2.9.1: it writes GEN8 (`stream/`) and GEN9 (`stream_enhanced/`) natively, no Alchemist.
6. **Metas**: clone the vanilla entries and change values; **animations**: reuse the vanilla clip sets (below).
7. **Audio**: ItemAudioSettings -> WeaponSettings -> sounds -> awc (below).
8. **Assemble, install, test once** with `fivem-local-harness`, fix, quit the game.
9. **Publish**: own repo + README with previews + release zip; run `repo-licensing` first.

## Tools (scripts/)

Build the dumper once (a local CodeWalker clone is needed: it has no licence, never commit a copy):

```
dotnet build scripts/weapdump -c Release -p:CodeWalkerDir=<CodeWalker clone>      # .NET 8 SDK
GTA5_DIR=<GTA V folder, legacy or Enhanced> weapdump.exe <outdir> meta|list|ydr|yft|ydd|ytd|ycd|rel|awc|file ...
```

- `weapdump <out> meta` dumps the weapon metas; `list <pattern>` finds archives; `ydr w_ar_assaultrifle`, `ytd`, `ycd
  weapons@rifle@hi@assault_rifle`, `rel` (audio dat files), `awc` (sound banks) dump to XML. `file <path>...` (no type word; the extension decides)
  reads back a **local** file: use it on your own export to prove the bones, shader and textures are what you meant.
- `scripts/weapinfo.py file.ydr.xml [--bones] [--params]` summarises a ydr dump (bbox, shader and textures, bones with
  tags and flags, tris, collision).
- `scripts/ycdtracks.py file.ycd.xml` lists, per clip, which weapon bones get a translation track and its values.
- `scripts/joaat.py name` hashes a name (CodeWalker prints `hash_XXXXXXXX`); `scripts/metaget.py glob needle` greps a dump.
- Dumps are Rockstar's data: keep them in a local folder that no repo contains.

## Making it look real (what fixed a "looks like Roblox" first pass)

- **Trace, don't block out.** Crop the reference side photo 2-3x and copy the receiver, stock, handguard and magazine
  well outlines point by point (a `rp((x, y), ...)` helper that maps crop pixels to game metres). Stacked boxes read as
  a toy however good the texture is. Model the real interruptions: trigger window, ejection port with a bolt behind it,
  handle slot, pressed panels, ribs, pins, sling loops, the sight base.
- **Big soft edges** (stock, handguard, cover): offset the outline itself into rings and cap them (`round_extrude`).
  The bevel modifier's "clamp overlap" silently shrinks the WHOLE bevel to the smallest neighbouring edge.
- **Unroll round parts** (tube, scope body) with cylindrical UVs; planar / triplanar projection smears grain and knurl.
  Knurl only the side faces of a drum, and give each drum axis its own recipe.
- **Studio preview**: a dark grey sweep, long thin softboxes (they draw a line down every tube), Khronos PBR Neutral,
  and a non-metallic material whose roughness and specular level come from the spec map, like the game's shader. Flat
  grey world light makes anything look like plastic.
- Small things that sell it: a light catch on bevels (brighten texels where the normal turns), AO, broad variation in
  wood (two noise scales), a mid-grey rather than pure black metal.
- **Check surface features on 2-3 photos.** A dark side photo hid a suppressor's knurled grip completely, so it was
  modelled at the wrong end. Crop and enlarge the parts (magazine, sights, optic, trigger group) before modelling them:
  rib patterns, screws, levers and lens caps only show at that size.

- **Overlay the render on the photo.** Fit a similarity transform (scale, rotation, shift) from 4-6 point pairs that you
  picked on both images (rear of the stock, the mag well, the trigger guard, the optic), leaving out any part you made
  longer on purpose; the fitted scale should come out at the expected photo scale (quill-rifle: 0.895 against 0.8965),
  which proves the model is to size. Then write an outline and a 50 % stack picture: faults show as a few pixels of
  mismatch you cannot judge by eye. Render ortho with a known px/m (1.12 m over 1920 px = 1714 px/m).
- **Laminated wood**: draw the ply contour lines from the wood's own side walls (texels with a sideways normal), not
  from every convex edge, or pins and metal inlets get rings round them. Pale lacquered birch with golden end grain
  and a red figure beats brown "mould": keep the dirt layer off wood (about a third of the metal's).
- **Texture recipes use absolute radii** (`r > TUBE_R + 0.0001`): change a part's radius and the knurl, bands or caps
  that were keyed to it vanish with no error. Re-run the texture step and look whenever geometry radii move.
- **Compare one area at a time.** Crop the trace photo round the grip, receiver or stock and render the model from the
  same side at the same framing; look at the two together. Three detail passes judged on whole-gun views missed a grip
  raked 30 degrees wrong, a receiver rear 2 cm too deep and a trigger-guard leg 2 cm too far back. Get shapes right
  before adding detail. A crop with a pixel ruler drawn on it gives the outline points directly.
- **A side overlay proves only the side outline.** quill-rifle's forend matched its side photo within 2 mm and was still
  wrong: the outline had been pushed straight across into a slab, and the real part has a grooved, swelled underside.
  When one part "isn't right", find it sold alone (airsoft spare handguards and grips are photographed off the gun),
  render yours alone at the same angle beside it, trace both end outlines, sketch the cross-section, and show the user
  the differences **before** building. Those photos are for looking only.
- **Fix which way up a lone part is from the real gun, before measuring it.** Shops shoot parts in any orientation.
  quill-rifle read one as upside down, fitted a camera to it with small residuals, and built the whole cross-section
  inverted: a fit converges either way up, so residuals prove nothing. Find one feature of the part on a photo of the
  complete rifle (brighten the crop; a hollow or ridge shows as a shaded line) and name top and bottom from that.
- **A tilted side photo shifts the near face up or down against centre-line parts** (a forend's side is 23 mm nearer
  the camera than the barrel's outline): offset = 23 mm x sin(tilt), and the direction depends on the tilt. Do not take
  heights over the barrel from one photo.
- **Trace from the sharpest photo, not the one you anchored on.** Keep the clean side cut-out for scale, then register a
  full-size original to it with a similarity transform fitted to a few shared features (`out = a * (x + iy) + b` with
  complex `a`, `b`; 0.69 px rms) and trace small parts at 8x from the original.
- **Both sides, against photos of both sides.** A rifle's left and right share almost nothing: never mirror one. Prove
  which is which against a vanilla weapon's bones (marksman rifle mk2: `Gun_Cock1` is at -Y, so -Y is the right side).
  Blend the side render over the photo to see outline errors, then show the user both sides and let them circle faults.
- **Wood against metal:** define the joint's points once, build the metal plate from them and cut the wood with the
  same list. Two separately traced outlines leave a wavy joint with slivers.
- **Guards, latches and loops are one closed polygon**, not bars laid end to end: bars show gaps and kinks at each joint.
- **A stamped receiver cover is not a box:** loft an arch cross-section along a traced top line, rounder or flatter per
  side. It is usually tighter and rounder than it looks in a side photo.
- **Nothing may float.** Assert that each lug, notch and pin overlaps the part it sits on, and check no added detail
  lands on top of another (a pin head on a sight dot, a forend running into the barrel collar). A part added on one
  side (a swivel ring) must not peek past the outline in the other side's view unless the photo shows it there.
- A mark painted on a UV island that both sides share shows on both. Make a one-sided mark a small piece of geometry.
- Wikimedia Commons answers bulk downloads with HTTP 429: ask for its thumbnail sizes, pause between files, and wait
  when it refuses.
- **Each gun in a reference photo has its own scale.** Two rifles side by side in one picture differed by 6% (0.523 and
  0.494 mm per pixel): measure and anchor each one on the same feature (the magazine well's front lip). A part traced at
  the other gun's scale comes out 5% wrong and reads as "proportions look off".
- **Real length against Rockstar's.** Vanilla rifles all end the butt at x -0.33 to -0.34 (`NM_Butt_Marker`): they
  squeeze long stocks. Trace at true length, keep one scale factor for the part behind the receiver, and say that the
  butt will sink into an aiming ped's shoulder until it is judged in game.
- **The magazine is seen on its own during a reload.** Find loose-magazine photos and model what the well hides: the
  neck, feed lips, the top round, catch lugs and floor plate, and cut a cavity in the well.
- **Offset rounding folds concave corners.** A `round_extrude` radius bigger than the outline's small features (a grip's
  neck or bottom ledge) leaves flaps: lower the radius, or bury that corner inside the neighbouring part.
- After a geometry change look at a clay render first (no textures, about a minute) before the ten-minute paint.
- **Pistol grips are thicker than the stock.** Scale the extruded stock's width up round the grip (quill-rifle: 16%,
  fading out) and move the pins out with it.
- **Laminated wood:** light and dark ply bands only where the surface turns (the rounded rims), running parallel to every
  outline; flat sides are one veneer. Any per-ply term that also reaches the flat side breaks into a seam where the width
  changes. A red dye line where the rim starts to round reads very well.
- **A thin raised plate with a small bevel draws a white line** along its whole edge under hard light. If the plate adds
  under a millimetre, make it an engraved seam instead.
- **Painted lettering:** blend the grey by coverage, but switch the palette column hard (at half coverage). A blended
  column passes through whatever columns lie between (bare metal, rubber) and shows as pale 4x4 blocks round each letter.
- **"Things look wavy"** is aliasing: paint at twice the atlas size and average down (grey, spec, colour and normal by
  mean over painted texels; the palette column by mean only when its values are within a few columns, else the majority
  side). Also smooth the baked AO (a gaussian about 1.4 texels): shade baked in 2x2 blocks prints slanted contact
  shadows as teeth. Keep edge wear narrow; a wide noisy band reads as a ragged edge.
- Ground-splash dirt that suits a whole rifle reads as leopard print on a magazine: about a third of the strength there.

### Texture layers that turn a clean model into a used gun

Paint per texel from the mesh (position, normal, part id), then stack these on the material recipes:

- **Wear and grime from the real edges.** When rasterising, also save points sampled along every edge sharper than about
  20 degrees, split into convex and concave. A texel's distance to the nearest (a KD-tree) gives bare metal on outside
  corners and grime in inside ones. Keep the wear band about 1 mm and gate it with a slow noise (under 100 cycles per
  metre) so it comes in stretches. A wide band, or a bare/not-bare switch dithered at texel size, looks like peeling
  paint. At 2,200 px/m that band is only two texels, so ramp towards bare metal part way (about 65%) rather than
  switching to it: hard chips show as square blocks.
- **Palette shader and wear:** to show bare steel in every tint, move the worn texel's diffuse alpha to a "bare metal"
  palette column. Stain patches in wood and painted markings are extra columns the same way.
- **Palette column order matters.** Mipmaps average the diffuse alpha, so where two materials meet (or wear sits on
  metal) distant texels land on the columns **between** them. Put materials that touch in neighbouring columns (wood
  stain, wood, painted metal, steel, bare metal) and fill the palette as linear ramps between column centres, not hard
  blocks: the average is then a mix of the two, not a third material's colour. A ramp also lets a stain blend. When you
  write the mips yourself, resize alpha with nearest (and apart from RGB: an RGBA resize premultiplies by it). This is
  reasoning from how mips work, previewed with the compressed texture; not checked in game.
- **Preview from the file you ship.** Render the preview from the written compressed DDS, not from the arrays in memory:
  block compression and alpha-to-column rounding errors only show there.
- **Stamped and painted marks** go into the normal and diffuse maps, not into geometry: panel grooves, pressed recesses,
  pin collars, screwdriver slots, witness holes, lettering. Define each in main-frame metres plus a part name and a
  side, so it survives an atlas repack; draw lettering as a supersampled, blurred mask; mirror it on the left side. All
  markings invented: no maker names, real model names or national symbols.
- **Surface grain scales** (cycles per metre of the noise, and depth): hammer paint about 1350 and under 0.04 mm,
  moulded stipple about 1250 and under 0.08 mm. Coarser or deeper reads as rock or asphalt.
- Mottling (three noise scales, around 15 percent) and a fine speckle in the spec map: no real surface is one tone.
- **Use CC0 photo scans, not noise, for grain, scratches and grime** (Poly Haven, ambientCG; record each in a
  `SOURCES.md`). Sample them per texel by planar projection, prefiltered to the atlas density. Turn scratch scans off
  level: dead level lines a texel wide render as dashes.
- **Dirt needs its own colour.** Darkening black metal cannot be seen. Give the palette an earth column (the same in
  every tint) and put it between wood and dark metal: soft dirt then ramps through natural colours on both. On plastic
  and rubber, which are not its neighbours, switch texels to it hard, as a fine speckle.

### Field-worn (what reads as used, on quill-rifle)

- Edges: a broken line of bare steel about 1.5 mm, inside a fainter thinned band about 6 mm. Raised ribs wear first.
- Where it is handled, smooth polished patches (grip, magwell, magazine, levers, caps); on wood, varnish gone to grey
  brown at heel, toe, cheek and belly, and dark oil on the grip.
- Story marks: the arc a safety lever scratches between safe and fire, short strokes where a magazine scrapes into
  the well, powder soot at the muzzle and behind the ejection port, earth packed into corners, stamps and pin gaps,
  mud on whatever touches the ground.
- Small raised and cut details in the height map: flush pins with a gap round them, spot welds, ringed proof stamps,
  part numbers. They cost no triangles.
- **Noise narrower than 3 or 4 texels shows as square blocks** (it is not the compressor: check the error first).
  Broad dirt patches read as camouflage: away from corners keep dirt grainy and thin. Knocks in wood made from plain
  thresholded noise look like water drops: stretch them along the grain and keep them to edges and the underside.

### Normal maps

- **GTA reads DirectX normal maps: green points DOWN.** Blender and most bake code write it up, so every groove
  lights like a ridge in game, and the Blender preview looks fine. Sollumz inverts green to preview; four of five
  vanilla weapon maps only add up as a height field with green down. `scripts/normal_green.py map.dds` tells which
  way any map was made. Write green down and invert it again in your own preview.
- **Rounded edges without a high-poly bake** (`scripts/normals.py`, self-checking): save the two face normals at every
  sharp edge point (spacing 0.2 mm) and the UV directions per texel, then tilt texels within about 1 mm of an edge
  towards the half-way normal, part by part. Add the height-field detail on top. This did more for realism than any
  painted layer.
- Measure it: a map where only a few percent of texels tilt more than 10 degrees is flat, whatever it looks like.

### The 1024 atlas (measured on quill-rifle, `blender/uvs.py`)

- One island per part and facing direction, packed by the **real outline** (bitmask packer, 90 degree turns), mirrored
  halves sharing one island (not parts with one-sided lettering).
- Leave out what cannot be seen. Test visibility with rays long enough to clear the gun (0.6 m): a 2 cm test calls the
  inside of a suppressor visible and it takes atlas space.
- **Surfaces lying one behind another in one projection need separate islands**, and the rasteriser needs a depth test
  (outermost wins, shared parts always painted from one side). Without this, 10% of the visible rifle showed another
  surface's paint: blotches that read as bad art but were a bug.
- **Check it in the build:** sample points on the visible triangles, read the position the texel was painted for, fail
  above 2% mismatch. Nothing like this shows on a whole-gun render.
- **Compress with `scripts/bc.py`**, not Pillow: Pillow's DXT encoder was off by up to 39 grey levels and 21 in alpha.
- Result: 2,100 px/m on a one-piece rifle at 1024, 2,900 once the stock became its own component with its own atlas.
  Vanilla rifles measure 2,600 to 2,900 px/m.
- Cast AO with your own rays from the texel positions (no Cycles bake: mirrored and packed-over faces fight).
- **Judge by crops.** Render one area close up, before and after, and compare numbers against vanilla. Whole-gun renders
  hid all of the above.

### What Rockstar spends (measured: Mk2 sniper and carbine, weapdump)

| | value |
|---|---|
| `_hi.ydr` triangles | Mk2 rifles 7,900 to 11,100; sniper rifle 6,200 to 9,200; assault rifle 4,200 to 5,100 |
| fully kitted Mk2 carbine | 15,300 (body 11,100 + scope 2,050 + suppressor 660 + light 760 + mag 450 + grip 230) |
| diffuse / normal | 1024, DXT5 / DXT1. Original rifles also ship a `name+hi.ytd` at **2048** (assault) / 2048x1024 (sniper) |
| spec | 512 (heavy sniper mk2 1024) |
| second layer `_l1` / `_l1_n` / `_l1_s` and `_decal*` | 128 to 512 |

**GTA V Enhanced ships the same art** (checked Dec 2026: ydr triangle counts, ytd sizes and DXT formats, shader names
all match Legacy; no BC7, no remodel). Only the lighting changed (ray-traced shadows, AO, reflections, GI). Untested in
game, so treat as open: whether held weapons are in the ray-traced scene at all; baked AO plus ray-traced AO possibly
darkening crevices twice; grooves that exist only in the normal map not casting ray-traced shadows; cutout netting.
Test RT off vs on next to a vanilla Mk2. `+hi.ytd` for an add-on weapon is also untried.

**Limits that are not the game's:** 25k triangles and the 1024 cap are the user's. No published hard triangle or
texture-size cap for a weapon. What bites: FiveM warns per streamed file above 16 MiB (a 4096 DXT5 with mips is
21 MiB, a 2048 is 5.3, a 1024 is 1.3); Enhanced takes at most 128 geometries a file; Sollumz splits a geometry at
65,535 vertices. Sources: docs.sollumz.org "Asset conversion for GTAV Enhanced", fivemdocs.com/reference/limits.

Their detail is in the **normal map** (stamped panel lines, screws, rails, grip patterns) and a mottled diffuse and spec,
not in resolution. A flat normal map with even noise reads as plastic at any size. Names have no underscore before mk2:
`weapdump <out> ydr w_sr_marksmanriflemk2_hi`, `weapdump <out> ytd w_sr_marksmanriflemk2`.

### Triangle budget

- Agree one number for the **gun as carried** (body + scope + biggest magazine + biggest barrel, `_hi`) and make the
  build fail above it, or each detail pass creeps past it. quill-rifle: 25,000 (above Rockstar's, the user's choice);
  24.2k after three detail passes; raised to 26,000 when the light slot was added. A new part in a slot costs only what
  it adds over the biggest part already in that slot, so give each slot a ceiling and make the build print the biggest
  per slot (quill-rifle, hi tris: stock 5,098, handguard 896, barrel 2,764, magazine 2,384, scope 6,057).
- Spend it on the outline (round stock, handguard and tube edges, scope turrets), not on repeated small parts: a pressed
  magazine rib is a truncated prism with a sharp edge, far cheaper than a bevelled box and it reads the same.
- **Check once under one hard light** as well as the softboxes. The game is nearer to a single sun: detail that only the
  studio shows is not there, and very dark "black metal" goes to a silhouette.

## The weapon model (measured on vanilla)

- A weapon is a **`.ydr`** (NOT a yft): one skinned model, HIGH LOD only, flags H/M/L/VL = 1/0/0/0 (or 5), lodDist 9998.
  `w_name.ydr` (assault rifle 1.7k tris) and `w_name_hi.ydr` (5.1k, used in first person). Magazines `w_name_mag1.ydr`
  are 5-18 KB. Archetype lodDist 50 in `weaponarchetypes.meta`.
- Frame: **+X forward (muzzle), +Z up**, Y thin. Assault rifle bbox x -0.34..0.548, z -0.079..0.099, bore z 0.0414.
- Skeleton, exact names (the tag of each bone is the PJW hash of the UPPER-case name `% 0xFE8F + 0x170`, root tag 0;
  Sollumz computes it, and the clip tracks find bones by that tag):
  `Gun_Root` > `Gun_GripR` > `Gun_Main_Bone` > `Gun_Trigger_Pr`, `Gun_Cock1`, `Gun_Safety`, `Gun_VFX_Eject`, `Gun_Muzzle`,
  `WAPClip`, `WAPSupp`, `WAPFlshLasr`, `WAPGrip`, `WAPCover`, `WAPScop`, `NM_Butt_Marker`; `Gun_GripL` is a child of
  `Gun_Root`. `Gun_GripR` has a 97 degree rotation and `Gun_Main_Bone` the inverse, so `Gun_Main_Bone` is the origin of
  the model frame and its children's local translations are model-frame metres. Root, GripR and Main_Bone carry the
  extra `Unk0` flag; every bone has RotX/Y/Z + TransX/Y/Z. Component drawables carry one bone: `AAPClip`, `AAPScop`,
  `AAPSupp` (+ `Gun_SuMuzzle`).
- **Bone positions must equal the vanilla ones.** The stock clips (`w_fire`, `w_reload_aim` in
  `weapons@rifle@hi@assault_rifle(.ycd/_str)`) hold an absolute StaticVector3 / QuantizeFloat translation track for
  every weapon bone (rotation tracks too), so the game overwrites whatever rest position your skeleton has:
  magazine, scope and skinned parts jump the moment a clip plays. Assault rifle values (local to `Gun_Main_Bone`):
  Trigger (-0.0107, 0, 0.0166), Cock1 (0.0838, -0.0169, 0.0671, x animates to -0.051 while firing and racks on reload),
  Safety (-0.0367, -0.0157, 0.049), VFX_Eject (0.1057, 0.001, 0.0708), Muzzle (0.5478, 0, 0.0414), WAPClip (0.1137, 0,
  0.0218), WAPSupp (0.5382, 0, 0.0415), WAPFlshLasr / WAPCover (0.2958, -0.0179, 0.0437), WAPGrip and `Gun_GripL`
  (0.2382, 0.0004, 0.0095), WAPScop (0.246, 0.0004, 0.0889), NM_Butt_Marker (-0.3361, 0, 0.025).
  Do not move the bones to fit your model: **put the bones at those values and shift your component meshes inside their
  drawables** by (where the part belongs on your body) - (the bone), and shift their collision boxes the same. Rotation
  tracks are static vanilla values too; the trigger track turns `Gun_Trigger_Pr` about 39 degrees, so a long trigger
  skinned to it swings visibly: weight it to `Gun_Main_Bone` if the blade is not short and close to the pivot.
  (`quill-rifle/blender/spec.py` has `BONES`, `VISUAL` and `SHIFT`.)
- Different bone names escape the clips: a bone the clips do not know stays at its rest position, but the game looks up
  `Gun_*` / `WAP*` names itself (attach points name their bone in weaponcomponents.meta, so attach bones could be renamed;
  not tested).
- Shader `weapon_normal_spec_detail_palette` (hash_5FF02C23): DiffuseSampler, DetailSampler (`env_smooth_concrete2`, not
  embedded), DiffuseExtraSampler, BumpSampler, SpecSampler, TextureSamplerDiffPal. Params: detailSettings 0,0,10,10,
  bumpiness 1, specular2Factor 20, specularFalloffMult 60, specularFresnel 0.75, specularIntensityMult 1. Needs a UV set
  named `UVMap 0` and a colour attribute `Color 1`. Components use `normal_spec.sps`.
- **Palette**: colour = palette[row = tint index][column = diffuse ALPHA]; the diffuse RGB is a grey detail map that
  multiplies it. `<name>_dpal` is 128x32 A8R8G8B8, one row per tint (`SetPedWeaponTintIndex`). Normal DXT1, spec DXT1
  (R=G=B, bright = shiny), diffuse DXT5; 1024 at most. Textures live in the ytd (set `embedded = False` on the
  Sollumz texture, add them to `scene.sz_txds`), one ytd per drawable family: `w_name` serves `_hi` too.
- **Collision**: a bound composite of 4-5 boxes (`METAL_HOLLOW_SMALL`, `PLASTIC`) on the armature, flags like vanilla.
- Weapon LOD / hi pairs share one texture dictionary: keep the UV layout a pure function of position (triplanar
  atlas) or bake the hi and base meshes to the same atlas.
- Every vertex group must be a bone of that drawable's skeleton (a component has ONE). Sollumz only warns ("unknown
  vertex groups") and exports anyway: assert it in the build.

### Attachments beyond the first set (quill-rifle, `blender/attach.py`)

- One registry table (key, family file, slot group, atlas size, tinted shader, muzzle) feeds every consumer: the
  drawable list, bones, AO, textures, export, metas, the client's `/quill` words and the text labels. A family file
  or builder that is missing is skipped, so a half-written set still builds; `attach.available()` reads the source so
  plain Python (metas, build script) needs no Blender. Name a module clash early: `genmeta.py` already had a function
  called `attach`.
- **Lens and reticle parts** keep out of the atlas: they carry their own UV layer and a `kind` ("lens" glass, "emit"
  lit reticle / bulb). Join the atlas parts first (rasterise, AO, edge points on those only), then join the special
  parts and tag each face's material index from a face attribute (join order is not your list order). In the export,
  read the face indices BEFORE `me.materials.clear()` and set them again after: clearing the slots zeroes them.
  Vanilla's own: lens `weapon_normal_spec_alpha` (specularFalloffMult 40, fresnel 0.6, tiny RGBA + flat normal + gloss
  maps), reticle `weapon_emissivestrong_alpha` (one DiffuseSampler, emissiveMultiplier 16, texel about 198,77,0,255).
  A 16 x 16 DXT texture is enough for a flat colour. Check by re-importing the exported ydr with Sollumz
  (`bpy.ops.sollumz.import_assets`) and listing each material's shader and face count.
- Flashlight: clone `COMPONENT_AT_AR_FLSH` (CWeaponComponentFlashLightInfo; bones AAPFlsh, Gun_FLMuzzle, Bulb_Off,
  Bulb_On; shaders `default` for the bulb, `normal_spec`). Camouflage netting is solid cloth skin painted with the
  three camo palette slots, not see-through mesh.
- Unused vanilla attach bones to hang more parts on: `WAPCover` (identity rotation, same spot as `WAPFlshLasr`),
  `WAPFlshLasr`, `gun_root`. Never tried in game; `gun_gripr` is a rotated hand bone, do not use it.

## Metas

All four are cloned from the vanilla entries (`WEAPON_ASSAULTRIFLE`) with every changing value edited; data_files in
fxmanifest: `WEAPONINFO_FILE`, `WEAPONCOMPONENTSINFO_FILE`, `WEAPON_METADATA_FILE` (archetypes),
`WEAPON_ANIMATIONS_FILE`, plus `AUDIO_GAMEDATA`, `AUDIO_SOUNDDATA`, `AUDIO_WAVEPACK` for sound.

- `weapons.meta` (CWeaponInfo): `Name` `WEAPON_X`, `Model` `W_X`, `Audio` `AUDIO_ITEM_X`, `Slot`, `WheelSlot`
  (`WHEEL_SNIPER` ...), clip size, damage, `TimeBetweenShots`, range, flags (`Automatic`, `Silenced`, ...), `FlashFx`,
  attach points (`AttachBone` `WAPClip` / `WAPScop`, one `Components` item per mod; default one flagged), `Tints`.
  Text keys `WT_X`, `WCT_*`, `WCD_*` go in `AddTextEntry` (client.lua).
- `weaponcomponents.meta`: one info per component (`COMPONENT_X_CLIP_01`, `_SCOPE`), model, `AttachBone`, class
  (`CWeaponComponentClipInfo`, `CWeaponComponentScopeInfo`).
- `weaponarchetypes.meta`: `CWeaponModelInfo__InitData` with `modelName`, `txdName`, `ptfxAssetName` null, `lodDist` 50.
- `weaponanimations.meta`: one `Item` per weapon clipset family, each cloned from `WEAPON_ASSAULTRIFLE` under your key.
  Found sets: Ballistic, Default, MP_F_Freemode, FirstPerson, FirstPersonAiming, FirstPersonRNG, FirstPersonScope, Fat,
  SuperFat, Female, GangFemale. Reusing the clips means the weapon **stands, aims, fires, reloads and crouches like the
  donor rifle**; its weapon-bone clips are the ones whose tracks matter above.
- `tools/genmeta.py` in quill-rifle writes all four from a local dump, so nothing from Rockstar's files is pasted by hand.

- **Barrel lengths.** The Mk II barrels are plain `CWeaponComponentInfo` entries (`AttachBone` `AAPBarrel`): the muzzle
  does not move. When the length changes, clone the suppressor instead (`COMPONENT_AT_AR_SUPP`,
  `CWeaponComponentSuppressorInfo`): its drawable has `AAPSupp` plus a child bone `Gun_SuMuzzle` (tag 19851, turned
  180 degrees about X) at the tip, and `<MuzzleBone>Gun_SuMuzzle</MuzzleBone>` puts the flash there. quill-rifle hangs
  three lengths on `WAPSupp`, one flagged default. Add `ApplyWeaponTint` true and the palette shader if the tint should
  colour the part.
- **Swappable stock / two weapons from one platform.** The stock is a component on the weapon's `WAPGrip` bone (vanilla
  name, unused on a rifle without a foregrip), modelled in the main frame and shifted by minus the bone. Entry: clone
  `COMPONENT_AT_AR_AFGRIP` (a plain `CWeaponComponentInfo`, `AAPGrip`), set `AccuracyModifier type="NULL"`, add
  `ApplyWeaponTint`. A second weapon is a second `CWeaponInfo` (same `Model`), its own `weaponanimations` key, every
  component listed on both and only the defaults different. Give each weapon its own `Slot` and add it to
  `SlotNavigateOrder` / `SlotBestOrder`: a vanilla slot name means giving yours takes that vanilla weapon away.
  AO: bake the body without a stock (the other one leaves that surface open) and each stock against the body.
  None of this has been checked in game.
- **A swappable handguard** is the same kind of part on `WAPFlshLasr` (drawable root bone `AAPFlsh`, the flashlight's
  attach point, unused on a rifle without a light): same generic `CWeaponComponentInfo` entry with `AttachBone` changed.
  Keep what shows through its cut-outs but belongs to the gun (the barrel) in the body. Not checked in game.
- `kit.join` with one object after a boolean fails on a `None` in `view_layer.objects`: call `view_layer.update()` first.
- **Component pool.** Each component takes a slot of the client's `CWeaponComponentInfo` pool, and a server with many
  add-on weapons is near the cap: the join crashes with `Pool Full, Size == 470` (pool hash `0xBAE33CCF`). Fix in
  server.cfg: `increase_pool_size "CWeaponComponentInfo" 2048` (restart the server).
- data_file order used: components, archetypes, animations, then weapon info.
- An empty `<Fallback />` in the vanilla Default anim set must stay empty: a generator that printed `None` into it is
  one suspect for a join crash (not confirmed).

## Audio chain (measured)

`AUDIO_ITEM_X` (dat151 `ItemAudioSettings`: category `player` -> player settings, an npc category hash and a fallback ->
npc settings) -> `WeaponSettings` cloned from `w_rfl_assault_player` / `_npc` with `FireSound`, `SuppressedFireSound`,
`AutoSound` replaced -> a `RetriggeredOverlappedSound` (delay = fire interval) -> `MultitrackSound` -> `RandomizedSound`
-> `SimpleSound`s in a wave container `dlc_x/x.awc` named in the dat54 `ContainerPaths` (`DLC_X\x`). Reload, rattle,
pickup and impact keep vanilla sounds. Version 67865932 for dat151 and dat54. CodeWalker's `XmlRel` / `XmlAwc` build the
files from XML (`tools/audiobuild` in quill-rifle; read the built rel back to prove it). Wave: mono PCM16 44.1 kHz
synthesised with numpy (gas puff, thump, action clacks, room tail, 4 variations).

## Packaging

```
quill_rifle/  fxmanifest.lua  client.lua (labels + test command)  meta/*.meta
              stream/ (legacy GTA V gen8)  stream_enhanced/ (GTA V Enhanced gen9)  sfx/dlc_x/x.awc  audio/*.rel
```

A streamed `ydr` / `ytd` needs a full game quit + rejoin, not a resource restart. Escrow error 1007 in boot logs is
normal and unrelated. Keep each file under 16 MiB.

## Symptom table

| Symptom | Likely cause |
|---|---|
| mag / scope / lever jumps when you fire or reload | bone rest position differs from the vanilla clip track: use the vanilla values and shift the mesh |
| weapon is not in the game at all | missing `WEAPONINFO_FILE`, name != `Model` / archetype, or ydr not streamed (needs rejoin) |
| white / grey model, no tint | palette ytd missing, diffuse alpha not set, `Color 1` / `UVMap 0` missing |
| model sideways or huge | frame: +X forward, +Z up, metres |
| left hand floats | `Gun_GripL` / `WAPGrip` moved, or `LeftHandIkOffset` not tuned |
| no shot sound / vanilla sound | `Audio` hash mismatch, awc container path, wavepack data_file |
| edges, lettering or slanted shadows look wavy | no supersampling; AO baked in blocks (see "Making it look real") |
| a ydr 3 MiB big | textures embedded: `embedded = False` and ship a ytd |
| join crash, `Pool Full, Size == 470` | component pool: `increase_pool_size "CWeaponComponentInfo" 2048` |
| join crash "Oh no, we crashed" with data files on, fine without them | bad weapon meta: switch the `data_file` lines off one at a time |

## Pistols (measured on vanilla, Dec 2026, not built yet)

- Template for a modern pistol: **Pistol Mk2** (`w_pi_pistolmk2`, 14 bones, 4,964 tris `_hi`; Pistol .50 4,462, XM3 4,525,
  Combat 2,299). Bones in `Gun_Root` axes (`Gun_Main_Bone` cancels the grip rotation): `Gun_Cock1` (the slide) -0.018, 0, 0.034;
  `Gun_Hammer` -0.082, 0, 0.025; `Gun_Trigger_Pr` -0.013, 0, 0.009; `Gun_Muzzle` 0.1215, 0, 0.0423; `WAPClip` -0.054, 0, 0.023;
  `WAPFlshLasr` 0.068, 0, 0.011; `WAPSupp` 0.111, 0, 0.042; `WAPScop` 0.026, 0, 0.0605; `WAPScop_2` (child of the slide) the same
  place. No `WAPGrip` / `WAPCover` on pistols. Hand bone `Gun_GripR` -0.118, -0.016, -0.048.
- Clips: `weapons@pistol@pistol` has only `w_fire` (12 frames): `Gun_Cock1` x goes from -0.0184 to -0.0782 (6 cm back) and returns;
  every other bone is static. Reload (`weapons@pistol@pistol_str`, 225 frames) animates `WAPClip` and `Gun_Cock1`; hammer static.
- Mk2 attach points: clip (6 clips), `WAPScop` (`COMPONENT_AT_PI_RAIL`), `WAPFlshLasr` (flashlight), `WAPSupp` (suppressor, comp),
  `WAPScop_2` (slide camo, rides on the slide), `gun_root` (body camo). Components are tiny: mags 66-98 tris with 256x512 textures,
  suppressor 144, comp 312, light 450, rail 1,225-2,146. Stats template: clip 12 (16), damage 32, time between shots 0.37, clipset
  `weapons@pistol@pistol`, audio `AUDIO_ITEM_PISTOL_MK2`. Textures: 1024 diffuse / normal / spec, palette 128x32.
- A pistol whose top rail does not move (fixed sights, sides of the slide reciprocate): skin the rail and sights to `Gun_Main_Bone`
  and only the side plates to `Gun_Cock1`; the plates must stay solid at 6 cm back.

## Not verified yet (update after the in-game test)

Nothing here has passed an in-game test. The last attempt crashed on join (access violation, data files on; fine with
streamed files only) and the fix has not been tried. Hold, fire and reload animations, the component attach positions,
the barrels, tints, sound, left-hand IK, first-person offsets, scope FOV and the attach-bone rename idea are all unchecked.
