using System.Collections.Generic;
using System.Linq;
using HumanoidClips.Editor;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace HumanoidClips.Tests
{
    public sealed class LibraryImportTests
    {
        static readonly string[] Models = { "UAL1_Standard.fbx", "UAL2_Standard.fbx", "Mannequin_F.fbx" };
        static readonly string[] Libraries = { "UAL1_Standard.fbx", "UAL2_Standard.fbx" };
        const int ClipsPerLibrary = 43;

        static string PathOf(string model) => HumanoidClipsImport.ModelsFolder + model;

        static AnimationClip[] ClipsIn(string model) =>
            AssetDatabase.LoadAllAssetsAtPath(PathOf(model)).OfType<AnimationClip>().Where(clip => !clip.name.StartsWith("__preview__")).ToArray();

        [TestCaseSource(nameof(Models))]
        public void EveryModelImportsAsAValidHumanoid(string model)
        {
            var importer = (ModelImporter)AssetImporter.GetAtPath(PathOf(model));
            Assert.That(importer, Is.Not.Null, model + " is not in the package");
            Assert.That(importer.animationType, Is.EqualTo(ModelImporterAnimationType.Human));
            var avatar = AssetDatabase.LoadAllAssetsAtPath(PathOf(model)).OfType<Avatar>().SingleOrDefault();
            Assert.That(avatar, Is.Not.Null, model + " has no avatar");
            Assert.That(avatar.isHuman, Is.True, model + " avatar is not human");
            Assert.That(avatar.isValid, Is.True, model + " avatar is not valid");
        }

        [TestCaseSource(nameof(Libraries))]
        public void EveryLibraryHoldsItsClipsUnderTheirOwnNames(string model)
        {
            var names = ClipsIn(model).Select(clip => clip.name).ToArray();
            Assert.That(names.Length, Is.EqualTo(ClipsPerLibrary));
            Assert.That(names.Where(name => name.Contains("|")), Is.Empty);
            Assert.That(names.Distinct().Count(), Is.EqualTo(names.Length));
        }

        [Test]
        public void TheFemaleMannequinHoldsNoClips()
        {
            Assert.That(ClipsIn("Mannequin_F.fbx"), Is.Empty);
        }

        [TestCaseSource(nameof(Libraries))]
        public void ExactlyTheClipsNamedLoopLoop(string model)
        {
            var wrong = new List<string>();
            foreach (var clip in ClipsIn(model))
                if (clip.isLooping != HumanoidClipsImport.Loops(clip.name))
                    wrong.Add(clip.name + (clip.isLooping ? " loops" : " does not loop"));
            Assert.That(wrong, Is.Empty);
        }

        [Test]
        public void ClipNamesDropTheTakePrefix()
        {
            Assert.That(HumanoidClipsImport.ClipName("Rig|Idle_Loop"), Is.EqualTo("Idle_Loop"));
            Assert.That(HumanoidClipsImport.ClipName("Idle_Loop"), Is.EqualTo("Idle_Loop"));
        }
    }
}
