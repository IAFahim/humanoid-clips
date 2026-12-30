import io
import json
import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

import validate_package as vp

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOURCE = os.path.join(REPO, vp.PACKAGE)


class ValidatePackageTests(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.root = os.path.join(self.repo, vp.PACKAGE)
        for folder, dirs, files in os.walk(SOURCE):
            target = os.path.join(self.root, os.path.relpath(folder, SOURCE))
            os.makedirs(target, exist_ok=True)
            for name in files:
                src = os.path.join(folder, name)
                dst = os.path.join(target, name)
                if name.lower().endswith(".fbx"):
                    os.symlink(src, dst)
                else:
                    shutil.copyfile(src, dst)

    def tearDown(self):
        shutil.rmtree(self.repo)

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def errors(self):
        return vp.validate(self.repo)[0]

    def assertFlags(self, fragment):
        errors = self.errors()
        self.assertTrue(any(fragment in e for e in errors), f"{fragment!r} not in {errors}")

    def edit(self, relative, old, new, count=1):
        path = self.path(*relative.split("/"))
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(old, new, count))

    def test_the_package_as_committed_is_clean(self):
        errors, clips = vp.validate(REPO)
        self.assertEqual(errors, [])
        self.assertEqual(sorted(clips), ["Mannequin_F.fbx", "UAL1_Standard.fbx", "UAL2_Standard.fbx"])
        self.assertEqual(sum(len(v) for v in clips.values()), 86)

    def test_the_mirror_is_clean(self):
        self.assertEqual(self.errors(), [])

    def test_a_file_without_meta_is_flagged(self):
        with open(self.path("CHANGELOG.md"), "w", encoding="utf-8") as f:
            f.write("x\n")
        self.assertFlags("CHANGELOG.md: no .meta file")

    def test_a_folder_without_meta_is_flagged(self):
        os.makedirs(self.path("Samples"))
        self.assertFlags("Samples: no .meta file")

    def test_hidden_and_tilde_entries_need_no_meta(self):
        os.makedirs(self.path("Samples~"))
        with open(self.path(".DS_Store"), "w", encoding="utf-8") as f:
            f.write("x")
        self.assertEqual(self.errors(), [])

    def test_an_orphan_meta_is_flagged(self):
        os.remove(self.path("README.md"))
        self.assertFlags("README.md.meta: meta file has no asset")

    def test_a_duplicate_guid_is_flagged(self):
        with open(self.path("README.md.meta"), encoding="utf-8") as f:
            guid = vp.GUID.search(f.read()).group(1)
        with open(self.path("LICENSE.md.meta"), encoding="utf-8") as f:
            other = vp.GUID.search(f.read()).group(1)
        self.edit("LICENSE.md.meta", other, guid)
        self.assertFlags("also used by")

    def test_a_loop_clip_that_does_not_loop_is_flagged(self):
        meta = "Models/UAL1_Standard.fbx.meta"
        path = self.path(*meta.split("/"))
        with open(path, encoding="utf-8") as f:
            text = f.read()
        start = text.index("name: Idle_Loop\n")
        at = text.index("loopTime: 1", start)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text[:at] + "loopTime: 0" + text[at + len("loopTime: 1"):])
        self.assertFlags("clip Idle_Loop loopTime does not match")

    def test_a_nonloop_clip_rejects_noncanonical_explicit_loop_time(self):
        path = self.path("Models", "UAL1_Standard.fbx.meta")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        start = text.index("name: Roll\n")
        line = "      loopTime: 0\n"
        at = text.index(line, start, text.index("    - serializedVersion:", start))
        for value in (" 2", " -1", " 1", "", "\t2", " 0\n      loopTime: 2"):
            replacement = f"      loopTime:{value}\n"
            with self.subTest(replacement=replacement):
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text[:at] + replacement + text[at + len(line):])
                try:
                    self.assertEqual(self.errors(), [f"{path}: clip Roll loopTime does not match its _Loop suffix"])
                finally:
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text[:at] + text[at + len(line):])
        try:
            self.assertEqual(self.errors(), [])
        finally:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        self.assertEqual(self.errors(), [])

    def test_a_clip_with_root_motion_is_flagged(self):
        self.edit("Models/UAL2_Standard.fbx.meta", "keepOriginalPositionXZ: 1", "keepOriginalPositionXZ: 0")
        self.assertFlags("keepOriginalPositionXZ is not 1")

    def test_a_clip_renamed_away_from_its_take_is_flagged(self):
        self.edit("Models/UAL1_Standard.fbx.meta", "name: Roll\n", "name: Tumble\n")
        self.assertFlags("clip Tumble is not named after its take")

    def test_a_take_missing_from_the_model_is_flagged(self):
        self.edit("Models/UAL1_Standard.fbx.meta", "takeName: Armature|Roll\n", "takeName: Armature|Roll2\n")
        self.assertFlags("take Armature|Roll2 is not in the model")

    def test_disabled_animation_import_on_either_library_is_flagged(self):
        for model in ("UAL1_Standard.fbx", "UAL2_Standard.fbx"):
            with self.subTest(model=model):
                meta = f"Models/{model}.meta"
                self.edit(meta, "importAnimation: 1", "importAnimation: 0")
                try:
                    errors = self.errors()
                    self.assertEqual(len(errors), 1)
                    self.assertIn(f"{model}.meta: importAnimation is 0, expected 1", errors[0])
                finally:
                    self.edit(meta, "importAnimation: 0", "importAnimation: 1")

    def test_missing_animation_import_on_each_library_is_flagged(self):
        for model in ("UAL1_Standard.fbx", "UAL2_Standard.fbx"):
            with self.subTest(model=model):
                meta = f"Models/{model}.meta"
                self.edit(meta, "importAnimation: 1", "importAnimationRemoved: 1")
                try:
                    errors = self.errors()
                    self.assertEqual(len(errors), 1)
                    self.assertIn(f"{model}.meta: importAnimation is None, expected 1", errors[0])
                finally:
                    self.edit(meta, "importAnimationRemoved: 1", "importAnimation: 1")

    def test_animation_import_may_be_disabled_on_the_nonanimated_mannequin(self):
        self.edit("Models/Mannequin_F.fbx.meta", "importAnimation: 1", "importAnimation: 0")
        errors, clips = vp.validate(self.repo)
        self.assertEqual(errors, [])
        self.assertEqual(clips["Mannequin_F.fbx"], [])
        self.assertEqual(sum(len(v) for v in clips.values()), 86)

    def test_a_generic_rig_is_flagged(self):
        self.edit("Models/Mannequin_F.fbx.meta", "animationType: 3", "animationType: 2")
        self.assertFlags("animationType is 2, expected 3")

    def test_a_code_comment_is_flagged(self):
        self.edit("HumanoidClips.Editor/HumanoidClipsImport.cs", "using System;", "using System; // why")
        self.assertFlags("HumanoidClipsImport.cs:1: code comment")

    def test_slashes_inside_strings_are_not_comments(self):
        self.edit("HumanoidClips.Editor/HumanoidClipsImport.cs", '"_Loop"', '"//_Loop/*"')
        self.assertEqual(self.errors(), [])

    def test_a_reference_to_another_library_is_flagged(self):
        path = self.path("HumanoidClips.Editor", "HumanoidClips.Editor.asmdef")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        data["references"] = ["SA.Unity"]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        self.assertFlags("references SA.Unity, outside this package")

    def assembly_errors(self, overrides):
        def read(path, **kwargs):
            if path in overrides:
                return io.StringIO(overrides[path])
            return open(path, **kwargs)

        errors = []
        with patch.object(vp, "open", read, create=True):
            vp.check_asmdefs(self.root, errors)
        return errors

    def test_a_local_editor_assembly_may_reference_another_by_guid(self):
        assembly = self.path("HumanoidClips.Tests", "HumanoidClips.Tests.asmdef")
        editor = self.path("HumanoidClips.Editor", "HumanoidClips.Editor.asmdef.meta")
        with open(assembly, encoding="utf-8") as f:
            data = json.load(f)
        with open(editor, encoding="utf-8") as f:
            meta = f.read()
        reference = "GUID:" + vp.GUID.search(meta).group(1)

        def set_references(references, overrides=None):
            contents = json.dumps(dict(data, references=references))
            return self.assembly_errors({assembly: contents, **(overrides or {})})

        self.assertEqual(set_references(["HumanoidClips.Editor"]), [])
        self.assertEqual(set_references([reference]), [])
        errors = []
        vp.check_meta_pairs(self.root, errors)
        self.assertEqual(errors, [])
        with open(self.path("README.md.meta"), encoding="utf-8") as f:
            asset = "GUID:" + vp.GUID.search(f.read()).group(1)
        for unknown in ("GUID:" + "f" * 32, reference[:-1], asset):
            with self.subTest(reference=unknown):
                self.assertEqual(set_references([unknown]), [f"{assembly}: references {unknown}, outside this package"])
        self.assertEqual(set_references([reference, "UnityEditor.TestRunner"]),
                         [f"{assembly}: references {reference}, outside this package"])

        outside = f"{assembly}: references {reference}, outside this package"
        self.assertEqual(set_references([reference], {assembly + ".meta": meta}), [outside])
        with self.subTest(duplicate_field=True):
            repeated = meta + vp.GUID.search(meta).group(0) + "\n"
            self.assertIn(outside, set_references([reference], {editor: repeated}))
        for invalid in (None, "", {reference: 1}, [None], [{}], [[]]):
            with self.subTest(references=invalid):
                self.assertEqual(set_references(invalid), [f"{assembly}: references must be a list of strings"])
        self.assertEqual(set_references([reference]), [])

    def test_local_assemblies_require_matching_root_folders(self):
        folder = self.path("HumanoidClips.Tests")
        assembly = os.path.join(folder, "HumanoidClips.Tests.asmdef")
        with open(assembly, encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(self.assembly_errors({assembly: "[]"}), [f"{assembly}: assembly definition must be a JSON object"])
        layout = "assembly must be in a matching package root folder"
        for name in ("HumanoidClips.Other", [], {}):
            with self.subTest(name=name):
                reason = layout if isinstance(name, str) else "assembly name must start with HumanoidClips."
                errors = self.assembly_errors({assembly: json.dumps(dict(data, name=name))})
                self.assertEqual(errors, [f"{assembly}: {reason}"])
        parent = self.path("HumanoidClips.Editor")
        shutil.move(folder, parent)
        shutil.move(folder + ".meta", parent)
        self.assertFlags(layout)

    def test_only_the_guarded_studio_adapter_can_reference_authoring(self):
        errors = []
        vp.check_asmdefs(self.root, errors)
        self.assertEqual(errors, [])
        self.edit("HumanoidClips.Studio.Editor/HumanoidClips.Studio.Editor.asmdef", '"STUDIO_AUTHORING"', '"OTHER"')
        self.assertFlags("references Studio.Authoring.Editor, outside this package")

    def test_a_dependency_is_flagged(self):
        self.edit("package.json", '"dependencies": {}', '"dependencies": {"com.unity.timeline": "1.8.7"}')
        self.assertFlags("must depend on no other package")

    def test_a_wrong_clip_count_in_the_description_is_flagged(self):
        self.edit("package.json", "(84 clips)", "(85 clips)")
        self.assertFlags("says 85 clips, the models hold 84")

    def test_a_wrong_clip_count_in_the_readme_is_flagged(self):
        self.edit("README.md", "84 animation clips", "90 animation clips")
        self.assertFlags("says 90 clips, the models hold 84")

    def test_a_wrong_per_model_clip_count_in_the_readme_is_flagged(self):
        self.edit("README.md", "Male mannequin and 42 clips", "Male mannequin and 43 clips")
        self.assertFlags("row for UAL1_Standard.fbx says 43 clips, it holds 42")

    def test_a_readme_row_for_a_missing_model_is_flagged(self):
        self.edit("README.md", "`Models/Mannequin_F.fbx`", "`Models/Mannequin_M.fbx`")
        self.assertFlags("table lists Models/Mannequin_M.fbx, which is not in the package")


if __name__ == "__main__":
    unittest.main()
