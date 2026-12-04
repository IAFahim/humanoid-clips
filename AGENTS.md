Start here
==========

1. `git -C <clone of IAFahim/unity-cli-skill> pull --ff-only`, then read `skills/unity-cli-field-notes/SKILL.md` top to bottom. Its owner rules apply here.
2. Hard rules for this repo:
   - Only clips and models whose licence allows redistribution go in `Models/` (CC0 or similar). Never commit Asset Store content.
   - Never hand-write or hand-edit `.meta` files or other Unity-serialized files. Change import settings through Unity and commit what it writes.
   - No code comments. Zero warnings from this package's code.
   - One Unity process at a time.
3. This package is developed and tested inside IAFahim/studio (`libs/humanoid-clips`): `./s t` runs `HumanoidClips.Tests`.

One job
=======

Hold Humanoid clips and the models they were made on, imported so any Humanoid avatar can play them. It has no runtime code and depends on no other package.
