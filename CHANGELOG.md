Changelog
=========

All notable changes to `com.humanoid.clips`. Versions follow [Semantic Versioning](https://semver.org/).

Unreleased
----------

Nothing yet.

0.1.0 (not tagged yet)
----------------------

- Quaternius' Universal Animation Library 1 and 2 (Standard, CC0): 84 clips plus each library's `A_TPose`, on the male mannequin, and the female mannequin `Mannequin_F` with no clips.
- Every model imports as Humanoid with its own avatar and axis conversion baked. Clips are named without the take prefix; clips ending in `_Loop` loop.
- Each clip keeps its root rotation, height and position in the pose (Bake Into Pose, based on Original), so it looks the same with Apply Root Motion on or off.
- `HumanoidClips.Editor` writes these settings only for a model with no import settings yet. `HumanoidClips.Tests` checks them in Unity.
- Retarget parity on 13 non-UAL Humanoid characters: 1,118 / 1,118 within 1.0° and 1.0 cm of Unity's Animator. See `docs/phase3-retarget-parity.md`.
