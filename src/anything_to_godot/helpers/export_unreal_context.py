"""Executed by Unreal's Python commandlet in a disposable project copy."""

import json
import os
from pathlib import Path

import unreal


def object_path(value):
    return value.get_path_name() if value is not None else None


def vector(value):
    return [value.x, value.y, value.z]


def project_game_mode():
    settings = unreal.GameMapsSettings.get_game_maps_settings()
    reference = unreal.SystemLibrary.conv_soft_class_path_to_soft_class_ref(
        settings.get_editor_property("global_default_game_mode"))
    return unreal.SystemLibrary.conv_soft_class_reference_to_string(reference)


def game_mode_entry(world, project_default):
    override = object_path(world.get_world_settings().get_editor_property("default_game_mode"))
    selected = override or project_default
    result = {"map_override": override, "project_default": project_default, "selected_class": selected,
        "basis": "map-override" if override else "project-default", "class_references": {}}
    if selected:
        mode = unreal.load_class(None, selected)
        if mode is None:
            raise RuntimeError("Configured GameMode cannot be loaded: " + selected)
        defaults = unreal.get_default_object(mode)
        for name in ("hud_class", "player_controller_class", "default_pawn_class", "game_state_class"):
            result["class_references"][name] = object_path(defaults.get_editor_property(name))
    return result


def run():
    if os.environ.get("X2G_DISPOSABLE_PROJECT") != "1":
        raise RuntimeError("Use the disposable-copy launcher.")
    request = json.loads(Path(os.environ["X2G_CONTEXT_REQUEST"]).read_text(encoding="utf-8"))
    output = Path(request["output"])
    if output.exists():
        raise FileExistsError(output)
    registry = unreal.AssetRegistryHelpers.get_asset_registry()
    registry.search_all_assets(True)
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    options = unreal.AssetRegistryDependencyOptions(
        include_hard_package_references=True, include_soft_package_references=True)
    default_mode = project_game_mode()
    report = {"schema_version": 1, "engine": unreal.SystemLibrary.get_engine_version(),
        "behavior_verified": False, "maps": [], "gaps": [
            "Blueprint graphs, C++ function bodies and event execution order are not inspected or converted.",
            "Only loaded actors/components in selected maps and direct on-disk package dependencies are inspected; unloaded streaming/partition actors require separate inspection.",
            "Component properties are an explicit bounded subset, not a complete serialized field export.",
            "GameMode selection records map override/project fallback only; URL options, aliases, map prefixes and dedicated-server overrides require separate resolution."]}
    for map_path in request["maps"]:
        if not levels.load_level(map_path):
            raise RuntimeError("Unable to load map: " + map_path)
        entry = {"asset": map_path, "actors": [], "dependencies": sorted(str(p) for p in
            (registry.get_dependencies(map_path, options) or []))}
        world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        entry["game_mode"] = game_mode_entry(world, default_mode)
        for actor in sorted(actors.get_all_level_actors(), key=lambda a: a.get_path_name()):
            location, rotation, scale = actor.get_actor_location(), actor.get_actor_rotation(), actor.get_actor_scale3d()
            row = {"object_path": actor.get_path_name(), "label": actor.get_actor_label(),
                "class": actor.get_class().get_path_name(), "parent": object_path(actor.get_attach_parent_actor()),
                "location_cm": vector(location), "rotation_degrees": [rotation.pitch, rotation.yaw, rotation.roll],
                "scale": vector(scale), "tags": [str(tag) for tag in actor.tags], "components": []}
            for component in sorted(actor.get_components_by_class(unreal.ActorComponent), key=lambda c: c.get_path_name()):
                item = {"object_path": component.get_path_name(), "class": component.get_class().get_path_name(),
                    "properties": {}}
                if isinstance(component, unreal.SceneComponent):
                    item["parent_component"] = object_path(component.get_attach_parent())
                if isinstance(component, unreal.StaticMeshComponent):
                    item["properties"]["static_mesh"] = object_path(component.get_editor_property("static_mesh"))
                if isinstance(component, unreal.MeshComponent):
                    item["properties"]["materials"] = [object_path(component.get_material(i))
                        for i in range(component.get_num_materials())]
                if isinstance(component, unreal.LightComponent):
                    item["properties"]["intensity"] = component.get_editor_property("intensity")
                if isinstance(component, unreal.PointLightComponent):
                    item["properties"]["attenuation_radius_cm"] = component.get_editor_property("attenuation_radius")
                row["components"].append(item)
            entry["actors"].append(row)
        report["maps"].append(entry)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    run()
