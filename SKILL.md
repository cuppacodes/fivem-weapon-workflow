---
name: fivem-weapon-workflow
description: Build or fix add-on weapons for FiveM / GTA V Enhanced the way Rockstar builds theirs - a skinned .ydr on the game's weapon skeleton, bones at the positions the vanilla clips write, palette tints, separate magazine / scope / barrel / stock components, patterned skins, box collision, the four weapon metas, the audio chain (dat151 / dat54 / awc) and packaging. Includes CodeWalker tools that dump any vanilla weapon (ydr, ytd, ycd clips, metas, audio) to check against, texture and normal map notes, a legal checklist for a real-gun-inspired weapon and a symptom table. Use when making or fixing a FiveM weapon (model, textures, tints, attachments, camo, sound, reload / fire animations, weapon metas, weapon wheel, ammo, component pool crash) or when unsure how Rockstar does something on their guns; dump vanilla instead of guessing.
---

# FiveM weapon workflow

Settle weapon conventions against Rockstar's own guns, not forum lore. The facts below were measured from vanilla
assault rifle dumps (`w_ar_assaultrifle`, its mags, its clip dictionaries, its metas and audio) with the bundled
`weapdump` tool. Anything marked "not checked in game" comes from files and Blender only.

**Rockstar's way is the default.** Before inventing a structure, dump the vanilla weapon of the same kind and copy it;
deviate only for a measured reason. **Test in game once, when the weapon already looks right in a textured preview**:
early in-game tests of a grey box are wasted restarts.

Companion skills: `blender` (Blender 5 + Sollumz facts), `fivem-prop-workflow` (mapscan, ydr/ytd/ytyp basics, Alchemist),
`fivem-vehicle-workflow` (same "check vanilla" method, audio file formats), `fivem-local-harness` (drive the game for the
one test), `repo-licensing` (before publishing), and `stop-check` (exit gate).
For reusable custom parts, use the `asset-library` skill (if installed).

**Texture sizes: game defaults.** Use the size vanilla uses for the same kind of asset (check a vanilla one first); no cap of our own.

