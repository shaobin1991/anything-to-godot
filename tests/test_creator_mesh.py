"""Binary layout and winding need real bounds checks, not API-name replacement."""

import struct
import sys
import unittest
from test_cli import ROOT

sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.creator_mesh import decode_mesh


class CreatorMeshTests(unittest.TestCase):
    def mesh(self):
        positions = (0, 0, 0, 1, 0, 0, 0, 1, 0)
        binary = struct.pack("<9f3H", *positions, 0, 1, 2)
        metadata = {"__type__": "cc.Mesh", "_struct": {
            "primitives": [{"primitiveMode": 7, "vertexBundelIndices": [0], "indexView": {"offset": 36, "length": 6, "count": 3, "stride": 2}}],
            "vertexBundles": [{"view": {"offset": 0, "length": 36, "count": 3, "stride": 12}, "attributes": [{"name": "a_position", "format": 32}]}]}}
        return metadata, binary

    def test_decodes_positions_and_reverses_front_face_winding(self):
        metadata, binary = self.mesh()
        result = decode_mesh(metadata, binary)
        self.assertEqual(result["surfaces"][0]["vertices"], [0, 0, 0, 1, 0, 0, 0, 1, 0])
        self.assertEqual(result["surfaces"][0]["indices"], [0, 2, 1])
        self.assertEqual(result["verification"], "not_run")

    def test_rejects_truncated_buffers_invalid_indices_and_unknown_formats(self):
        metadata, binary = self.mesh()
        with self.assertRaises(ValueError):
            decode_mesh(metadata, binary[:-1])
        with self.assertRaisesRegex(ValueError, "indices"):
            decode_mesh(metadata, binary[:-2] + struct.pack("<H", 3))
        metadata["_struct"]["vertexBundles"][0]["attributes"][0]["format"] = 8
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            decode_mesh(metadata, binary)


if __name__ == "__main__":
    unittest.main()
