using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace HumanoidClips.Editor
{
    [Serializable]
    public sealed class ClipCatalog
    {
        [Serializable]
        public sealed class Entry
        {
            public string model;
            public string name;
            public float seconds;
            public float framesPerSecond;
            public bool loop;
        }

        public int version = 1;
        public Entry[] clips;

        [MenuItem("Tools/Humanoid Clips/Export Catalog...")]
        static void ChooseDestination()
        {
            var path = EditorUtility.SaveFilePanel("Export Humanoid Clips", "", "humanoid-clips.json", "json");
            try
            {
                Export(path);
            }
            catch (Exception error)
            {
                EditorUtility.DisplayDialog("Catalog export failed", error.Message, "OK");
            }
        }

        public static void Export(string path)
        {
            if (string.IsNullOrEmpty(path))
                return;
            if (!string.Equals(Path.GetExtension(path), ".json", StringComparison.OrdinalIgnoreCase))
                throw new ArgumentException("Choose a .json file for the clip catalog.");

            var catalog = new ClipCatalog
            {
                clips = ReadLibrary("UAL1_Standard").Concat(ReadLibrary("UAL2_Standard")).ToArray()
            };
            var json = JsonUtility.ToJson(catalog, true);
            var temporary = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
            try
            {
                File.WriteAllText(temporary, json);
                if (File.Exists(path))
                    File.Replace(temporary, path, null);
                else
                    File.Move(temporary, path);
            }
            finally
            {
                File.Delete(temporary);
            }
        }

        static IEnumerable<Entry> ReadLibrary(string model)
        {
            var path = HumanoidClipsImport.ModelsFolder + model + ".fbx";
            var importer = AssetImporter.GetAtPath(path) as ModelImporter;
            if (importer == null || !importer.importAnimation)
                throw new InvalidDataException($"Check that {model} is installed with Import Animation enabled.");

            var assets = AssetDatabase.LoadAllAssetsAtPath(path);
            var avatar = assets.OfType<Avatar>().SingleOrDefault();
            if (avatar == null || !avatar.isValid || !avatar.isHuman)
                throw new InvalidDataException($"Reimport {model} with a valid Humanoid avatar.");

            var names = new HashSet<string>(StringComparer.Ordinal);
            var clips = assets.OfType<AnimationClip>()
                .Where(clip => !clip.name.StartsWith("__preview__", StringComparison.Ordinal))
                .OrderBy(clip => clip.name, StringComparer.Ordinal);
            foreach (var clip in clips)
            {
                if (string.IsNullOrWhiteSpace(clip.name) || !names.Add(clip.name))
                    throw new InvalidDataException($"Give each clip in {model} a unique name. Check '{clip.name}'.");
                if (!clip.humanMotion || !float.IsFinite(clip.length) || clip.length < 0 ||
                    !float.IsFinite(clip.frameRate) || clip.frameRate <= 0)
                    throw new InvalidDataException($"Check Humanoid motion, duration and frame rate for {model}/{clip.name}.");

                yield return new Entry
                {
                    model = model,
                    name = clip.name,
                    seconds = clip.length,
                    framesPerSecond = clip.frameRate,
                    loop = clip.isLooping
                };
            }

            var settings = importer.clipAnimations;
            if (names.Count == 0 || settings.Length != names.Count || !names.SetEquals(settings.Select(clip => clip.name)))
                throw new InvalidDataException($"Check the take names and reimport {model}. Imported clips differ from its animation settings.");
        }
    }
}
