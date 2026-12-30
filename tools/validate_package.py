import json
import os
import re
import sys
from collections import Counter

PACKAGE = "com.humanoid.clips"
GITHUB_WARN_BYTES = 50 * 1024 * 1024
LOOP_SUFFIX = "_Loop"
POSE_CLIP = "A_TPose"
ROOT_FLAGS = (
    "loopBlendOrientation",
    "loopBlendPositionY",
    "loopBlendPositionXZ",
    "keepOriginalOrientation",
    "keepOriginalPositionY",
    "keepOriginalPositionXZ",
)
ALLOWED_REFERENCES = {"UnityEngine.TestRunner", "UnityEditor.TestRunner"}
GUID = re.compile(r"^guid: ([0-9a-f]{32})$", re.M)
SEMVER = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")
TAKE = re.compile(rb"([A-Za-z0-9_|.\- ]+)\x00\x01AnimStack")


def hidden(name):
    return name.startswith(".") or name.endswith("~")


def load_json(path, errors):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        errors.append(f"{path}: not valid JSON ({e})")
        return None


def check_meta_pairs(root, errors):
    guids = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not hidden(d))
        names = set(files) | set(dirs)
        for name in sorted(names):
            path = os.path.join(folder, name)
            if name.endswith(".meta"):
                asset = name[: -len(".meta")]
                if asset not in names:
                    errors.append(f"{path}: meta file has no asset")
                with open(path, encoding="utf-8") as f:
                    match = GUID.search(f.read())
                if match is None:
                    errors.append(f"{path}: no 32-digit hex guid")
                    continue
                guid = match.group(1)
                if guid in guids:
                    errors.append(f"{path}: guid {guid} also used by {guids[guid]}")
                guids[guid] = path
            elif not hidden(name) and name + ".meta" not in names:
                errors.append(f"{path}: no .meta file; Unity ignores it in an immutable package")


def check_manifest(root, errors):
    manifest = load_json(os.path.join(root, "package.json"), errors)
    if manifest is None:
        return None
    for key in ("name", "version", "displayName", "description", "unity", "license"):
        if not isinstance(manifest.get(key), str) or not manifest[key]:
            errors.append(f"package.json: missing {key}")
    if manifest.get("name") != PACKAGE:
        errors.append(f"package.json: name is {manifest.get('name')!r}, expected {PACKAGE!r}")
    if not SEMVER.match(str(manifest.get("version", ""))):
        errors.append(f"package.json: version {manifest.get('version')!r} is not semver")
    if manifest.get("dependencies", {}) != {}:
        errors.append("package.json: this package must depend on no other package")
    return manifest


