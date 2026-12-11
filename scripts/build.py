"""Build Web2String ZIPs for the supported Minecraft Java data pack formats."""

import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DESCRIPTION = "Web2String by myzticdev - Craft string from cobwebs."
BUNDLE = "Web2String-myzticdev-All-Versions.zip"
STABLE_MAX_FORMAT = 129
OVERLAYS = (
    ("overlay_1_20_5", 41, 47, "stack"),
    ("overlay_1_21", 48, 56, "stack"),
    ("overlay_1_21_2", 57, STABLE_MAX_FORMAT, "strings"),
)


def json_bytes(value):
    return (json.dumps(value, indent=2) + "\n").encode("utf-8")


def recipe(schema):
    ingredient = "minecraft:cobweb"
    if schema != "strings":
        ingredient = {"item": ingredient}
    return {
        "type": "crafting_shapeless" if schema == "plain" else "minecraft:crafting_shapeless",
        "ingredients": [ingredient],
        "result": {
            ("id" if schema in {"stack", "strings"} else "item"): "minecraft:string",
            "count": 9,
        },
    }



def recipe_path(pack_format):
    directory = "recipe" if pack_format >= 48 else "recipes"
    return f"data/web2string/{directory}/string.json"


def pack_files(target, icon):
    pack_format = target["pack_format"]
    schema = target["schema"]
    metadata = {"pack": {"description": DESCRIPTION}}
    pack = metadata["pack"]
    files = {"pack.png": icon}

    if schema == "snapshot":
        # 26.4 snapshots 1–10 used formats 122.0 through 128.0.
        pack.update(min_format=[122, 0], max_format=[128, 0])
        schema = "strings"
    else:
        pack["pack_format"] = pack_format

    if schema == "modern":
        # Keep legacy metadata through 1.21.8 and the newer format fields for 1.21.9+.
        pack.update(
            supported_formats={"min_inclusive": 18, "max_inclusive": 81},
            min_format=[18, 0],
            max_format=[STABLE_MAX_FORMAT, 0],
        )
        entries = []
        for directory, low, high, overlay_schema in OVERLAYS:
            entries.append({
                "directory": directory,
                "formats": {"min_inclusive": low, "max_inclusive": high},
                "min_format": [low, 0],
                "max_format": [high, 0 if high == STABLE_MAX_FORMAT else 2147483647],
            })
            files[f"{directory}/{recipe_path(low)}"] = json_bytes(recipe(overlay_schema))
        metadata["overlays"] = {"entries": entries}
        schema = "legacy"

    files["pack.mcmeta"] = json_bytes(metadata)
    files[recipe_path(pack_format)] = json_bytes(recipe(schema))
    return files


def archive(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_STORED) as bundle:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, content)
    return output.getvalue()


def release_files():
    source = ROOT / "src"
    targets = json.loads((source / "targets.json").read_text(encoding="utf-8"))
    icon = (source / "pack.png").read_bytes()
    files = {
        f"Web2String-{target['range']}.zip": archive(pack_files(target, icon))
        for target in targets
    }
    files["SHA256SUMS.txt"] = "".join(
        f"{hashlib.sha256(content).hexdigest()}  {name}\n"
        for name, content in sorted(files.items())
    ).encode("ascii")
    files[BUNDLE] = archive(files)
    return files


if __name__ == "__main__":
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    files = release_files()
    for name, data in files.items():
        (dist / name).write_bytes(data)
    print(f"Built {len(files) - 2} datapack ZIPs, the all-versions bundle, and SHA256SUMS.txt.")
