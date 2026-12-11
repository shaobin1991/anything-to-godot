import json
from pathlib import Path
import tempfile
import unittest
from test_cli import ROOT
import sys

sys.path.insert(0, str(ROOT / "src"))

from anything_to_godot.creator_prefabs import PrefabReader


class CreatorPrefabTests(unittest.TestCase):
    def test_instances_preserve_independent_overrides_and_component_references(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            library = project / "library"
            library.mkdir()
            base = "11111111-1111-1111-1111-111111111111"
            scene = "22222222-2222-2222-2222-222222222222"
            documents = {
                base: [
                    {"__type__": "cc.Prefab", "data": {"__id__": 1}},
                    {"__type__": "cc.Node", "_name": "base", "_children": [], "_components": [{"__id__": 3}], "_prefab": {"__id__": 2}},
                    {"fileId": "root"},
                    {"__type__": "Example", "node": {"__id__": 1}, "speed": 1, "__prefab": {"__id__": 4}},
                    {"fileId": "component"},
                ],
                scene: [
                    {"__type__": "cc.SceneAsset", "scene": {"__id__": 1}},
                    {"__type__": "cc.Scene", "_name": "scene", "_children": [{"__id__": 2}, {"__id__": 3}]},
                    {"__type__": "cc.Node", "_prefab": {"__id__": 4}},
                    {"__type__": "cc.Node", "_prefab": {"__id__": 5}},
                    {"fileId": "root", "asset": {"__uuid__": base}, "instance": {"__id__": 6}},
                    {"fileId": "root", "asset": {"__uuid__": base}, "instance": {"__id__": 7}},
                    {"propertyOverrides": [{"__id__": 8}]},
                    {"propertyOverrides": [{"__id__": 9}]},
                    {"targetInfo": {"__id__": 10}, "propertyPath": ["speed"], "value": 5},
                    {"targetInfo": {"__id__": 10}, "propertyPath": ["speed"], "value": 9},
                    {"localID": ["component"]},
                ],
            }
            for uuid, document in documents.items():
                path = library / uuid[:2] / (uuid + ".json")
                path.parent.mkdir(exist_ok=True)
                path.write_text(json.dumps(document), encoding="utf-8")
            reader = PrefabReader(project, library, {}, {"Example": "Example.ts"})
            tree = reader.expand(scene)
            self.assertEqual([n["components"][0]["properties"]["speed"] for n in tree["children"]], [5, 9])
            self.assertEqual(reader.expand(base)["components"][0]["properties"]["speed"], 1)
            self.assertEqual(tree["children"][0]["components"][0]["script"], "Example.ts")
            documents[scene][8]["targetInfo"] = {"__id__": 11}
            documents[scene].append({"localID": ["missing"]})
            (library / scene[:2] / (scene + ".json")).write_text(json.dumps(documents[scene]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing prefab target"):
                PrefabReader(project, library, {}, {}).expand(scene)

    def test_cycles_are_reported(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            uuid = "33333333-3333-3333-3333-333333333333"
            document = [{"data": {"__id__": 1}}, {"__type__": "cc.Node", "_children": [{"__id__": 1}]}]
            path = project / "33" / (uuid + ".json")
            path.parent.mkdir()
            path.write_text(json.dumps(document), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Cyclic"):
                PrefabReader(project, project, {}, {}).expand(uuid)


if __name__ == "__main__":
    unittest.main()
