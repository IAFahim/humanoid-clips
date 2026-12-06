Humanoid Clips
==============

84 animation clips that any Humanoid character can play, plus a male and a female mannequin to play them on. The clips are Quaternius' Universal Animation Library 1 and 2 (Standard), CC0.

What is in it
-------------

| File | What |
|---|---|
| `Models/UAL1_Standard.fbx` | Male mannequin and 43 clips: locomotion (walk, jog, sprint, crouch, swim), jump, roll, hits, death, pistol, sword, punches, spell, sitting, interact, dance, driving, plus `A_TPose` |
| `Models/UAL2_Standard.fbx` | Same mannequin and 43 more: sword combos and recoveries, shield, melee hook, ninja jump, slide, climb, throw, farming, tree chopping, carrying, zombie, idles, plus `A_TPose` |
| `Models/Mannequin_F.fbx` | Female mannequin, same bones, no clips |

Every model imports as **Humanoid** with its own avatar, axis conversion baked. Clips are named as in the library (`Idle_Loop`, `Sword_Regular_A`, ...); those ending in `_Loop` loop. These are the in-place versions of the library, so each clip keeps its turn, height and position in the pose (Root Transform Rotation, Position (Y) and Position (XZ) all **Bake Into Pose**, based on **Original**). A clip looks the same with **Apply Root Motion** on or off. Before this, Unity read a clip's turn and height as root motion: with root motion off a Roll lost its roll and its height, and with root motion on the body's facing flipped as it went upside down.

Use
---

Add the package, then drag any clip from a model onto your Humanoid character's controller, timeline or animation component. A Humanoid clip plays on any Humanoid avatar, so your own character does not need the mannequin's bones.

The settings above are stored in the package's `.meta` files. `Editor/HumanoidClipsImport.cs` writes them only when a model has no import settings yet, so it never overwrites your changes.

A package installed from a Git URL is read-only, so Unity does not keep Inspector changes to its models. To change import settings (for example **Loop Time** on a clip), copy the model into your `Assets` folder, or clone this repository and install `com.humanoid.clips` from disk (**Install package from disk**). Edits to a package installed from disk change the files in that clone, so every project using that clone sees them.