**Modular by default: players must be able to make the gun theirs.** Ship swappable parts
(each kind the gun naturally has: magazine, barrel or muzzle, stock, handguard or grip, optic) and skins (the 8 palette
tints at least, plus patterned skins). Plan them at the design step so the model is split at those joints. A patterned
skin the way the game does it: a `CWeaponComponentVariantModelInfo` on the `gun_root` attach point (`CreateObject`
false, `Model` = the re-textured weapon model, `ExtraComponents` swapping each part's model), as
`COMPONENT_ASSAULTRIFLE_VARMOD_LUXE` does (drop its `TintIndexOverride` so the tint stays the player's).
The following skin recipe is **unverified in game**:
- Paint patterns into the palette column (diffuse alpha), not into colour: three camouflage columns, their colours per
  tint row, so every pattern comes in every tint and the mesh, normal and spec maps stay as they are.
- Apply after wear: move only texels still at their part's own column (within half a column; a column and a half down
  for wood and its stain), so bare metal, dirt and stamped marks show through. Compute the pattern from the position on
  the gun so it runs across parts.
- Export the same blend again per skin as `<model>_<skin>` (+ `_hi`) with its own texture set. Each skin adds every
  painted model's textures again: two skins over 8 models took one resource from 28 to 65 MB (both generations).
- A skin can swap at most 7 parts, so choose which ones it covers. Extra attachments and optics stay as issued and share
  one texture dictionary across all skins.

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
   Check the look ([modelling and texture notes](references/model-and-texture.md)) before anything else: a preview that reads as a toy is not ready.
5. **Export** with Sollumz (2.9.1 checked): it writes GEN8 (`stream/`) and GEN9 (`stream_enhanced/`) natively, no Alchemist.
6. **Metas**: clone the vanilla entries and change values; **animations**: reuse the vanilla clip sets (below).
7. **Audio**: ItemAudioSettings -> WeaponSettings -> sounds -> awc (below).
8. **Verify and hand back.** Install with the [FiveM harness](../fivem-local-harness/SKILL.md) and cold-join.
   Record the checks and screenshot paths. Rerun affected checks after any fix. Remove test resources and quit the
   game. Run `review-gate` (if installed) and `stop-check` (if installed). Send the gate results
   and render paths to the reviewer named by AGENTS.md.

## Publishing

Publish only when requested. Run `repo-licensing` and follow the requested PR workflow (`file-pr`, if installed)
for the repo, README previews and release zip.

## Tools (scripts/)

Build the dumper once (a local CodeWalker clone is needed: it has no licence, never commit a copy):

```
dotnet build scripts/weapdump -c Release -p:CodeWalkerDir=<CodeWalker clone>      # .NET 8 SDK
GTA5_DIR=<GTA V folder, legacy or Enhanced> weapdump.exe <outdir> meta|list|ydr|yft|ydd|ytd|ycd|rel|awc|file ...
```

- `weapdump <out> meta` dumps the weapon metas; `list <pattern>` finds archives; `ydr w_ar_assaultrifle`, `ytd`, `ycd
  weapons@rifle@hi@assault_rifle`, `rel` (audio dat files), `awc` (sound banks) dump to XML. `file <path>...` (no type word; the extension decides)
  reads back a **local** gen8 file (gen9 does not load): use it on your own export to prove the bones, shader and
  textures are what you meant.
- `scripts/weapinfo.py file.ydr.xml [--bones] [--params]` summarises a ydr dump (bbox, shader and textures, bones with
  tags and flags, tris, collision).
- `scripts/ycdtracks.py file.ycd.xml` lists, per clip, which weapon bones get a translation track and its values.
- `scripts/joaat.py name` hashes a name (CodeWalker prints `hash_XXXXXXXX`); `scripts/metaget.py glob needle` greps a dump.
- The texture scripts need `numpy`, `scipy` and `Pillow` in the Python that runs them.
- Dumps are Rockstar's data: keep them in a local folder that no repo contains.

## Modelling and textures

Open the [modelling and texture reference](references/model-and-texture.md) for shape checks, wear and atlas packing.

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

**Streaming and export limits.** FiveM warns per streamed file above 16 MiB. A 4096 DXT5 with mips is
21 MiB, a 2048 is 5.3 MiB and a 1024 is 1.3 MiB. See the [shared Sollumz reference](../blender/references/gta5-sollumz.md)
for the observed Enhanced limit of 127 geometries per drawable model. Sollumz splits a geometry at 65,535 vertices.

Their detail is in the **normal map** (stamped panel lines, screws, rails, grip patterns) and a mottled diffuse and spec,
not in resolution. A flat normal map with even noise reads as plastic at any size. Names have no underscore before mk2:
`weapdump <out> ydr w_sr_marksmanriflemk2_hi`, `weapdump <out> ytd w_sr_marksmanriflemk2`.

### Triangle budget

- Agree one number for the **gun as carried** (body + scope + biggest magazine + biggest barrel, `_hi`) and make the
  build fail above it. For example, one build agreed on 25,000 triangles and raised the budget to 26,000 when it
  added a light slot. A new part costs what it adds over the biggest part already in its slot. Give each slot a
  ceiling and make the build print its highest count.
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
  Keep the vanilla bone positions and the mesh and collision offsets in the project build spec.
- Different bone names escape the clips: a bone the clips do not know stays at its rest position, but the game looks up
  `Gun_*` / `WAP*` names itself (attach points name their bone in weaponcomponents.meta, so attach bones could be renamed;
  not tested).
- Shader `weapon_normal_spec_detail_palette` (hash_5FF02C23): DiffuseSampler, DetailSampler (`env_smooth_concrete2`, not
  embedded), DiffuseExtraSampler, BumpSampler, SpecSampler, TextureSamplerDiffPal. Params: detailSettings 0,0,10,10,
  bumpiness 1, specular2Factor 20, specularFalloffMult 60, specularFresnel 0.75, specularIntensityMult 1. Needs a UV set
  named `UVMap 0` and a colour attribute `Color 1`. Components use `normal_spec.sps`.
- **Palette**: colour = palette[row = tint index][column = diffuse ALPHA]; the diffuse RGB is a grey detail map that
  multiplies it. `<name>_dpal` is 128x32 A8R8G8B8, one row per tint (`SetPedWeaponTintIndex`). Normal DXT1, spec DXT1
  (R=G=B, bright = shiny), diffuse DXT5; vanilla sizes. Textures live in the ytd (set `embedded = False` on the
  Sollumz texture, add them to `scene.sz_txds`), one ytd per drawable family: `w_name` serves `_hi` too.
- **Collision**: a bound composite of 4-5 boxes (`METAL_HOLLOW_SMALL`, `PLASTIC`) on the armature, flags like vanilla.
- Weapon LOD / hi pairs share one texture dictionary: keep the UV layout a pure function of position (triplanar
  atlas) or bake the hi and base meshes to the same atlas.
- Every vertex group must be a bone of that drawable's skeleton (a component has ONE). Sollumz only warns ("unknown
  vertex groups") and exports anyway: assert it in the build.

### Attachments beyond the first set

- One registry table (key, family file, slot group, atlas size, tinted shader, muzzle) feeds every consumer: the
  drawable list, bones, AO, textures, export, metas, client commands and labels. Skip an unfinished family if its
  file or builder is missing. Keep registry reads available in plain Python for the build and meta scripts.
- **Lens and reticle parts** keep out of the atlas: they carry their own UV layer and a `kind` ("lens" glass, "emit"
  lit reticle / bulb). Join the atlas parts first (rasterise, AO, edge points on those only), then join the special
  parts and tag each face's material index from a face attribute (join order is not your list order). In the export,
  read the face indices BEFORE `me.materials.clear()` and set them again after: clearing the slots zeroes them.
  Vanilla's own: lens `weapon_normal_spec_alpha` (specularFalloffMult 40, fresnel 0.6, tiny RGBA + flat normal + gloss
  maps), reticle `weapon_emissivestrong_alpha` (one DiffuseSampler, emissiveMultiplier 16, texel about 198,77,0,255).
  Cut an opening in the lens and fill it with the reticle quad on the same corner vertices, so two see-through faces
  never lie on top of each other. Dot brightness and alpha sorting are not checked in game.
  A 16 x 16 DXT texture is enough for a flat colour. Check by re-importing the exported ydr with Sollumz
  (`bpy.ops.sollumz.import_assets`) and listing each material's shader and face count.
