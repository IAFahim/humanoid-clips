# Phase 3: Per-Clip Humanoid Retargeting Parity

## Pass gate (set before running)

- **Clips:** All 86 clips in `com.humanoid.clips` (`43` in `UAL1_Standard.fbx` + `43` in `UAL2_Standard.fbx`).
- **Targets:** Humanoid characters with non-UAL skeletons (`HumanF` and `HumanM` Kevin Iglesias `B-hips` rigs from pack `165785`, plus stylized short/wide KayKit Adventurers from pack `290679`), plus baseline self/sibling check on Quaternius `UAL1_Standard`, `UAL2_Standard`, and `Mannequin_F`.
- **Gate:** Across every bone and every sampled frame (30 fps across full clip duration, 2 loops when under 1.0 s, plus 10 mid-interval probes), SA's GPU-evaluated pose must match Unity's Animator (`PlayableGraph` + `AnimationClipPlayable`, `applyRootMotion = false`) within **<= 1.0°** rotation and **<= 1.0 cm** position, with finite matrices, GPU-vs-CPU parity <= 0.05° / <= 0.05 cm, and no frozen output (`NoMovement` when Unity moves > 1° or > 1 cm).

## Environment

- **Machine:** `llm` (NixOS Linux, transient `ci-runner:2` container with `--device=/dev/dri`)
- **Unity:** `7000.0.0a22` (`-batchmode -force-vulkan`)
- **GPU:** `AMD Radeon 740M Graphics (RADV PHOENIX2)` (`Vulkan`)
- **Commits:** `com.sa.unity` `3e47071`, `sa-motion` `6061d67`, `humanoid-clips` `dec2b78`
- **Asset Store characters:** Evaluated locally on `llm` only; no Asset Store models, animations, or packages are committed.

## Character summary (86 UAL clips each)

