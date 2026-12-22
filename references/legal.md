# Legal checklist for a real-gun-inspired FiveM weapon

Researched 2026-12-15. Not legal advice. **Verified** = read on the page in that session; **unverified** = a search
snippet or press summary only. Re-read the live pages before a public release.

## Rockstar / Take-Two

- Rockstar's support pages (PC single-player mods, policy on posting copyrighted material) and the Mod Guidelines page
  could **not** be fetched (timeouts, title-only pages): their wording is **unverified**. Press coverage (Game
  Developer, 2026-09-22) quotes the guidelines: "Do not use protected elements of anyone else's intellectual property in
  your mod", no real person's voice / image / likeness without written permission, monetise only through approved
  storefronts, no crypto. Read the pages yourself before publishing.
- The Creator Platform License Agreement (https://fivem.net/terms, last updated 10 Sept 2026; verified, read from the
  PDF): 2.2 no use of the covered games' elements as a brand / source identifier; 2.3 nothing may suggest Rockstar
  approves, sponsors or endorses a server, and Rockstar marks must not be part of a name; 2.5 Rockstar keeps its
  trademarks and owns derivatives of the games (except your own separate IP in Creator Content); 3.1 no selling in-game
  currency, no selling Rockstar-made virtual items, no crypto; 1.3 the Mod Guidelines are binding policy; 7.2 Rockstar
  can act against content that breaches. A free, open-source add-on that sells nothing and claims no endorsement sits
  inside these. Any paid route needs sections 3 and 5.2 read first.

## Real firearms

- Real guns appear in games under the artistic-relevance reasoning of Rogers v. Grimaldi; AM General v. Activision (the
  Humvee case) went the game's way. Check rights in maker names, logos, proof marks and serials before release.
  Rights in the firearm's shape remain unresolved here.
- Whether real model and maker names are registered trademarks was **not** verified (USPTO, EUIPO and Rospatent not
  reached): look yours up. Copyright / design protection of a firearm's outline was **not** verified. Working rule (own
  guidance, unsourced): build from your own measurements of public dimensions, give the weapon your own name and
  textures, put no maker marks on the model. **Small painted figures count too:** a magnification, calibre or model number
  copied off the real optic or receiver is that product's marking. Invent your own.
  Have a lawyer look at the design question before a public release.

## Reference photos

- CC BY-SA 4.0 (Wikimedia Commons): sharing a photo or an adaptation needs author, title / link, licence name and link,
  an indication of changes, and adaptations under the same licence. Looking at a photo while modelling does not share it;
  committing it, or a traced copy, does. **Keep reference images out of the repo.** If one must go in, credit every file
  (author / licence / link) and license derived images CC BY-SA too.
- Credit photos you measured from in the README without redistributing them.

## Repo checklist

1. Single-player / no online or multiplayer code that interferes with the game's services.
2. Free: no sales, tiers or virtual currency.
3. Name free of "Rockstar", "GTA", "FiveM", any maker or product name, including the real gun yours resembles.
4. No Rockstar file, texture, mesh or dump in the repo or its history (`repo-licensing` scan). Clip-set names, bone names
   and meta values are numbers and names needed to interoperate; the repo ships none of the game's meshes or textures.
5. Model, textures and sound are your own (procedural or recorded by you); no maker marks anywhere.
6. README says it is not affiliated with Rockstar, Take-Two or Cfx.re, ships no game files, and needs a game copy.
7. Reference photos credited, not shipped.
8. Metas: replace the donor weapon's own tuning blocks (damage, recoil, flashlight beam) with your values. Clip sets, bone
   names, ammo types and effect names must stay, the game looks them up.
9. No user names, drive paths or server names in the text files or inside the binaries (inflate the `RSC7` files first:
   a plain search does not see into them).
10. Support pages read live; trademark databases checked; design question reviewed by a lawyer.