- Flashlight: clone `COMPONENT_AT_AR_FLSH` (CWeaponComponentFlashLightInfo; bones AAPFlsh, Gun_FLMuzzle, Bulb_Off,
  Bulb_On; shaders `default` for the bulb, `normal_spec`). Write your own beam values instead of keeping the donor's. A
  laser module without a script is looks only. Camouflage netting is solid cloth skin painted with the three camo palette
  slots, not see-through mesh.
- Unused vanilla attach bones to hang more parts on: `WAPCover` (identity rotation, same spot as `WAPFlshLasr`; the
  component's bone is `AAPCover`), `WAPFlshLasr`, `gun_root`. Not checked in game; `gun_gripr` is a rotated hand bone, do
  not use it.
- **Test every combination that can be mounted together** (each light against each handguard, each sight on the rail):
  only the mounting foot may enter the other part. Side views hide a part mounted on the far side, so render it from the
  inside too.
- A component's mesh is shifted by its attach bone at export. Aim a close-up camera at the shifted mesh's own bounds, not
  at the coordinates in the part's build code, or the render is empty.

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
- Generate all four meta files from a local vanilla dump so the build can reproduce them.

- **Barrel lengths.** The Mk II barrels are plain `CWeaponComponentInfo` entries (`AttachBone` `AAPBarrel`): the muzzle
  does not move. When the length changes, clone the suppressor instead (`COMPONENT_AT_AR_SUPP`,
  `CWeaponComponentSuppressorInfo`): its drawable has `AAPSupp` plus a child bone `Gun_SuMuzzle` (tag 19851, turned
  180 degrees about X) at the tip, and `<MuzzleBone>Gun_SuMuzzle</MuzzleBone>` puts the flash there. For multiple lengths, reuse `WAPSupp` and flag one component as the default. Add `ApplyWeaponTint` true and the palette shader if the tint should
  colour the part.
- **Swappable stock / two weapons from one platform.** The stock is a component on the weapon's `WAPGrip` bone (vanilla
  name, unused on a rifle without a foregrip), modelled in the main frame and shifted by minus the bone. Entry: clone
  `COMPONENT_AT_AR_AFGRIP` (a plain `CWeaponComponentInfo`, `AAPGrip`), set `AccuracyModifier type="NULL"`, add
  `ApplyWeaponTint`. A second weapon is a second `CWeaponInfo` (same `Model`), its own `weaponanimations` key, every
  component listed on both and only the defaults different. Give each weapon its own `Slot` and add it to
  `SlotNavigateOrder` / `SlotBestOrder`: a vanilla slot name means giving yours takes that vanilla weapon away.
  AO: bake the body without a stock (the other one leaves that surface open) and each stock against the body.
  None of this has been checked in game.
