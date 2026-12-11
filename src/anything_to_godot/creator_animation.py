"""Bake the unweighted scalar channels used by Creator 3.3 transform/color tracks."""

import bisect
import copy
import math


def evaluate_curve(curve: dict, time: float) -> float:
    times, keys = curve["_times"], curve["_values"]
    if not times or len(times) != len(keys):
        raise ValueError("Animation curve needs matching nonempty times and values.")
    if any(not math.isfinite(t) for t in times) or any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("Animation times must be finite and strictly increasing.")
    if curve.get("preExtrapolation", 1) != 1 or curve.get("postExtrapolation", 1) != 1:
        raise ValueError("Only clamped curve extrapolation is supported.")
    for key in keys:
        if key.get("tangentWeightMode", 0) or key.get("easingMethod", 0):
            raise ValueError("Weighted tangents and nonlinear easing require an explicit rule.")
        if key.get("interpolationMode", 0) not in (0, 1, 2):
            raise ValueError("Unknown interpolation mode.")
        if not all(math.isfinite(key.get(field, 0)) for field in ("value", "leftTangent", "rightTangent")):
            raise ValueError("Non-finite animation value.")
    if not math.isfinite(time):
        raise ValueError("Non-finite animation time.")
    if time <= times[0]:
        return keys[0]["value"]
    if time >= times[-1]:
        return keys[-1]["value"]
    index = bisect.bisect_right(times, time) - 1
    before, after = keys[index], keys[index + 1]
    span = times[index + 1] - times[index]
    fraction = (time - times[index]) / span
    mode = before.get("interpolationMode", 0)
    if mode == 1:
        return before["value"]
    if mode == 0:
        return before["value"] * (1 - fraction) + after["value"] * fraction
    t2, t3 = fraction * fraction, fraction * fraction * fraction
    return ((2 * t3 - 3 * t2 + 1) * before["value"]
            + (t3 - 2 * t2 + fraction) * span * before.get("rightTangent", 0)
            + (-2 * t3 + 3 * t2) * after["value"]
            + (t3 - t2) * span * after.get("leftTangent", 0))


def bake_clip(document: list, rate: int = 60) -> dict:
    root = document[0]
    if root.get("__type__") != "cc.AnimationClip" or root.get("wrapMode") not in (1, 2):
        raise ValueError("Only normal and looping Creator animation clips are supported.")
    duration = root["_duration"]
    if not math.isfinite(duration) or duration <= 0 or duration > 3600 or type(rate) is not int or not 1 <= rate <= 240:
        raise ValueError("Invalid animation bake duration/rate.")

    def dereference(ref):
        index = ref["__id__"]
        if type(index) is not int or not 0 <= index < len(document):
            raise ValueError("Invalid animation local reference.")
        return document[index]

    times = [i / rate for i in range(math.ceil(duration * rate))] + [duration]
    tracks = []
    for ref in root.get("_tracks", []):
        track = dereference(ref)
        if track["__type__"] not in ("cc.animation.VectorTrack", "cc.animation.ColorTrack"):
            raise ValueError("Only vector and color animation tracks are supported.")
        path = dereference(track["_binding"]["path"])["_paths"]
        hierarchy = ""
        for part in path[:-1]:
            part = dereference(part)
            if part["__type__"] == "cc.animation.HierarchyPath":
                hierarchy = part["path"]
            elif part["__type__"] != "cc.animation.ComponentPath" or part["component"] != "cc.Sprite":
                raise ValueError("Unsupported animation binding.")
        property_name = path[-1]
        if property_name not in ("position", "scale", "eulerAngles", "color"):
            raise ValueError(f"Unsupported animated property: {property_name}")
        dimensions = 4 if property_name == "color" else int(track.get("_nComponents", 3))
        for axis, channel in enumerate(track["_channels"][:dimensions]):
            curve = dereference(dereference(channel)["_curve"])
            if not curve["_times"]:
                continue
            tracks.append({"node": hierarchy, "property": property_name, "axis": axis,
                           "times": times, "values": [evaluate_curve(curve, time) for time in times],
                           "native_bezier": all(key.get("interpolationMode", 0) in (0, 2) for key in curve["_values"]),
                           "source_curve": copy.deepcopy(curve)})
    return {"name": root["_name"], "duration": duration, "speed": root.get("speed", 1),
            "loop": root["wrapMode"] == 2, "bake_rate": rate, "tracks": tracks}
