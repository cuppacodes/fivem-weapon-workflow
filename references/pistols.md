# Pistols

Measured on vanilla dumps, Dec 2026. No pistol has been built from these notes yet. Everything else is in
[SKILL.md](../SKILL.md).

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
- The reload takes the magazine out and back, so model what the well hides.
- The Mk2 is 222 mm long and 134 mm high. A real pistol of that size needs no scaling.
- **A low-bore design:** the clips fix the muzzle bone at z 0.0423 and the hand below it. Either keep the sight tops at the
  Mk2's slide top (z 0.0555 to 0.060) and accept a flash 2 to 3 cm above the visible muzzle, or lift the bore to 0.0423 and
  let the gun stand taller. Draw the muzzle point in the preview before choosing.
