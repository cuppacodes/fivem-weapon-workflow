# Modelling and texturing a FiveM weapon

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
  longer on purpose; the fitted scale should come out at the expected photo scale,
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
- **A side overlay proves only the side outline.** A forend with a grooved, swelled underside can look like a slab when traced in profile.
  When one part "isn't right", find it sold alone (airsoft spare handguards and grips are photographed off the gun),
  render yours alone at the same angle beside it, trace both end outlines, sketch the cross-section, and show the user
  the differences **before** building. Those photos are for looking only.
- **Fix which way up a lone part is from the real gun, before measuring it.** Shops shoot parts in any orientation.
  A camera fit can converge either way up. Find one feature of the part on a photo of the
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
- **Pistol grips are thicker than the stock.** Scale the extruded stock's width up round the grip and taper the change into the stock and move the pins out with it.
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

## Texture layers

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

## Field wear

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

## Atlas packing

- One island per part and facing direction, packed by the **real outline** (bitmask packer, 90 degree turns), mirrored
  halves sharing one island (not parts with one-sided lettering).
- Leave out what cannot be seen. Test visibility with rays long enough to clear the gun (0.6 m): a 2 cm test calls the
  inside of a suppressor visible and it takes atlas space.
- **Surfaces lying one behind another in one projection need separate islands**, and the rasteriser needs a depth test
  (outermost wins, shared parts always painted from one side). Without this, 10% of the visible rifle showed another
  surface's paint: blotches that read as bad art but were a bug.
- **Check it in the build:** sample points on the visible triangles, read the position the texel was painted for, fail
  above 2% mismatch. Nothing like this shows on a whole-gun render.
- **Compress with [bc.py](../scripts/bc.py)**, not Pillow: Pillow's DXT encoder was off by up to 39 grey levels and 21 in alpha.
- Result: 2,100 px/m on a one-piece rifle at 1024, 2,900 once the stock became its own component with its own atlas.
  Vanilla rifles measure 2,600 to 2,900 px/m.
- Cast AO with your own rays from the texel positions (no Cycles bake: mirrored and packed-over faces fight).
- **Judge by crops.** Render one area close up, before and after, and compare numbers against vanilla. Whole-gun renders
  hid all of the above.