def check_asmdefs(root, errors):
    names = set()
    asmdefs = []
    local_guids = Counter()
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not hidden(d))
        for name in sorted(files):
            if name.endswith(".asmdef"):
                path = os.path.join(folder, name)
                data = load_json(path, errors)
                if not isinstance(data, dict):
                    errors.append(f"{path}: assembly definition must be a JSON object")
                    continue
                asmdefs.append((path, data))
                assembly = data.get("name")
                if not isinstance(assembly, str) or not assembly.startswith("HumanoidClips."):
                    errors.append(f"{path}: assembly name must start with HumanoidClips.")
                    continue
                if assembly in names:
                    errors.append(f"{path}: duplicate assembly name {assembly}")
                if os.path.relpath(folder, root).split(os.sep) != [assembly]:
                    errors.append(f"{path}: assembly must be in a matching package root folder")
                    continue
                if data.get("includePlatforms") != ["Editor"]:
                    errors.append(f"{path}: must be Editor-only; the package has no runtime code")
                    continue
                names.add(assembly)
                if os.path.isfile(path + ".meta"):
                    with open(path + ".meta", encoding="utf-8") as f:
                        fields = [line for line in f if line.startswith("guid:")]
                    if len(fields) > 1:
                        errors.append(f"{path}.meta: multiple guid fields")
                    elif fields and (match := GUID.match(fields[0])):
                        local_guids["GUID:" + match.group(1)] += 1
    for path, data in asmdefs:
        studio_adapter = (
            os.path.relpath(path, root).replace(os.sep, "/") == "HumanoidClips.Studio.Editor/HumanoidClips.Studio.Editor.asmdef"
            and data.get("name") == "HumanoidClips.Studio.Editor"
            and data.get("autoReferenced") is False
            and data.get("defineConstraints") == ["STUDIO_AUTHORING"]
            and data.get("versionDefines") == [
                {"name": "com.iafahim.studio.editor", "expression": "0.1.0", "define": "STUDIO_AUTHORING"}
            ]
        )
        references = data.get("references", [])
        if not isinstance(references, list) or not all(isinstance(ref, str) for ref in references):
            errors.append(f"{path}: references must be a list of strings")
            references = []
        guid_only = all(ref.startswith("GUID:") for ref in references)
        for reference in references:
            if studio_adapter and reference == "Studio.Authoring.Editor":
                continue
            if guid_only and local_guids[reference] == 1:
                continue
            if reference not in names and reference not in ALLOWED_REFERENCES:
                errors.append(f"{path}: references {reference}, outside this package")
        if data.get("allowUnsafeCode"):
            errors.append(f"{path}: unsafe code is not allowed")
        if "Tests" in str(data.get("name")):
            if "UNITY_INCLUDE_TESTS" not in data.get("defineConstraints", []):
                errors.append(f"{path}: test assembly needs UNITY_INCLUDE_TESTS")
            if data.get("autoReferenced", True):
                errors.append(f"{path}: test assembly must not be auto-referenced")


def strip_strings(source):
    out = []
    i = 0
    n = len(source)
    while i < n:
        c = source[i]
        if c == "@" and i + 1 < n and source[i + 1] == '"':
            j = i + 2
            while j < n:
                if source[j] == '"' and j + 1 < n and source[j + 1] == '"':
                    j += 2
                elif source[j] == '"':
                    break
                else:
                    j += 1
            out.append('""')
            i = j + 1
        elif c in "\"'":
            j = i + 1
            while j < n and source[j] != c and source[j] != "\n":
                j += 2 if source[j] == "\\" else 1
            out.append(c + c)
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def check_sources(root, errors):
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not hidden(d))
        for name in sorted(files):
            if not name.endswith(".cs"):
                continue
            path = os.path.join(folder, name)
            with open(path, encoding="utf-8") as f:
                code = strip_strings(f.read())
            for number, line in enumerate(code.splitlines(), 1):
                if "//" in line or "/*" in line:
                    errors.append(f"{path}:{number}: code comment")


def meta_value(block, key):
    match = re.search(r"^\s*" + re.escape(key) + r": (.*)$", block, re.M)
    return match.group(1).strip() if match else None


def loop_time_matches(clip, loops):
    values = re.findall(r"^[ \t]*loopTime:(.*)$", clip, re.M)
    if not values:
        return not loops
    expected = "1" if loops else "0"
    return len(values) == 1 and re.fullmatch(r"[ \t]+" + expected + r"[ \t]*", values[0]) is not None


