humanoid-clips
==============

A Unity package of Humanoid animation clips, ready to play on any Humanoid character. See [the package README](com.humanoid.clips/README.md).

Install: Package Manager > + > Install package from git URL > `https://github.com/IAFahim/humanoid-clips.git?path=/com.humanoid.clips#main`

Clips and models: Quaternius, CC0. See [LICENSE.md](LICENSE.md).

![Mannequin_F playing two of the clips](docs/clip-switcher-gpu.png)

In [IAFahim/studio](https://github.com/IAFahim/studio), the Clip Switcher sample (sa-motion's `com.sa.unity.tl`) plays these clips on `Mannequin_F` with SA: a tl timeline switches the clip, and SA skins it on the GPU. These two frames come from a batch Vulkan run on an RTX 3060, 1.5 seconds apart.

## Retargeting parity (Phase 3)

Pass gate: every one of the 86 clips (`UAL1_Standard.fbx` + `UAL2_Standard.fbx`) baked onto non-UAL Humanoid skeletons with SA stays within **1.0°** and **1.0 cm** of Unity's Animator across every bone and sampled frame (with finite matrices, GPU/CPU parity <= 0.05° / <= 0.05 cm, and no frozen clip).

Measured on `llm` (NixOS, Unity `7000.0.0a22`, `-batchmode -force-vulkan`, `AMD Radeon 740M Graphics (RADV PHOENIX2)`, `com.sa.unity` `3e47071`, `sa-motion` `6061d67`, `humanoid-clips` `dec2b78`):

- **1,118 / 1,118 PASS** across 13 non-UAL Humanoid characters (`HumanF`, `HumanM` from pack `165785`, plus 11 KayKit Adventurers from pack `290679`), largest error **0.2270° / 0.1907 cm** (`Melee_Hook` on `HumanM:B-forearm.R`).
- Baseline Quaternius check (`UAL1_Standard`, `UAL2_Standard`, `Mannequin_F`): **258 / 258 PASS**, largest error **0.2272° / 0.2216 cm**.

See [docs/phase3-retarget-parity.md](docs/phase3-retarget-parity.md) for the complete 86-clip table. Asset Store characters were tested locally only; no Asset Store content is committed.