| Pack / Source | Character | Rig | Bones | Height / Aspect | Proportions | UAL Pass | Worst Error (deg / cm) |
|---|---|---|---:|---|---|---:|---|
| Quaternius CC0 | `UAL1_Standard` | Humanoid | 66 | 1.94 m / 1.00 | wide | 86 / 86 | 0.2272° / 0.2216 cm |
| Quaternius CC0 | `UAL2_Standard` | Humanoid | 66 | 1.94 m / 1.00 | wide | 86 / 86 | 0.2272° / 0.2216 cm |
| Quaternius CC0 | `Mannequin_F` | Humanoid | 66 | 1.93 m / 0.92 | wide | 86 / 86 | 0.2265° / 0.2046 cm |
| 165785 (local) | `HumanF_Dummy_Red - Dual Wield` | Humanoid | 61 | 1.86 m / 0.92 | wide | 86 / 86 | 0.2270° / 0.1865 cm |
| 165785 (local) | `HumanM_Dummy_Red - Dual Wield` | Humanoid | 61 | 1.93 m / 0.95 | wide | 86 / 86 | 0.2269° / 0.1907 cm |
| 290679 (local) | `Barbarian_Large` | Humanoid | 24 | 4.50 m / 1.28 | tall,wide | 86 / 86 | 0.1138° / 0.1530 cm |
| 290679 (local) | `Mannequin_Medium` | Humanoid | 24 | 2.33 m / 0.85 | tall,wide | 86 / 86 | 0.1137° / 0.0639 cm |
| 290679 (local) | `Knight` | Humanoid | 24 | 2.72 m / 0.71 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Engineer` | Humanoid | 24 | 2.43 m / 0.80 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Mage` | Humanoid | 24 | 2.83 m / 0.69 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Ranger` | Humanoid | 24 | 2.45 m / 0.79 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Rogue_Hooded` | Humanoid | 24 | 2.35 m / 0.83 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Barbarian` | Humanoid | 24 | 2.57 m / 0.76 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Druid` | Humanoid | 24 | 2.93 m / 0.70 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Rogue` | Humanoid | 24 | 2.36 m / 0.82 | tall,wide | 86 / 86 | 0.1138° / 0.0639 cm |
| 290679 (local) | `Mannequin_Large` | Humanoid | 24 | 4.24 m / 1.33 | tall,wide | 86 / 86 | 0.1139° / 0.1529 cm |

Total non-UAL retarget `(character, clip)` pairs: **1118 / 1118 PASS**.

## Per-clip retarget parity (non-UAL skeletons)

| # | Source FBX | Clip | HumanF (deg / cm) | HumanM (deg / cm) | KayKit worst (deg / cm) | Overall Worst (deg / cm) | Worst Bone | Gate |
|---:|---|---|---|---|---|---|---|---|
| 1 | `UAL1_Standard.fbx` | `A_TPose` | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | `Mannequin_Large:hand.r` | PASS |
| 2 | `UAL1_Standard.fbx` | `Crouch_Fwd_Loop` | 0.0012° / 0.0008 cm | 0.0012° / 0.0008 cm | 0.0012° / 0.0012 cm | 0.0012° / 0.0012 cm | `Mannequin_Large:lowerleg.r` | PASS |
| 3 | `UAL1_Standard.fbx` | `Crouch_Idle_Loop` | 0.0040° / 0.0018 cm | 0.0033° / 0.0026 cm | 0.0029° / 0.0057 cm | 0.0040° / 0.0057 cm | `Mannequin_Large:handslot.l` | PASS |
| 4 | `UAL1_Standard.fbx` | `Dance_Loop` | 0.0014° / 0.0008 cm | 0.0014° / 0.0008 cm | 0.0015° / 0.0011 cm | 0.0015° / 0.0011 cm | `Mannequin_Large:upperleg.r` | PASS |
| 5 | `UAL1_Standard.fbx` | `Death01` | 0.0010° / 0.0006 cm | 0.0010° / 0.0005 cm | 0.0095° / 0.0178 cm | 0.0095° / 0.0178 cm | `Mannequin_Large:handslot.r` | PASS |
| 6 | `UAL1_Standard.fbx` | `Driving_Loop` | 0.0020° / 0.0015 cm | 0.0025° / 0.0017 cm | 0.0022° / 0.0036 cm | 0.0025° / 0.0036 cm | `Barbarian_Large:handslot.r` | PASS |
| 7 | `UAL1_Standard.fbx` | `Fixing_Kneeling` | 0.0010° / 0.0006 cm | 0.0009° / 0.0006 cm | 0.0008° / 0.0015 cm | 0.0010° / 0.0015 cm | `Barbarian_Large:handslot.r` | PASS |
| 8 | `UAL1_Standard.fbx` | `Hit_Chest` | 0.0245° / 0.0039 cm | 0.0244° / 0.0044 cm | 0.0068° / 0.0135 cm | 0.0245° / 0.0135 cm | `Mannequin_Large:handslot.r` | PASS |
| 9 | `UAL1_Standard.fbx` | `Hit_Head` | 0.0057° / 0.0024 cm | 0.0062° / 0.0017 cm | 0.0055° / 0.0043 cm | 0.0062° / 0.0043 cm | `Barbarian_Large:head` | PASS |
| 10 | `UAL1_Standard.fbx` | `Idle_Loop` | 0.0022° / 0.0022 cm | 0.0025° / 0.0022 cm | 0.0026° / 0.0047 cm | 0.0026° / 0.0047 cm | `Barbarian_Large:handslot.l` | PASS |
| 11 | `UAL1_Standard.fbx` | `Idle_Talking_Loop` | 0.0011° / 0.0010 cm | 0.0013° / 0.0007 cm | 0.0030° / 0.0032 cm | 0.0030° / 0.0032 cm | `Mannequin_Large:handslot.l` | PASS |
| 12 | `UAL1_Standard.fbx` | `Idle_Torch_Loop` | 0.0154° / 0.0105 cm | 0.0153° / 0.0109 cm | 0.0021° / 0.0041 cm | 0.0154° / 0.0109 cm | `HumanM:B-thumb03.L` | PASS |
| 13 | `UAL1_Standard.fbx` | `Interact` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0000° / 0.0001 cm | 0.0001° / 0.0001 cm | `Barbarian_Large:handslot.r` | PASS |
| 14 | `UAL1_Standard.fbx` | `Jog_Fwd_Loop` | 0.0007° / 0.0007 cm | 0.0009° / 0.0011 cm | 0.0009° / 0.0012 cm | 0.0009° / 0.0012 cm | `Mannequin_Large:toes.r` | PASS |
| 15 | `UAL1_Standard.fbx` | `Jump_Land` | 0.0010° / 0.0008 cm | 0.0007° / 0.0005 cm | 0.0007° / 0.0016 cm | 0.0010° / 0.0016 cm | `Barbarian_Large:handslot.l` | PASS |
| 16 | `UAL1_Standard.fbx` | `Jump_Loop` | 0.0019° / 0.0018 cm | 0.0026° / 0.0021 cm | 0.0022° / 0.0044 cm | 0.0026° / 0.0044 cm | `Mannequin_Large:handslot.r` | PASS |
| 17 | `UAL1_Standard.fbx` | `Jump_Start` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | `Barbarian_Large:handslot.r` | PASS |
| 18 | `UAL1_Standard.fbx` | `PickUp_Table` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | `Mannequin_Large:handslot.l` | PASS |
| 19 | `UAL1_Standard.fbx` | `Pistol_Aim_Down` | 0.0001° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0001 cm | 0.0001° / 0.0001 cm | `Barbarian_Large:handslot.l` | PASS |
| 20 | `UAL1_Standard.fbx` | `Pistol_Aim_Neutral` | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0001 cm | 0.0000° / 0.0001 cm | `Mannequin_Large:handslot.l` | PASS |
| 21 | `UAL1_Standard.fbx` | `Pistol_Aim_Up` | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0001 cm | 0.0000° / 0.0001 cm | `Barbarian_Large:handslot.l` | PASS |
| 22 | `UAL1_Standard.fbx` | `Pistol_Idle_Loop` | 0.0019° / 0.0026 cm | 0.0021° / 0.0019 cm | 0.0026° / 0.0045 cm | 0.0026° / 0.0045 cm | `Barbarian_Large:handslot.l` | PASS |
| 23 | `UAL1_Standard.fbx` | `Pistol_Reload` | 0.0101° / 0.0061 cm | 0.0094° / 0.0054 cm | 0.0089° / 0.0150 cm | 0.0101° / 0.0150 cm | `Barbarian_Large:handslot.l` | PASS |
| 24 | `UAL1_Standard.fbx` | `Pistol_Shoot` | 0.0021° / 0.0018 cm | 0.0024° / 0.0021 cm | 0.0012° / 0.0028 cm | 0.0024° / 0.0028 cm | `Mannequin_Large:handslot.r` | PASS |
| 25 | `UAL1_Standard.fbx` | `Punch_Cross` | 0.0000° / 0.0000 cm | 0.0001° / 0.0000 cm | 0.0000° / 0.0001 cm | 0.0001° / 0.0001 cm | `Mannequin_Large:handslot.r` | PASS |
| 26 | `UAL1_Standard.fbx` | `Punch_Jab` | 0.0007° / 0.0005 cm | 0.0006° / 0.0006 cm | 0.0008° / 0.0011 cm | 0.0008° / 0.0011 cm | `Barbarian_Large:handslot.l` | PASS |
| 27 | `UAL1_Standard.fbx` | `Push_Loop` | 0.0004° / 0.0003 cm | 0.0005° / 0.0003 cm | 0.0005° / 0.0005 cm | 0.0005° / 0.0005 cm | `Barbarian_Large:toes.r` | PASS |
| 28 | `UAL1_Standard.fbx` | `Roll` | 0.0031° / 0.0030 cm | 0.0019° / 0.0017 cm | 0.1139° / 0.1530 cm | 0.1139° / 0.1530 cm | `Barbarian_Large:hand.r` | PASS |
| 29 | `UAL1_Standard.fbx` | `Sitting_Enter` | 0.0008° / 0.0005 cm | 0.0007° / 0.0004 cm | 0.0007° / 0.0010 cm | 0.0008° / 0.0010 cm | `Mannequin_Large:handslot.l` | PASS |
| 30 | `UAL1_Standard.fbx` | `Sitting_Exit` | 0.0195° / 0.0281 cm | 0.0197° / 0.0287 cm | 0.0198° / 0.0395 cm | 0.0198° / 0.0395 cm | `Barbarian_Large:toes.l` | PASS |
| 31 | `UAL1_Standard.fbx` | `Sitting_Idle_Loop` | 0.0032° / 0.0015 cm | 0.0025° / 0.0017 cm | 0.0032° / 0.0042 cm | 0.0032° / 0.0042 cm | `Barbarian_Large:handslot.l` | PASS |
| 32 | `UAL1_Standard.fbx` | `Sitting_Talking_Loop` | 0.0013° / 0.0009 cm | 0.0014° / 0.0011 cm | 0.0012° / 0.0016 cm | 0.0014° / 0.0016 cm | `Mannequin_Large:handslot.l` | PASS |
| 33 | `UAL1_Standard.fbx` | `Spell_Simple_Enter` | 0.0007° / 0.0005 cm | 0.0008° / 0.0005 cm | 0.0006° / 0.0010 cm | 0.0008° / 0.0010 cm | `Barbarian_Large:handslot.r` | PASS |
| 34 | `UAL1_Standard.fbx` | `Spell_Simple_Exit` | 0.0088° / 0.0007 cm | 0.0084° / 0.0008 cm | 0.0006° / 0.0014 cm | 0.0088° / 0.0014 cm | `Barbarian_Large:handslot.l` | PASS |
| 35 | `UAL1_Standard.fbx` | `Spell_Simple_Idle_Loop` | 0.0020° / 0.0015 cm | 0.0025° / 0.0019 cm | 0.0025° / 0.0044 cm | 0.0025° / 0.0044 cm | `Barbarian_Large:handslot.r` | PASS |
| 36 | `UAL1_Standard.fbx` | `Spell_Simple_Shoot` | 0.0162° / 0.0079 cm | 0.0160° / 0.0079 cm | 0.0160° / 0.0157 cm | 0.0162° / 0.0157 cm | `Barbarian_Large:handslot.l` | PASS |
| 37 | `UAL1_Standard.fbx` | `Sprint_Loop` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0001° / 0.0002 cm | `Mannequin_Large:handslot.r` | PASS |
| 38 | `UAL1_Standard.fbx` | `Swim_Fwd_Loop` | 0.0037° / 0.0023 cm | 0.0035° / 0.0023 cm | 0.0037° / 0.0061 cm | 0.0037° / 0.0061 cm | `Barbarian_Large:handslot.r` | PASS |
| 39 | `UAL1_Standard.fbx` | `Swim_Idle_Loop` | 0.0006° / 0.0006 cm | 0.0005° / 0.0006 cm | 0.0006° / 0.0008 cm | 0.0006° / 0.0008 cm | `Barbarian_Large:toes.r` | PASS |
| 40 | `UAL1_Standard.fbx` | `Sword_Attack` | 0.0007° / 0.0006 cm | 0.0007° / 0.0007 cm | 0.0234° / 0.0579 cm | 0.0234° / 0.0579 cm | `Mannequin_Large:handslot.l` | PASS |
| 41 | `UAL1_Standard.fbx` | `Sword_Idle` | 0.0056° / 0.0047 cm | 0.0059° / 0.0045 cm | 0.0030° / 0.0036 cm | 0.0059° / 0.0047 cm | `HumanF:B-indexFinger02.L` | PASS |
| 42 | `UAL1_Standard.fbx` | `Walk_Formal_Loop` | 0.0035° / 0.0025 cm | 0.0036° / 0.0025 cm | 0.0036° / 0.0036 cm | 0.0036° / 0.0036 cm | `Mannequin_Large:lowerleg.r` | PASS |
| 43 | `UAL1_Standard.fbx` | `Walk_Loop` | 0.0021° / 0.0014 cm | 0.0021° / 0.0014 cm | 0.0021° / 0.0023 cm | 0.0021° / 0.0023 cm | `Barbarian_Large:handslot.r` | PASS |
| 44 | `UAL2_Standard.fbx` | `A_TPose` | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | 0.0000° / 0.0000 cm | `Mannequin_Large:hand.r` | PASS |
| 45 | `UAL2_Standard.fbx` | `Chest_Open` | 0.0009° / 0.0006 cm | 0.0007° / 0.0005 cm | 0.0007° / 0.0012 cm | 0.0009° / 0.0012 cm | `Mannequin_Large:handslot.l` | PASS |
| 46 | `UAL2_Standard.fbx` | `ClimbUp_1m` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0001° / 0.0002 cm | `Barbarian_Large:handslot.r` | PASS |
| 47 | `UAL2_Standard.fbx` | `Consume` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0001° / 0.0002 cm | `Barbarian_Large:handslot.r` | PASS |
| 48 | `UAL2_Standard.fbx` | `Farm_Harvest` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0001° / 0.0002 cm | `Barbarian_Large:lowerarm.r` | PASS |
| 49 | `UAL2_Standard.fbx` | `Farm_PlantSeed` | 0.0006° / 0.0006 cm | 0.0007° / 0.0004 cm | 0.0006° / 0.0012 cm | 0.0007° / 0.0012 cm | `Barbarian_Large:handslot.l` | PASS |
| 50 | `UAL2_Standard.fbx` | `Farm_Watering` | 0.0028° / 0.0023 cm | 0.0022° / 0.0022 cm | 0.0030° / 0.0045 cm | 0.0030° / 0.0045 cm | `Mannequin_Large:handslot.r` | PASS |
| 51 | `UAL2_Standard.fbx` | `Hit_Knockback` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0001° / 0.0002 cm | `Barbarian_Large:handslot.r` | PASS |
| 52 | `UAL2_Standard.fbx` | `Idle_FoldArms_Loop` | 0.0022° / 0.0017 cm | 0.0025° / 0.0019 cm | 0.0026° / 0.0027 cm | 0.0026° / 0.0027 cm | `Barbarian_Large:toes.r` | PASS |
| 53 | `UAL2_Standard.fbx` | `Idle_Lantern_Loop` | 0.0023° / 0.0022 cm | 0.0022° / 0.0014 cm | 0.0021° / 0.0038 cm | 0.0023° / 0.0038 cm | `Barbarian_Large:handslot.r` | PASS |
| 54 | `UAL2_Standard.fbx` | `Idle_No_Loop` | 0.0031° / 0.0026 cm | 0.0030° / 0.0017 cm | 0.0026° / 0.0031 cm | 0.0031° / 0.0031 cm | `Mannequin_Large:handslot.r` | PASS |
| 55 | `UAL2_Standard.fbx` | `Idle_Rail_Call` | 0.0001° / 0.0001 cm | 0.0001° / 0.0000 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | `Barbarian_Large:hand.r` | PASS |
| 56 | `UAL2_Standard.fbx` | `Idle_Rail_Loop` | 0.0017° / 0.0017 cm | 0.0025° / 0.0028 cm | 0.0022° / 0.0032 cm | 0.0025° / 0.0032 cm | `Mannequin_Large:toes.l` | PASS |
| 57 | `UAL2_Standard.fbx` | `Idle_Shield_Break` | 0.0036° / 0.0021 cm | 0.0034° / 0.0022 cm | 0.0007° / 0.0012 cm | 0.0036° / 0.0022 cm | `HumanM:B-head` | PASS |
| 58 | `UAL2_Standard.fbx` | `Idle_Shield_Loop` | 0.0022° / 0.0021 cm | 0.0021° / 0.0017 cm | 0.0026° / 0.0042 cm | 0.0026° / 0.0042 cm | `Mannequin_Large:handslot.r` | PASS |
| 59 | `UAL2_Standard.fbx` | `Idle_TalkingPhone_Loop` | 0.0025° / 0.0014 cm | 0.0034° / 0.0017 cm | 0.0032° / 0.0045 cm | 0.0034° / 0.0045 cm | `Barbarian_Large:handslot.r` | PASS |
| 60 | `UAL2_Standard.fbx` | `LayToIdle` | 0.0263° / 0.0123 cm | 0.0261° / 0.0124 cm | 0.0010° / 0.0015 cm | 0.0263° / 0.0124 cm | `HumanM:B-upperArm.L` | PASS |
| 61 | `UAL2_Standard.fbx` | `Melee_Hook` | 0.2270° / 0.1865 cm | 0.2269° / 0.1907 cm | 0.0252° / 0.0663 cm | 0.2270° / 0.1907 cm | `HumanM:B-forearm.R` | PASS |
| 62 | `UAL2_Standard.fbx` | `Melee_Hook_Rec` | 0.0007° / 0.0005 cm | 0.0006° / 0.0005 cm | 0.0055° / 0.0126 cm | 0.0055° / 0.0126 cm | `Barbarian_Large:handslot.l` | PASS |
| 63 | `UAL2_Standard.fbx` | `NinjaJump_Idle_Loop` | 0.0002° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0003 cm | 0.0002° / 0.0003 cm | `Mannequin_Large:wrist.r` | PASS |
| 64 | `UAL2_Standard.fbx` | `NinjaJump_Land` | 0.0200° / 0.0150 cm | 0.0197° / 0.0153 cm | 0.0009° / 0.0018 cm | 0.0200° / 0.0153 cm | `HumanM:B-forearm.R` | PASS |
| 65 | `UAL2_Standard.fbx` | `NinjaJump_Start` | 0.0286° / 0.0014 cm | 0.0296° / 0.0011 cm | 0.0016° / 0.0023 cm | 0.0296° / 0.0023 cm | `Barbarian_Large:handslot.r` | PASS |
| 66 | `UAL2_Standard.fbx` | `OverhandThrow` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0003 cm | 0.0001° / 0.0003 cm | `Mannequin_Large:handslot.r` | PASS |
| 67 | `UAL2_Standard.fbx` | `Shield_Dash` | 0.0089° / 0.0120 cm | 0.0089° / 0.0121 cm | 0.0092° / 0.0166 cm | 0.0092° / 0.0166 cm | `Barbarian_Large:toes.r` | PASS |
| 68 | `UAL2_Standard.fbx` | `Shield_OneShot` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0001° / 0.0002 cm | `Mannequin_Large:handslot.l` | PASS |
| 69 | `UAL2_Standard.fbx` | `Slide_Exit` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | `Mannequin_Large:lowerarm.r` | PASS |
| 70 | `UAL2_Standard.fbx` | `Slide_Loop` | 0.0009° / 0.0002 cm | 0.0008° / 0.0002 cm | 0.0004° / 0.0006 cm | 0.0009° / 0.0006 cm | `Barbarian_Large:handslot.r` | PASS |
| 71 | `UAL2_Standard.fbx` | `Slide_Start` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | `Barbarian_Large:handslot.l` | PASS |
| 72 | `UAL2_Standard.fbx` | `Sword_Block` | 0.0013° / 0.0011 cm | 0.0012° / 0.0006 cm | 0.0013° / 0.0021 cm | 0.0013° / 0.0021 cm | `Barbarian_Large:handslot.l` | PASS |
| 73 | `UAL2_Standard.fbx` | `Sword_Dash` | 0.0021° / 0.0018 cm | 0.0024° / 0.0013 cm | 0.0026° / 0.0055 cm | 0.0026° / 0.0055 cm | `Barbarian_Large:handslot.r` | PASS |
| 74 | `UAL2_Standard.fbx` | `Sword_Heavy_Combo` | 0.0009° / 0.0009 cm | 0.0008° / 0.0009 cm | 0.0009° / 0.0028 cm | 0.0009° / 0.0028 cm | `Barbarian_Large:handslot.l` | PASS |
| 75 | `UAL2_Standard.fbx` | `Sword_Regular_A` | 0.0547° / 0.0686 cm | 0.0551° / 0.0696 cm | 0.0551° / 0.0978 cm | 0.0551° / 0.0978 cm | `Mannequin_Large:toes.r` | PASS |
| 76 | `UAL2_Standard.fbx` | `Sword_Regular_A_Rec` | 0.0147° / 0.0127 cm | 0.0147° / 0.0131 cm | 0.0121° / 0.0296 cm | 0.0147° / 0.0296 cm | `Mannequin_Large:handslot.r` | PASS |
| 77 | `UAL2_Standard.fbx` | `Sword_Regular_B` | 0.0099° / 0.0023 cm | 0.0095° / 0.0032 cm | 0.0154° / 0.0165 cm | 0.0154° / 0.0165 cm | `Barbarian_Large:handslot.r` | PASS |
| 78 | `UAL2_Standard.fbx` | `Sword_Regular_B_Rec` | 0.0095° / 0.0091 cm | 0.0096° / 0.0094 cm | 0.0097° / 0.0139 cm | 0.0097° / 0.0139 cm | `Barbarian_Large:toes.l` | PASS |
| 79 | `UAL2_Standard.fbx` | `Sword_Regular_C` | 0.0001° / 0.0001 cm | 0.0001° / 0.0001 cm | 0.0000° / 0.0001 cm | 0.0001° / 0.0001 cm | `Mannequin_Large:hand.r` | PASS |
| 80 | `UAL2_Standard.fbx` | `Sword_Regular_Combo` | 0.0004° / 0.0004 cm | 0.0004° / 0.0004 cm | 0.0004° / 0.0011 cm | 0.0004° / 0.0011 cm | `Barbarian_Large:handslot.l` | PASS |
| 81 | `UAL2_Standard.fbx` | `TreeChopping_Loop` | 0.0025° / 0.0018 cm | 0.0020° / 0.0018 cm | 0.0035° / 0.0070 cm | 0.0035° / 0.0070 cm | `Barbarian_Large:handslot.r` | PASS |
| 82 | `UAL2_Standard.fbx` | `Walk_Carry_Loop` | 0.0014° / 0.0006 cm | 0.0013° / 0.0006 cm | 0.0014° / 0.0012 cm | 0.0014° / 0.0012 cm | `Barbarian_Large:toes.l` | PASS |
| 83 | `UAL2_Standard.fbx` | `Yes` | 0.0002° / 0.0001 cm | 0.0002° / 0.0001 cm | 0.0001° / 0.0002 cm | 0.0002° / 0.0002 cm | `Barbarian_Large:handslot.l` | PASS |
| 84 | `UAL2_Standard.fbx` | `Zombie_Idle_Loop` | 0.0002° / 0.0001 cm | 0.0002° / 0.0001 cm | 0.0001° / 0.0004 cm | 0.0002° / 0.0004 cm | `Mannequin_Large:handslot.r` | PASS |
| 85 | `UAL2_Standard.fbx` | `Zombie_Scratch` | 0.0068° / 0.0042 cm | 0.0064° / 0.0043 cm | 0.0050° / 0.0077 cm | 0.0068° / 0.0077 cm | `Barbarian_Large:handslot.r` | PASS |
| 86 | `UAL2_Standard.fbx` | `Zombie_Walk_Fwd_Loop` | 0.0022° / 0.0012 cm | 0.0022° / 0.0012 cm | 0.0022° / 0.0028 cm | 0.0022° / 0.0028 cm | `Mannequin_Large:handslot.r` | PASS |