- **A swappable handguard** is the same kind of part on `WAPCover` (`AttachBone` `AAPCover`), which leaves
  `WAPFlshLasr` / `AAPFlsh` free for a light: same generic `CWeaponComponentInfo` entry with `AttachBone` changed. Keep
  what shows through its cut-outs but belongs to the gun (the barrel) in the body. Not checked in game.
- Joining objects right after a boolean can fail on a `None` in `view_layer.objects`: call `view_layer.update()` first.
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
files from XML. Read the built rel back to check it. Wave: mono PCM16 44.1 kHz
synthesised with numpy (gas puff, thump, action clacks, room tail, 4 variations).

## Packaging

```
weapon_addon/  fxmanifest.lua  client.lua (labels + test command)  meta/*.meta
              stream/ (legacy GTA V gen8)  stream_enhanced/ (GTA V Enhanced gen9)  sfx/dlc_x/x.awc  audio/*.rel
```

A streamed `ydr` / `ytd` needs a full game quit + rejoin, not a resource restart. Escrow error 1007 in boot logs is
normal and unrelated. Keep each file under 16 MiB.

- **A test command that gives the weapon stays off by default** (behind a convar such as `setr myweapon_demo 1`), and its
  model-load loop has a timeout: a missing file must not hang the client.
- Check before release: every label key in the metas is registered in `client.lua`, and both stream folders hold every
  model and dictionary named in `weaponarchetypes.meta`.
- **Changing only a painted mark in a finished build:** rebuild that one dictionary in both generations and leave every
  `.ydr` alone. First list which dictionaries the mark is painted in (optics that share a casting share the mark), then
  compare old and new textures: only the pixels round the mark may differ.
- For inventory and shops on a WHIP server: `fivem-whip` (if installed), `references/gunny-weapons.md`.

## Symptom table

| Symptom | Likely cause |
|---|---|
| mag / scope / lever jumps when you fire or reload | bone rest position differs from the vanilla clip track: use the vanilla values and shift the mesh |
| weapon is not in the game at all | missing `WEAPONINFO_FILE`, name != `Model` / archetype, or ydr not streamed (needs rejoin) |
| white / grey model, no tint | palette ytd missing, diffuse alpha not set, `Color 1` / `UVMap 0` missing |
| model sideways or huge | frame: +X forward, +Z up, metres |
| left hand floats | `Gun_GripL` / `WAPGrip` moved, or `LeftHandIkOffset` not tuned |
| no shot sound / vanilla sound | `Audio` hash mismatch, awc container path, wavepack data_file |
| edges, lettering or slanted shadows look wavy | no supersampling; AO baked in blocks (see [modelling and texture notes](references/model-and-texture.md)) |
| a ydr 3 MiB big | textures embedded: `embedded = False` and ship a ytd |
| join crash, `Pool Full, Size == 470` | component pool: `increase_pool_size "CWeaponComponentInfo" 2048` |
| join crash "Oh no, we crashed" with data files on, fine without them | bad weapon meta: switch the `data_file` lines off one at a time |

## Pistols

Bones, slide travel, attach points and part budgets: [references/pistols.md](references/pistols.md). Read it before
modelling one; the rifle bone values above do not apply.

## Not verified yet (update after the in-game test)

Check hold, fire and reload animations, component attach positions, barrels, tints, sound, left-hand IK,
first-person offsets and scope FOV in game. Attach-bone renaming is unverified.
