"""Decode the explicit uncompressed float/static-mesh subset of Creator 3.3 data."""

import math
import struct

FORMATS = {21: 2, 32: 3, 44: 4}  # Creator 3.3 GFX: RG32F, RGB32F, RGBA32F.
ATTRIBUTES = {"a_position": (32, "vertices"), "a_normal": (32, "normals"),
              "a_texCoord": (21, "uv"), "a_texCoord1": (21, "uv2"),
              "a_tangent": (44, "tangents"), "a_color": (44, "colors")}


def decode_mesh(metadata: dict, buffer: bytes) -> dict:
    if metadata.get("__type__") != "cc.Mesh":
        raise ValueError("Expected a Creator cc.Mesh asset.")
    layout = metadata.get("_struct", {})
    bundles = layout.get("vertexBundles", [])

    def view(spec: dict, allowed_strides=None):
        values = [spec.get(key) for key in ["offset", "length", "count", "stride"]]
        if any(type(value) is not int or value < 0 for value in values):
            raise ValueError("Invalid mesh buffer view.")
        offset, length, count, stride = values
        if not stride or length != count * stride or offset + length > len(buffer):
            raise ValueError("Mesh view exceeds its buffer or has inconsistent size.")
        if allowed_strides and stride not in allowed_strides:
            raise ValueError("Unsupported mesh index stride.")
        return offset, count, stride

    surfaces = []
    for primitive in layout.get("primitives", []):
        indices = primitive.get("vertexBundelIndices", [])
        if primitive.get("primitiveMode") != 7 or len(indices) != 1:
            raise ValueError("Only triangle lists with one vertex stream are supported.")
        index = indices[0]
        if type(index) is not int or not 0 <= index < len(bundles):
            raise ValueError("Invalid vertex bundle reference.")
        bundle = bundles[index]
        offset, count, stride = view(bundle["view"])
        if not count:
            raise ValueError("Empty mesh vertex stream.")
        surface = {}
        attribute_offset = 0
        for attribute in bundle.get("attributes", []):
            name = attribute.get("name")
            if name not in ATTRIBUTES or attribute.get("format") != ATTRIBUTES[name][0] or attribute.get("isNormalized", False):
                raise ValueError(f"Unsupported mesh attribute: {name}")
            size = FORMATS[attribute["format"]]
            key = ATTRIBUTES[name][1]
            if key in surface or attribute_offset + size * 4 > stride:
                raise ValueError("Duplicate or out-of-stride mesh attribute.")
            values = [number for vertex in range(count)
                      for number in struct.unpack_from("<" + "f" * size, buffer, offset + vertex * stride + attribute_offset)]
            if not all(math.isfinite(value) for value in values):
                raise ValueError("Mesh contains non-finite vertex data.")
            surface[key] = values
            attribute_offset += size * 4
        if "vertices" not in surface:
            raise ValueError("Mesh has no positions.")
        if "indexView" in primitive:
            index_offset, index_count, index_stride = view(primitive["indexView"], {1, 2, 4})
            code = {1: "B", 2: "H", 4: "I"}[index_stride]
            mesh_indices = list(struct.unpack_from("<" + code * index_count, buffer, index_offset))
        else:
            mesh_indices = list(range(count))
        if len(mesh_indices) % 3 or any(value >= count for value in mesh_indices):
            raise ValueError("Invalid triangle indices.")
        # Source front faces are counterclockwise; Godot ArrayMesh uses clockwise.
        surface["indices"] = [value for start in range(0, len(mesh_indices), 3)
                              for value in (mesh_indices[start], mesh_indices[start + 2], mesh_indices[start + 1])]
        surfaces.append(surface)
    if not surfaces:
        raise ValueError("Mesh contains no supported surfaces.")
    return {"schema_version": 1, "source_format": "Creator 3.3 static float mesh", "surfaces": surfaces,
            "winding": "reversed per triangle for Godot", "verification": "not_run"}
