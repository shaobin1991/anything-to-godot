using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

// Run only in a disposable project copy: loading scenes can execute editor callbacks.
public static class UnityMigrationContext
{
    [Serializable] public class Request { public string[] scenes; public string output; public int width, height; public bool ui, audio_pcm, build_settings_in_source; }
    [Serializable] public class Report
    {
        public int schema_version = 1;
        public string engine = Application.unityVersion;
        public bool behavior_verified = false;
        public List<SceneRecord> scenes = new List<SceneRecord>();
        public List<BuildSceneRecord> build_scenes = new List<BuildSceneRecord>();
        public List<AudioClipRecord> audio_clips = new List<AudioClipRecord>();
        public string build_settings_sha256;
        public bool build_settings_in_source;
        public List<string> gaps = new List<string>();
    }
    [Serializable] public class AudioClipRecord
    {
        public string asset, source_sha256, guid, local_id, build_target, platform, compression, load_type, sample_rate_setting;
        public string status = "unavailable", reason, file, sha256;
        public bool platform_override;
        public float quality;
        public int frames, channels, sample_rate;
    }
    [Serializable] public class BuildSceneRecord
    {
        public string asset, guid;
        public bool enabled;
        public int build_index;
    }
    [Serializable] public class SceneRecord
    {
        public string asset, sha256;
        public List<NodeRecord> nodes = new List<NodeRecord>();
        public List<ComponentRecord> components = new List<ComponentRecord>();
        public List<ComponentRecord> audio_sources = new List<ComponentRecord>();
        public List<Dependency> dependencies = new List<Dependency>();
        public List<SpriteRecord> sprites = new List<SpriteRecord>();
        public List<CameraRecord> cameras = new List<CameraRecord>();
        public UIContext ui;
    }
    [Serializable] public class NodeRecord
    {
        public string hierarchy, object_id, transform_id, parent_id;
        public bool active_self;
        public List<string> component_types = new List<string>();
    }
    [Serializable] public class ComponentRecord
    {
        public string hierarchy, object_id, type, script, script_guid, script_sha256, script_package;
        public int component_index;
        public bool enabled;
        public List<string> declared_callbacks = new List<string>();
        public List<Field> fields = new List<Field>();
    }
    [Serializable] public class Field
    {
        public string path, type, value, reference_id, reference_asset;
        public bool value_supported;
    }
    [Serializable] public class Dependency
    {
        public string asset, guid, sha256, package_name, package_version;
        public bool source_available;
        public List<SubAsset> objects = new List<SubAsset>();
    }
    [Serializable] public class SubAsset
    {
        // IDs are strings: JSON consumers may otherwise round 64-bit local IDs.
        public string name, type, local_id;
        public float pixels_per_unit;
        public Rect sprite_rect;
        public Vector2 sprite_pivot;
        public List<Contour> physics_shapes = new List<Contour>();
    }
    [Serializable] public class Contour { public List<Vector2> points = new List<Vector2>(); }
    [Serializable] public class SpriteRecord
    {
        public string object_id, hierarchy, asset, local_id, draw_mode, mask_interaction;
        public string material_shader;
        public string material_name, material_asset;
        public string shader_asset;
        public string[] material_keywords;
        public int material_queue, source_width, source_height;
        public Color material_tint;
        public Color material_renderer_color;
        public Vector4 material_flip;
        public Vector2 material_uv_scale, material_uv_offset;
        public float material_external_alpha;
        public bool material_pixel_snap, material_texture_override;
        public bool visible, flip_x, flip_y, packed, planar, property_block, sorting_group;
        public int texture_width, texture_height, sorting_layer, sorting_order, layer;
        public float pixels_per_unit;
        public Rect rect;
        public Vector2 pivot;
        public Color color;
        public Vector3 world_position, basis_x, basis_y;
        public Vector3 bounds_center, bounds_extents;
    }
    [Serializable] public class CameraRecord
    {
        public string object_id, hierarchy, clear_flags;
        public bool active, orthographic, standard_projection, standard_view, standard_aspect, target_texture;
        public int width, height, culling_mask;
        public float size, near, far, aspect;
        public Rect rect;
        public Color background;
        public Vector3 position, right, up, forward, scale;
        public List<ProjectionPoint> points = new List<ProjectionPoint>();
    }
    [Serializable] public class ProjectionPoint { public string sprite_id; public Vector3 world, viewport; }
    [Serializable] public class UIContext
    {
        public int width, height;
        public string measurement = "conditioned overlay layout at reference dimensions; not a running-player observation";
        public List<UIRectRecord> rects = new List<UIRectRecord>();
        public List<string> gaps = new List<string>();
    }
    [Serializable] public class UIRectRecord
    {
        public string object_id, hierarchy, canvas_id, scaler_mode;
        public int sorting_order;
        public float scale_factor;
        public bool active, planar;
        public Vector2 size, anchor_min, anchor_max, pivot, size_delta, anchored_position;
        public Vector3 basis_x, basis_y;
        public Vector2[] screen_corners;
        public UITextRecord text;
        public UIImageRecord image;
    }
    [Serializable] public class UIImageRecord
    {
        public string object_id, asset, local_id, mode;
        public bool active, has_sprite, packed, default_material;
        public float inherited_alpha;
        public Color renderer_color;
        public int source_width, source_height;
        public Vector2[] vertices, uvs;
        public Color[] colors;
        public int[] triangles;
        public List<string> gaps = new List<string>();
    }
    [Serializable] public class UITextRecord
    {
        public string object_id, content, font_asset, style;
        public string[] font_families;
        public int font_size, alignment;
        public bool active, rich, best_fit, horizontal_wrap, vertical_truncate;
        public float line_spacing;
        public Color color;
        public List<string> gaps = new List<string>();
    }
    static bool SameMatrix(Matrix4x4 a, Matrix4x4 b)
    {
        for (int i = 0; i < 16; ++i)
            if (float.IsNaN(a[i]) || float.IsInfinity(a[i]) || float.IsNaN(b[i]) || float.IsInfinity(b[i]) || Mathf.Abs(a[i] - b[i]) > 0.000001f) return false;
        return true;
    }
    static CameraRecord InspectCamera(Camera camera, SceneRecord scene, Request request)
    {
        var projection = camera.projectionMatrix; var view = camera.worldToCameraMatrix; var aspect = camera.aspect;
        camera.ResetProjectionMatrix(); camera.ResetWorldToCameraMatrix(); camera.ResetAspect();
        var result = new CameraRecord {
            object_id = Id(camera), hierarchy = scene.nodes.Find(n => n.transform_id == Id(camera.transform)).hierarchy,
            active = camera.enabled && camera.gameObject.activeInHierarchy, orthographic = camera.orthographic,
            standard_projection = SameMatrix(projection, camera.projectionMatrix), standard_view = SameMatrix(view, camera.worldToCameraMatrix),
            standard_aspect = Mathf.Abs(aspect - camera.aspect) < 0.000001f, target_texture = camera.targetTexture != null,
            width = request.width, height = request.height, culling_mask = camera.cullingMask, size = camera.orthographicSize,
            near = camera.nearClipPlane, far = camera.farClipPlane, rect = camera.rect,
            clear_flags = camera.clearFlags.ToString(), background = camera.backgroundColor,
            position = camera.transform.position, right = camera.transform.right, up = camera.transform.up, forward = camera.transform.forward,
            scale = camera.transform.lossyScale
        };
        var previous = camera.targetTexture;
        var texture = new RenderTexture(request.width, request.height, 0);
        try
        {
            // Projection sampling uses an explicit reference aspect, without rendering or play mode.
            camera.targetTexture = texture; camera.ResetAspect(); camera.ResetProjectionMatrix();
            result.aspect = camera.aspect;
            foreach (var sprite in scene.sprites)
                foreach (var point in new [] {sprite.world_position, sprite.world_position + sprite.basis_x, sprite.world_position + sprite.basis_y})
                    result.points.Add(new ProjectionPoint {sprite_id = sprite.object_id, world = point, viewport = camera.WorldToViewportPoint(point)});
        }
        finally
        {
            camera.targetTexture = previous; UnityEngine.Object.DestroyImmediate(texture);
            camera.projectionMatrix = projection; camera.worldToCameraMatrix = view; camera.aspect = aspect;
        }
        return result;
    }
    static readonly HashSet<string> Callbacks = new HashSet<string> {
        "Awake", "OnEnable", "Start", "Update", "LateUpdate", "FixedUpdate",
        "OnDisable", "OnDestroy", "OnApplicationPause", "OnApplicationQuit",
        "OnCollisionEnter", "OnCollisionExit", "OnCollisionStay", "OnTriggerEnter",
        "OnTriggerExit", "OnTriggerStay", "OnCollisionEnter2D", "OnCollisionExit2D",
        "OnCollisionStay2D", "OnTriggerEnter2D", "OnTriggerExit2D", "OnTriggerStay2D"
    };
    static string Hash(string path)
    {
        using (var hash = SHA256.Create())
            return BitConverter.ToString(hash.ComputeHash(File.ReadAllBytes(path))).Replace("-", "").ToLowerInvariant();
    }
    static string Id(UnityEngine.Object obj)
    {
        return obj == null ? "" : GlobalObjectId.GetGlobalObjectIdSlow(obj).ToString();
    }
    static string SourceFile(string asset)
    {
        if (asset.StartsWith("Assets/", StringComparison.Ordinal)) return File.Exists(asset) ? asset : null;
        if (!asset.StartsWith("Packages/", StringComparison.Ordinal)) return null;
        var package = UnityEditor.PackageManager.PackageInfo.FindForAssetPath(asset);
        if (package == null || !asset.StartsWith(package.assetPath + "/", StringComparison.Ordinal)) return null;
        var root = Path.GetFullPath(package.resolvedPath) + Path.DirectorySeparatorChar;
        var file = Path.GetFullPath(Path.Combine(root, asset.Substring(package.assetPath.Length + 1)));
        return file.StartsWith(root, StringComparison.OrdinalIgnoreCase) && File.Exists(file) ? file : null;
    }
    static Dependency InspectDependency(string asset)
    {
        var package = asset.StartsWith("Packages/", StringComparison.Ordinal) ?
            UnityEditor.PackageManager.PackageInfo.FindForAssetPath(asset) : null;
        var file = SourceFile(asset);
        var entry = new Dependency { asset = asset, guid = AssetDatabase.AssetPathToGUID(asset),
            source_available = file != null, sha256 = file == null ? null : Hash(file),
            package_name = package == null ? null : package.name, package_version = package == null ? null : package.version };
        // Unity's asset API does not load saved scene contents through this method.
        if (asset.EndsWith(".unity", StringComparison.OrdinalIgnoreCase)) return entry;
        foreach (var obj in AssetDatabase.LoadAllAssetsAtPath(asset))
        {
            if (obj == null) continue;
            string guid; long localId;
            if (!AssetDatabase.TryGetGUIDAndLocalFileIdentifier(obj, out guid, out localId)) continue;
            var sub = new SubAsset { name = obj.name, type = obj.GetType().FullName,
                local_id = localId.ToString(CultureInfo.InvariantCulture) };
            var sprite = obj as Sprite;
            if (sprite != null)
            {
                sub.pixels_per_unit = sprite.pixelsPerUnit; sub.sprite_rect = sprite.rect; sub.sprite_pivot = sprite.pivot;
                for (int i = 0; i < sprite.GetPhysicsShapeCount(); ++i)
                {
                    var contour = new Contour(); sprite.GetPhysicsShape(i, contour.points); sub.physics_shapes.Add(contour);
                }
            }
            entry.objects.Add(sub);
        }
        entry.objects.Sort((a, b) => StringComparer.Ordinal.Compare(a.local_id, b.local_id));
        return entry;
    }
    static Field Read(SerializedProperty p)
    {
        var field = new Field { path = p.propertyPath, type = p.propertyType.ToString(), value_supported = true };
        switch (p.propertyType)
        {
            case SerializedPropertyType.Integer: field.value = p.longValue.ToString(CultureInfo.InvariantCulture); break;
            case SerializedPropertyType.Float: field.value = p.doubleValue.ToString("R", CultureInfo.InvariantCulture); break;
            case SerializedPropertyType.Boolean: field.value = p.boolValue ? "true" : "false"; break;
            case SerializedPropertyType.String: field.value = p.stringValue; break;
            case SerializedPropertyType.Enum: field.value = p.intValue.ToString(CultureInfo.InvariantCulture); break;
            case SerializedPropertyType.ArraySize: field.value = p.intValue.ToString(CultureInfo.InvariantCulture); break;
            case SerializedPropertyType.ObjectReference:
                field.reference_id = Id(p.objectReferenceValue);
                field.reference_asset = AssetDatabase.GetAssetPath(p.objectReferenceValue);
                // A missing reference is distinct from an intentionally empty field.
                field.value = p.objectReferenceValue != null ? "resolved" :
                    (p.objectReferenceInstanceIDValue == 0 ? "null" : "missing");
                break;
            default: field.value_supported = false; break;
        }
        return field;
    }
    static void Visit(Transform node, string path, SceneRecord scene, Report report)
    {
        var nodeRecord = new NodeRecord { hierarchy = path, object_id = Id(node.gameObject),
            transform_id = Id(node), parent_id = node.parent == null ? "" : Id(node.parent.gameObject), active_self = node.gameObject.activeSelf };
        scene.nodes.Add(nodeRecord);
        var components = node.GetComponents<Component>();
        for (int i = 0; i < components.Length; ++i)
        {
            var component = components[i];
            nodeRecord.component_types.Add(component == null ? "missing-script" : component.GetType().FullName);
            var renderer = component as SpriteRenderer;
            if (renderer != null && renderer.sprite != null)
            {
                var sprite = renderer.sprite;
                string guid; long localId;
                if (!AssetDatabase.TryGetGUIDAndLocalFileIdentifier(sprite, out guid, out localId))
                    throw new InvalidOperationException("Sprite identity unavailable: " + path);
                var matrix = renderer.localToWorldMatrix;
                var material = renderer.sharedMaterial;
                var importer = AssetImporter.GetAtPath(AssetDatabase.GetAssetPath(sprite)) as TextureImporter;
                int sourceWidth = 0, sourceHeight = 0;
                if (importer != null) importer.GetSourceTextureWidthAndHeight(out sourceWidth, out sourceHeight);
                var mainTexture = material != null && material.HasProperty("_MainTex") ? material.GetTexture("_MainTex") : null;
                var mainPath = AssetDatabase.GetAssetPath(mainTexture);
                Vector3 x = matrix.MultiplyVector(Vector3.right), y = matrix.MultiplyVector(Vector3.up);
                scene.sprites.Add(new SpriteRecord {
                    object_id = Id(renderer), hierarchy = path, asset = AssetDatabase.GetAssetPath(sprite),
                    local_id = localId.ToString(CultureInfo.InvariantCulture),
                    draw_mode = renderer.drawMode.ToString(), mask_interaction = renderer.maskInteraction.ToString(),
                    material_shader = renderer.sharedMaterial == null || renderer.sharedMaterial.shader == null ? null : renderer.sharedMaterial.shader.name,
                    material_name = renderer.sharedMaterial == null ? null : renderer.sharedMaterial.name,
                    material_asset = AssetDatabase.GetAssetPath(renderer.sharedMaterial),
                    shader_asset = material == null ? null : AssetDatabase.GetAssetPath(material.shader),
                    material_keywords = material == null ? null : material.shaderKeywords,
                    material_queue = material == null ? -1 : material.renderQueue,
                    material_tint = material != null && material.HasProperty("_Color") ? material.GetColor("_Color") : Color.white,
                    material_renderer_color = material != null && material.HasProperty("_RendererColor") ? material.GetColor("_RendererColor") : Color.white,
                    material_flip = material != null && material.HasProperty("_Flip") ? material.GetVector("_Flip") : Vector4.one,
                    material_uv_scale = material != null && material.HasProperty("_MainTex") ? material.GetTextureScale("_MainTex") : Vector2.one,
                    material_uv_offset = material != null && material.HasProperty("_MainTex") ? material.GetTextureOffset("_MainTex") : Vector2.zero,
                    material_external_alpha = material != null && material.HasProperty("_EnableExternalAlpha") ? material.GetFloat("_EnableExternalAlpha") : 0,
                    material_pixel_snap = material != null && (material.IsKeywordEnabled("PIXELSNAP_ON") || (material.HasProperty("PixelSnap") && material.GetFloat("PixelSnap") != 0)),
                    material_texture_override = mainPath.StartsWith("Assets/", StringComparison.Ordinal) || mainPath.StartsWith("Packages/", StringComparison.Ordinal),
                    source_width = sourceWidth, source_height = sourceHeight,
                    property_block = renderer.HasPropertyBlock(),
                    sorting_group = renderer.GetComponentInParent<UnityEngine.Rendering.SortingGroup>() != null,
                    visible = renderer.enabled && renderer.gameObject.activeInHierarchy,
                    flip_x = renderer.flipX, flip_y = renderer.flipY, packed = sprite.packed,
                    planar = Mathf.Abs(x.z) < 0.000001f && Mathf.Abs(y.z) < 0.000001f,
                    texture_width = sprite.texture.width, texture_height = sprite.texture.height,
                    sorting_layer = SortingLayer.GetLayerValueFromID(renderer.sortingLayerID), sorting_order = renderer.sortingOrder,
                    layer = renderer.gameObject.layer,
                    pixels_per_unit = sprite.pixelsPerUnit, rect = sprite.rect, pivot = sprite.pivot,
                    color = renderer.color, world_position = renderer.transform.position, basis_x = x, basis_y = y,
                    bounds_center = renderer.bounds.center, bounds_extents = renderer.bounds.extents
                });
            }
            if (component == null)
            {
                report.gaps.Add(scene.asset + ":" + path + ":missing-script:" + i);
                continue;
            }
            if (component.GetType().FullName == "UnityEngine.AudioSource")
            {
                // Use serialization so projects without the Audio module remain inspectable.
                var audio = new ComponentRecord { hierarchy = path, component_index = i,
                    object_id = Id(component), type = component.GetType().AssemblyQualifiedName,
                    enabled = ((Behaviour)component).enabled };
                using (var serialized = new SerializedObject(component))
                    foreach (var name in new[] { "m_audioClip", "OutputAudioMixerGroup", "m_PlayOnAwake",
                        "m_Volume", "m_Pitch", "Loop", "Mute", "Spatialize", "SpatializePostEffects",
                        "Pan2D", "BypassEffects", "BypassListenerEffects", "BypassReverbZones" })
                    {
                        var property = serialized.FindProperty(name);
                        if (property != null) audio.fields.Add(Read(property));
                        else report.gaps.Add(scene.asset + ":" + path + ":audio-property-unavailable:" + name);
                    }
                scene.audio_sources.Add(audio);
                report.gaps.Add(scene.asset + ":" + path + ":AudioMixer graph/effects/snapshots and audible output require separate inspection.");
            }
            var behaviour = component as MonoBehaviour;
            if (behaviour == null) continue;
            var script = MonoScript.FromMonoBehaviour(behaviour);
            var scriptPath = AssetDatabase.GetAssetPath(script);
            var scriptFile = SourceFile(scriptPath);
            var package = scriptPath.StartsWith("Packages/", StringComparison.Ordinal) ?
                UnityEditor.PackageManager.PackageInfo.FindForAssetPath(scriptPath) : null;
            var record = new ComponentRecord { hierarchy = path, component_index = i,
                object_id = Id(component), type = component.GetType().AssemblyQualifiedName,
                script = scriptPath, script_guid = AssetDatabase.AssetPathToGUID(scriptPath),
                script_package = package == null ? null : package.name, enabled = behaviour.enabled };
            if (scriptFile != null) record.script_sha256 = Hash(scriptFile);
            else report.gaps.Add(scene.asset + ":" + path + ":script-source-unavailable:" + scriptPath);
            for (var type = component.GetType(); type != null && type != typeof(MonoBehaviour); type = type.BaseType)
                foreach (var method in type.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
                    if (Callbacks.Contains(method.Name)) record.declared_callbacks.Add(type.FullName + "::" + method);
            record.declared_callbacks.Sort(StringComparer.Ordinal);
            using (var serialized = new SerializedObject(component))
            {
                var property = serialized.GetIterator();
                // Next includes hidden serialized fields. Object references are not followed.
                while (property.Next(true)) record.fields.Add(Read(property));
            }
            scene.components.Add(record);
        }
        for (int i = 0; i < node.childCount; ++i)
            Visit(node.GetChild(i), path + "/" + i + ":" + node.GetChild(i).name, scene, report);
    }
    public static void Export()
    {
        try
        {
            if (Environment.GetEnvironmentVariable("X2G_DISPOSABLE_PROJECT") != "1")
                throw new InvalidOperationException("Use the disposable-copy launcher.");
            var request = JsonUtility.FromJson<Request>(File.ReadAllText(Environment.GetEnvironmentVariable("X2G_CONTEXT_REQUEST")));
            if (File.Exists(request.output)) throw new IOException("Output already exists.");
            if (request.scenes == null || request.scenes.Length == 0) throw new ArgumentException("Select at least one scene.");
            if (request.width < 1 || request.width > 8192 || request.height < 1 || request.height > 8192)
                throw new ArgumentException("Projection dimensions must be between 1 and 8192.");
            var report = new Report();
            report.build_settings_in_source = request.build_settings_in_source;
            report.build_settings_sha256 = File.Exists("ProjectSettings/EditorBuildSettings.asset") ? Hash("ProjectSettings/EditorBuildSettings.asset") : "";
            if (!request.build_settings_in_source)
                report.gaps.Add("Build settings absent from the source inventory; native defaults do not establish exported-player scene routes.");
            int buildIndex = 0;
            foreach (var buildScene in EditorBuildSettings.scenes)
                report.build_scenes.Add(new BuildSceneRecord { asset = buildScene.path, guid = buildScene.guid.ToString(),
                    enabled = buildScene.enabled, build_index = buildScene.enabled ? buildIndex++ : -1 });
            report.gaps.Add("Gameplay is unconverted; callback declarations do not establish execution order or a call graph.");
            report.gaps.Add("Only selected saved scenes and attached MonoBehaviours are inspected; prefab-only, runtime-created and package-only logic needs separate inspection.");
            report.gaps.Add("Dependency records describe Unity's recursive serialized dependency query, not dynamic loading or a runtime call graph. Package source code is not copied or translated.");
            foreach (var path in request.scenes)
            {
                var scene = EditorSceneManager.OpenScene(path, OpenSceneMode.Single);
                var entry = new SceneRecord { asset = path, sha256 = Hash(path) };
                foreach (var root in scene.GetRootGameObjects())
                    Visit(root.transform, root.transform.GetSiblingIndex() + ":" + root.name, entry, report);
                foreach (var root in scene.GetRootGameObjects())
                    foreach (var camera in root.GetComponentsInChildren<Camera>(true)) entry.cameras.Add(InspectCamera(camera, entry, request));
                if (request.ui)
                {
                    Type exporter = null;
                    foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
                        if ((exporter = assembly.GetType("UnityMigrationUI")) != null) break;
                    if (exporter == null) throw new InvalidOperationException("Optional UGUI exporter unavailable.");
                    exporter.GetMethod("ExportScene").Invoke(null, new object[] { scene, entry, request });
                }
                var dependencies = AssetDatabase.GetDependencies(path, true);
                Array.Sort(dependencies, StringComparer.Ordinal);
                foreach (var asset in dependencies)
                {
                    entry.dependencies.Add(InspectDependency(asset));
                    if (request.audio_pcm)
                    {
                        Type audioExporter = null;
                        foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
                            if ((audioExporter = assembly.GetType("UnityMigrationAudio")) != null) break;
                        if (audioExporter == null) throw new InvalidOperationException("Optional audio PCM exporter unavailable.");
                        audioExporter.GetMethod("ExportAsset").Invoke(null, new object[] { asset, report, request });
                    }
                }
                report.scenes.Add(entry);
            }
            File.WriteAllText(request.output, JsonUtility.ToJson(report, true));
            EditorApplication.Exit(0);
        }
        catch (Exception error)
        {
            Debug.LogException(error);
            EditorApplication.Exit(1);
        }
    }
}