def check_models(root, errors):
    models = os.path.join(root, "Models")
    clips_by_model = {}
    for name in sorted(os.listdir(models)):
        if not name.lower().endswith(".fbx"):
            continue
        path = os.path.join(models, name)
        meta_path = path + ".meta"
        if not os.path.exists(meta_path):
            continue
        with open(meta_path, encoding="utf-8") as f:
            meta = f.read()
        for key, expected in (("animationType", "3"), ("avatarSetup", "1"), ("bakeAxisConversion", "1")):
            if meta_value(meta, key) != expected:
                errors.append(f"{meta_path}: {key} is {meta_value(meta, key)}, expected {expected}")
        with open(path, "rb") as f:
            takes = {m.group(1).decode("ascii") for m in TAKE.finditer(f.read())}
        if takes and meta_value(meta, "importAnimation") != "1":
            errors.append(f"{meta_path}: importAnimation is {meta_value(meta, 'importAnimation')}, expected 1")
        clips = meta.split("    - serializedVersion: 16\n")[1:]
        meta_takes = set()
        names = []
        for clip in clips:
            clip_name = meta_value(clip, "name")
            take = meta_value(clip, "takeName")
            names.append(clip_name)
            meta_takes.add(take)
            if take is None or take.split("|")[-1] != clip_name:
                errors.append(f"{meta_path}: clip {clip_name} is not named after its take {take}")
            if not loop_time_matches(clip, clip_name.endswith(LOOP_SUFFIX)):
                errors.append(f"{meta_path}: clip {clip_name} loopTime does not match its {LOOP_SUFFIX} suffix")
            for flag in ROOT_FLAGS:
                if meta_value(clip, flag) != "1":
                    errors.append(f"{meta_path}: clip {clip_name} {flag} is not 1; root motion is not baked into the pose")
        if len(set(names)) != len(names):
            errors.append(f"{meta_path}: duplicate clip names")
        for take in sorted(takes - meta_takes):
            errors.append(f"{path}: take {take} has no clip in the meta file")
        for take in sorted(meta_takes - takes):
            errors.append(f"{meta_path}: take {take} is not in the model")
        clips_by_model[name] = names
    return clips_by_model


def check_sizes(repo, errors):
    for folder, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            path = os.path.join(folder, name)
            if os.path.getsize(path) > GITHUB_WARN_BYTES:
                errors.append(f"{path}: over 50 MB; GitHub warns and Git URL installs slow down")


def check_clip_count(root, manifest, clips_by_model, errors):
    animations = {n for names in clips_by_model.values() for n in names if n != POSE_CLIP}
    count = str(len(animations))
    claims = [("package.json description", manifest.get("description", "") if manifest else "")]
    readme = os.path.join(root, "README.md")
    if os.path.exists(readme):
        with open(readme, encoding="utf-8") as f:
            paragraphs = f.read().split("\n\n")
        claims.append((readme, paragraphs[1] if len(paragraphs) > 1 else ""))
    for where, text in claims:
        stated = re.findall(r"\b(\d+) (?:animation )?clips\b", text)
        for number in stated:
            if number != count:
                errors.append(f"{where}: says {number} clips, the models hold {count} (not counting {POSE_CLIP})")
    if os.path.exists(readme):
        with open(readme, encoding="utf-8") as f:
            rows = [line for line in f.read().splitlines() if line.startswith("| `Models/")]
        for row in rows:
            model = re.match(r"\| `Models/([^`]+)`", row).group(1)
            if model not in clips_by_model:
                errors.append(f"{readme}: table lists Models/{model}, which is not in the package")
                continue
            held = str(len([n for n in clips_by_model[model] if n != POSE_CLIP]))
            for number in re.findall(r"\b(\d+) (?:more|clips)\b", row):
                if number != held:
                    errors.append(f"{readme}: row for {model} says {number} clips, it holds {held} (not counting {POSE_CLIP})")


def validate(repo):
    errors = []
    root = os.path.join(repo, PACKAGE)
    check_meta_pairs(root, errors)
    manifest = check_manifest(root, errors)
    check_asmdefs(root, errors)
    check_sources(root, errors)
    clips_by_model = check_models(root, errors)
    check_sizes(repo, errors)
    check_clip_count(root, manifest, clips_by_model, errors)
    return errors, clips_by_model


def main(argv):
    repo = os.path.abspath(argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    errors, clips_by_model = validate(repo)
    for error in errors:
        print(error)
    clips = sum(len(v) for v in clips_by_model.values())
    print(f"{len(errors)} problems; {len(clips_by_model)} models, {clips} clips checked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
