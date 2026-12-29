Start here
==========

1. `git -C <clone of IAFahim/unity-cli-skill> pull --ff-only`, then read `skills/unity-cli-field-notes/SKILL.md` top to bottom. Its owner rules apply here.
2. Hard rules for this repo:
   - Only clips and models whose licence allows redistribution go in `Models/` (CC0 or similar). Never commit Asset Store content.
   - Never hand-write or hand-edit `.meta` files or other Unity-serialized files. Change import settings through Unity and commit what it writes.
   - No code comments. Zero warnings from this package's code.
   - One flat folder per assembly at the package root, named identically to its `.asmdef` `"name"` (e.g., `HumanoidClips.Editor/`, `HumanoidClips.Studio.Editor/`, `HumanoidClips.Tests/`). Keep `Models/` untouched.
   - One Unity process at a time.
3. This package is developed and tested inside IAFahim/studio (`libs/humanoid-clips`): `./s t` runs `HumanoidClips.Tests`.
4. Without Unity, run the static gate before every push (CI runs it too): `python3 tools/validate_package.py` (every file has a `.meta`, unique GUIDs, Editor-only asmdefs with no outside references, no code comments, every clip named after its take, `_Loop` clips and only those loop, root motion baked into the pose, clip counts in the docs match the models), then `python3 -m unittest discover -s tools`. It reads `.meta` files and never writes them.

One job
=======

Hold Humanoid clips and the models they were made on, imported so any Humanoid avatar can play them. It has no runtime code and depends on no other package.
