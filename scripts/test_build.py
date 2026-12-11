"""Check recipe compatibility and the downloadable ZIPs."""

import hashlib
import io
import json
import unittest
import zipfile

import build

LEGACY_FORMATS = {
    "1.13-1.13.2": 4,
    "1.14-1.14.4": 4,
    "1.15-1.16.1": 5,
    "1.16.2-1.16.5": 6,
    "1.17-1.17.1": 7,
    "1.18-1.18.1": 8,
    "1.18.2": 9,
    "1.19-1.19.3": 10,
    "1.19.4": 12,
    "1.20-1.20.1": 15,
}
MODERN = "1.20.2-26.4"
SNAPSHOT = "26.4-snapshot-1-10"


def unpack(content):
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        if archive.testzip() is not None:
            raise AssertionError("Corrupt ZIP")
        return {name: archive.read(name) for name in archive.namelist()}


class TestBuild(unittest.TestCase):
    def setUp(self):
        self.files = build.release_files()

    def pack(self, version):
        return unpack(self.files[f"Web2String-{version}.zip"])

    def check_recipe(self, recipe, *, ingredient_objects, result_key, serializer):
        self.assertEqual(recipe["type"], serializer)
        ingredient = "minecraft:cobweb"
        if ingredient_objects:
            ingredient = {"item": ingredient}
        self.assertEqual(recipe["ingredients"], [ingredient])
        self.assertEqual(recipe["result"], {result_key: "minecraft:string", "count": 9})
        self.assertIs(type(recipe["result"]["count"]), int)

    def test_legacy_packs(self):
        for version, pack_format in LEGACY_FORMATS.items():
            with self.subTest(version=version):
                pack = self.pack(version)
                path = "data/web2string/recipes/string.json"
                self.assertEqual(set(pack), {"pack.mcmeta", "pack.png", path})
                self.assertEqual(json.loads(pack["pack.mcmeta"])["pack"]["pack_format"], pack_format)
                serializer = "crafting_shapeless" if version.startswith("1.13") else "minecraft:crafting_shapeless"
                self.check_recipe(json.loads(pack[path]), ingredient_objects=True,
                                  result_key="item", serializer=serializer)

    def test_modern_overlays(self):
        files = self.pack(MODERN)
        metadata = json.loads(files["pack.mcmeta"])
        self.assertEqual(metadata["pack"]["pack_format"], 18)
        self.assertEqual(metadata["pack"]["supported_formats"], {"min_inclusive": 18, "max_inclusive": 81})
        self.assertEqual(metadata["pack"]["min_format"], [18, 0])
        self.assertEqual(metadata["pack"]["max_format"], [129, 0])
        for pack_format in range(18, 130):
            with self.subTest(pack_format=pack_format):
                active = {path: contents for path, contents in files.items() if path.startswith("data/")}
                matching = []
                for entry in metadata["overlays"]["entries"]:
                    formats = entry["formats"]
                    self.assertEqual(entry["min_format"], [formats["min_inclusive"], 0])
                    self.assertEqual(entry["max_format"][0], formats["max_inclusive"])
                    if formats["min_inclusive"] <= pack_format <= formats["max_inclusive"]:
                        matching.append(entry)
                        prefix = entry["directory"] + "/"
                        active.update({p.removeprefix(prefix): v for p, v in files.items() if p.startswith(prefix)})
                self.assertEqual(len(matching), int(pack_format >= 41))
                folder = "recipes" if pack_format < 48 else "recipe"
                recipes = {p: data for p, data in active.items() if f"/{folder}/" in p}
                path = f"data/web2string/{folder}/string.json"
                self.assertEqual(set(recipes), {path})
                self.check_recipe(json.loads(recipes[path]), ingredient_objects=pack_format < 57,
                                  result_key="item" if pack_format < 41 else "id",
                                  serializer="minecraft:crafting_shapeless")
        self.assertEqual(metadata["overlays"]["entries"][-1]["max_format"], [129, 0])

    def test_snapshot_pack(self):
        files = self.pack(SNAPSHOT)
        path = "data/web2string/recipe/string.json"
        self.assertEqual(set(files), {"pack.mcmeta", "pack.png", path})
        metadata = json.loads(files["pack.mcmeta"])["pack"]
        self.assertEqual(metadata["min_format"], [122, 0])
        self.assertEqual(metadata["max_format"], [128, 0])
        self.assertNotIn("pack_format", metadata)
        self.check_recipe(json.loads(files[path]), ingredient_objects=False,
                          result_key="id", serializer="minecraft:crafting_shapeless")

    def test_bundle_checksums_and_reproducibility(self):
        packs = {f"Web2String-{version}.zip" for version in (*LEGACY_FORMATS, MODERN, SNAPSHOT)}
        bundle = unpack(self.files[build.BUNDLE])
        self.assertEqual(set(bundle), packs | {"SHA256SUMS.txt"})
        self.assertEqual(bundle, {name: self.files[name] for name in bundle})
        expected = [f"{hashlib.sha256(bundle[name]).hexdigest()}  {name}" for name in sorted(packs)]
        self.assertEqual(bundle["SHA256SUMS.txt"].decode("ascii").splitlines(), expected)
        for name in packs:
            self.assertTrue(unpack(bundle[name])["pack.png"].startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(self.files, build.release_files())
