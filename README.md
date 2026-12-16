# fivem-weapon-workflow

Add-on weapons for FiveM / GTA V Enhanced, built the way Rockstar builds theirs: the weapon skeleton and why its bone
positions must match the game's animation clips, palette tints, magazine and scope components, the four weapon metas,
the audio chain, packaging, a legal checklist for real-gun-inspired designs, a symptom table, and CodeWalker.Core tools
that dump any vanilla weapon to check against.

It is packaged as a [Claude Code](https://claude.com/claude-code) skill: [SKILL.md](SKILL.md) is the full manual, and
it reads fine as a plain guide too. The worked example, an original rifle with every build script, is not public yet, and
the guide has not passed an in-game test: see "Not verified yet" at the end of SKILL.md.

## Install

```bash
git clone https://github.com/cuppacodes/fivem-weapon-workflow ~/.claude/skills/fivem-weapon-workflow
```

The skill folder must be named `fivem-weapon-workflow`.

## Companion skills

These skills point at each other by name; install the ones you need:

- [blender](https://github.com/cuppacodes/blender-skill)
- [fivem-prop-workflow](https://github.com/cuppacodes/fivem-prop-workflow)
- [fivem-vehicle-workflow](https://github.com/cuppacodes/fivem-vehicle-workflow)
- [fivem-local-harness](https://github.com/cuppacodes/fivem-local-harness)

Rockstar's way is the default: check a vanilla asset instead of guessing. Keep game dumps out of repos (they are
Rockstar's data).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
