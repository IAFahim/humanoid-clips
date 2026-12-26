using System.IO;
using System.Linq;
using HumanoidClips.Editor;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace HumanoidClips.Tests
{
    public sealed class ClipCatalogTests
    {
        [Test]
        public void ExportMatchesBothImportedLibrariesAndReplacesDeterministically()
        {
            var path = Path.Combine(Path.GetTempPath(), Path.GetRandomFileName() + ".json");
            try
            {
                ClipCatalog.Export(path);
                var json = File.ReadAllText(path);
                ClipCatalog.Export(path);
                Assert.That(File.ReadAllText(path), Is.EqualTo(json));
                var catalog = JsonUtility.FromJson<ClipCatalog>(json);
                Assert.That(catalog.version, Is.EqualTo(1));
                Assert.That(catalog.clips.Length, Is.EqualTo(86));
                var index = 0;
                foreach (var model in new[] { "UAL1_Standard", "UAL2_Standard" })
                {
                    var assets = AssetDatabase.LoadAllAssetsAtPath(HumanoidClipsImport.ModelsFolder + model + ".fbx");
                    var clips = assets.OfType<AnimationClip>()
                        .Where(clip => !clip.name.StartsWith("__preview__", System.StringComparison.Ordinal))
                        .OrderBy(clip => clip.name, System.StringComparer.Ordinal);
                    foreach (var clip in clips)
                    {
                        var entry = catalog.clips[index++];
                        Assert.That(entry.model, Is.EqualTo(model));
                        Assert.That(entry.name, Is.EqualTo(clip.name));
                        Assert.That(entry.seconds, Is.EqualTo(clip.length).Within(0.00001f));
                        Assert.That(entry.framesPerSecond, Is.EqualTo(clip.frameRate).Within(0.00001f));
                        Assert.That(entry.loop, Is.EqualTo(clip.isLooping));
                    }
                }
                Assert.That(index, Is.EqualTo(catalog.clips.Length));
            }
            finally
            {
                File.Delete(path);
            }
        }

        [Test]
        public void CancellationAndWrongExtensionLeaveFilesAlone()
        {
            ClipCatalog.Export("");
            var path = Path.GetTempFileName();
            try
            {
                File.WriteAllText(path, "original");
                Assert.Throws<System.ArgumentException>(() => ClipCatalog.Export(path));
                Assert.That(File.ReadAllText(path), Is.EqualTo("original"));
            }
            finally
            {
                File.Delete(path);
            }
        }
    }
}
