humanoid-clips
==============

A Unity package of Humanoid animation clips, ready to play on any Humanoid character. See [the package README](com.humanoid.clips/README.md).

Install: Package Manager > + > Install package from git URL > `https://github.com/IAFahim/humanoid-clips.git?path=/com.humanoid.clips#main`

Clips and models: Quaternius, CC0. See [LICENSE.md](LICENSE.md).

![Mannequin_F playing two of the clips](docs/clip-switcher-gpu.png)

In [IAFahim/studio](https://github.com/IAFahim/studio), the Clip Switcher sample (sa-motion's `com.sa.unity.tl`) plays these clips on `Mannequin_F` with SA: a tl timeline switches the clip, and SA skins it on the GPU. These two frames come from a batch Vulkan run on an RTX 3060, one second of game time apart.
