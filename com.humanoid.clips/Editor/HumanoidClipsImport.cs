using System;
using UnityEditor;

namespace HumanoidClips.Editor
{
    public sealed class HumanoidClipsImport : AssetPostprocessor
    {
        public const string ModelsFolder = "Packages/com.humanoid.clips/Models/";
        public const string LoopSuffix = "_Loop";

        public static bool IsLibraryModel(string path) => path.StartsWith(ModelsFolder, StringComparison.Ordinal);

        public static string ClipName(string takeName) => takeName.Substring(takeName.LastIndexOf('|') + 1);

        public static bool Loops(string clipName) => clipName.EndsWith(LoopSuffix, StringComparison.Ordinal);

        void OnPreprocessModel()
        {
            if (!IsLibraryModel(assetPath) || !assetImporter.importSettingsMissing)
                return;
            var model = (ModelImporter)assetImporter;
            model.bakeAxisConversion = true;
            model.animationType = ModelImporterAnimationType.Human;
            model.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        }

        void OnPreprocessAnimation()
        {
            if (!IsLibraryModel(assetPath) || !assetImporter.importSettingsMissing)
                return;
            var model = (ModelImporter)assetImporter;
            var clips = model.defaultClipAnimations;
            foreach (var clip in clips)
            {
                clip.name = ClipName(clip.takeName);
                clip.loopTime = Loops(clip.name);
                KeepRootInPose(clip);
            }
            model.clipAnimations = clips;
        }

        public static void KeepRootInPose(ModelImporterClipAnimation clip)
        {
            clip.lockRootRotation = true;
            clip.keepOriginalOrientation = true;
            clip.lockRootHeightY = true;
            clip.keepOriginalPositionY = true;
            clip.lockRootPositionXZ = true;
            clip.keepOriginalPositionXZ = true;
        }
    }
}
