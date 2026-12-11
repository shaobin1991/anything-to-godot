using System;
using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using System.Reflection;

// Injected only for explicit UGUI inspection, keeping non-UGUI projects independent.
public static class UnityMigrationUI
{
    static string Id(UnityEngine.Object value) { return GlobalObjectId.GetGlobalObjectIdSlow(value).ToString(); }

    static float Scale(Canvas canvas, CanvasScaler scaler, int width, int height)
    {
        if (scaler == null || !scaler.enabled) return canvas.scaleFactor;
        if (scaler.uiScaleMode == CanvasScaler.ScaleMode.ConstantPixelSize) return scaler.scaleFactor;
        if (scaler.uiScaleMode != CanvasScaler.ScaleMode.ScaleWithScreenSize)
            throw new NotSupportedException("ConstantPhysicalSize requires a device DPI baseline.");
        var reference = scaler.referenceResolution;
        if (reference.x <= 0 || reference.y <= 0) throw new InvalidOperationException("Invalid Canvas reference resolution.");
        float x = width / reference.x, y = height / reference.y;
        if (scaler.screenMatchMode == CanvasScaler.ScreenMatchMode.Expand) return Mathf.Min(x, y);
        if (scaler.screenMatchMode == CanvasScaler.ScreenMatchMode.Shrink) return Mathf.Max(x, y);
        float match = Mathf.Clamp01(scaler.matchWidthOrHeight);
        return Mathf.Pow(x, 1 - match) * Mathf.Pow(y, match);
    }

    public static void ExportScene(Scene scene, UnityMigrationContext.SceneRecord record, UnityMigrationContext.Request request)
    {
        var output = new UnityMigrationContext.UIContext { width = request.width, height = request.height };
        record.ui = output;
        foreach (var root in scene.GetRootGameObjects())
            foreach (var canvas in root.GetComponentsInChildren<Canvas>(true))
            {
                if (!canvas.isRootCanvas) continue;
                string canvasId = Id(canvas);
                if (canvas.renderMode != RenderMode.ScreenSpaceOverlay || canvas.transform.parent != null ||
                    canvas.targetDisplay != 0 || canvas.sortingLayerID != 0 ||
                    Quaternion.Angle(canvas.transform.localRotation, Quaternion.identity) > 0.0001f)
                {
                    output.gaps.Add(canvasId + ": only unparented unrotated default-display/default-layer ScreenSpaceOverlay roots are covered");
                    continue;
                }
                var scaler = canvas.GetComponent<CanvasScaler>();
                if (canvas.pixelPerfect) output.gaps.Add(canvasId + ": pixel-perfect snapping is not observed by conditioned world layout");
                float factor;
                try { factor = Scale(canvas, scaler, request.width, request.height); }
                catch (NotSupportedException error) { output.gaps.Add(canvasId + ":" + error.Message); continue; }
                if (float.IsNaN(factor) || float.IsInfinity(factor) || factor <= 0) throw new InvalidOperationException("Invalid UI scale factor.");
                var rect = (RectTransform)canvas.transform;
                var mode = canvas.renderMode; var scale = rect.localScale; var position = rect.localPosition;
                var rotation = rect.localRotation; var size = rect.sizeDelta; var canvasScale = canvas.scaleFactor;
                var referencePixels = canvas.referencePixelsPerUnit;
                bool scalerEnabled = scaler != null && scaler.enabled;
                try
                {
                    if (scaler != null) scaler.enabled = false;
                    canvas.renderMode = RenderMode.WorldSpace;
                    canvas.scaleFactor = factor; canvas.referencePixelsPerUnit = referencePixels;
                    rect.localRotation = Quaternion.identity;
                    rect.localScale = new Vector3(factor, factor, 1);
                    rect.SetSizeWithCurrentAnchors(RectTransform.Axis.Horizontal, request.width / factor);
                    rect.SetSizeWithCurrentAnchors(RectTransform.Axis.Vertical, request.height / factor);
                    rect.position = new Vector3(request.width * rect.pivot.x, request.height * rect.pivot.y, 0);
                    Canvas.ForceUpdateCanvases();
                    LayoutRebuilder.ForceRebuildLayoutImmediate(rect);
                    Canvas.ForceUpdateCanvases();
                    foreach (var child in canvas.GetComponentsInChildren<RectTransform>(true))
                    {
                        if (child.GetComponentInParent<Canvas>(true) != canvas)
                        { output.gaps.Add(Id(child) + ": nested Canvas is uncovered"); continue; }
                        var node = record.nodes.Find(n => n.transform_id == Id(child));
                        if (node == null) { output.gaps.Add(Id(child) + ": runtime-created UI node"); continue; }
                        var corners = new Vector3[4]; child.GetWorldCorners(corners);
                        var screen = new Vector2[4];
                        for (int i = 0; i < 4; ++i) screen[i] = new Vector2(corners[i].x, request.height - corners[i].y);
                        var bx = child.TransformVector(Vector3.right); var by = child.TransformVector(Vector3.up);
                        var entry = new UnityMigrationContext.UIRectRecord {
                            object_id = Id(child), hierarchy = node.hierarchy, canvas_id = canvasId, sorting_order = canvas.sortingOrder,
                            scaler_mode = !scalerEnabled ? "Manual" : scaler.uiScaleMode.ToString(), scale_factor = factor,
                            active = canvas.enabled && child.gameObject.activeInHierarchy,
                            planar = Mathf.Abs(bx.z) < 0.000001f && Mathf.Abs(by.z) < 0.000001f,
                            basis_x = bx, basis_y = by, size = child.rect.size, screen_corners = screen,
                            anchor_min = child.anchorMin, anchor_max = child.anchorMax, pivot = child.pivot,
                            size_delta = child.sizeDelta, anchored_position = child.anchoredPosition
                        };
                        var text = child.GetComponent<Text>();
                        var image = child.GetComponent<Image>();
                        if (image != null)
                        {
                            var sprite = image.overrideSprite != null ? image.overrideSprite : image.sprite;
                            var imageRecord = new UnityMigrationContext.UIImageRecord {
                                object_id = Id(image), active = entry.active && image.enabled,
                                has_sprite = sprite != null, mode = image.type.ToString(), packed = sprite != null && sprite.packed,
                                default_material = image.material == image.defaultMaterial,
                                inherited_alpha = image.canvasRenderer.GetInheritedAlpha(),
                                renderer_color = image.canvasRenderer.GetColor(),
                                asset = sprite == null ? "" : AssetDatabase.GetAssetPath(sprite)
                            };
                            entry.image = imageRecord;
                            if (child.GetComponents<Graphic>().Length > 1) imageRecord.gaps.Add("Multiple Graphics on one rectangle are uncovered");
                            if (sprite != null)
                            {
                                string guid; long localId;
                                if (!AssetDatabase.TryGetGUIDAndLocalFileIdentifier(sprite, out guid, out localId))
                                    throw new InvalidOperationException("UI Sprite identity unavailable");
                                imageRecord.local_id = localId.ToString(System.Globalization.CultureInfo.InvariantCulture);
                                var importer = AssetImporter.GetAtPath(imageRecord.asset) as TextureImporter;
                                if (importer != null) importer.GetSourceTextureWidthAndHeight(out imageRecord.source_width, out imageRecord.source_height);
                                if (!imageRecord.asset.StartsWith("Assets/", StringComparison.Ordinal))
                                    imageRecord.gaps.Add("No project-file source texture: built-in/package Sprite export is uncovered");
                            }
                            if (child.GetComponentInParent<Mask>(true) != null || child.GetComponentInParent<RectMask2D>(true) != null || child.GetComponents<Shadow>().Length != 0)
                                imageRecord.gaps.Add("UI masks/shadows/outlines are uncovered");
                            if (image.GetType() != typeof(Image)) imageRecord.gaps.Add("Custom Image subclasses are uncovered");
                            foreach (var component in child.GetComponents<Component>())
                                if (component is IMeshModifier || (component != image && component is IMaterialModifier))
                                    imageRecord.gaps.Add("UI mesh/material modifiers are uncovered");
                            var mesh = new Mesh();
                            try
                            {
                                // Unity 2021.3 has no CanvasRenderer.GetMesh; sample the version's native Image builder.
                                var populate = typeof(Image).GetMethod("OnPopulateMesh", BindingFlags.Instance | BindingFlags.NonPublic,
                                    null, new Type[] {typeof(VertexHelper)}, null);
                                if (populate == null) throw new MissingMethodException("Native Image.OnPopulateMesh(VertexHelper) unavailable");
                                if (image.GetType() == typeof(Image))
                                {
                                    using (var helper = new VertexHelper())
                                    {
                                        populate.Invoke(image, new object[] {helper}); helper.FillMesh(mesh);
                                    }
                                }
                                var vertices = mesh.vertices;
                                imageRecord.vertices = new Vector2[vertices.Length];
                                for (int i = 0; i < vertices.Length; ++i)
                                    imageRecord.vertices[i] = new Vector2(vertices[i].x - child.rect.xMin, child.rect.yMax - vertices[i].y);
                                imageRecord.uvs = mesh.uv; imageRecord.colors = mesh.colors; imageRecord.triangles = mesh.triangles;
                            }
                            finally { UnityEngine.Object.DestroyImmediate(mesh); }
                            if (imageRecord.vertices.Length == 0) imageRecord.gaps.Add("Native UI mesh unavailable for this state");
                        }
                        if (text != null)
                        {
                            var color = text.color; color.a *= text.canvasRenderer.GetInheritedAlpha();
                            entry.text = new UnityMigrationContext.UITextRecord {
                                object_id = Id(text), content = text.text, font_asset = AssetDatabase.GetAssetPath(text.font),
                                font_families = text.font == null ? new string[0] : text.font.fontNames,
                                style = text.fontStyle.ToString(), font_size = text.fontSize, alignment = (int)text.alignment,
                                active = entry.active && text.enabled && text.font != null, color = color, rich = text.supportRichText,
                                best_fit = text.resizeTextForBestFit, horizontal_wrap = text.horizontalOverflow == HorizontalWrapMode.Wrap,
                                vertical_truncate = text.verticalOverflow == VerticalWrapMode.Truncate, line_spacing = text.lineSpacing
                            };
                            if (child.GetComponents<Graphic>().Length > 1) entry.text.gaps.Add("Multiple Graphics on one rectangle are uncovered");
                            if (child.GetComponentInParent<Mask>(true) != null || child.GetComponentInParent<RectMask2D>(true) != null)
                                entry.text.gaps.Add("UI masks are uncovered");
                            if (child.GetComponents<Shadow>().Length != 0) entry.text.gaps.Add("Text shadow/outline is uncovered");
                        }
                        output.rects.Add(entry);
                    }
                }
                finally
                {
                    canvas.renderMode = mode; canvas.scaleFactor = canvasScale; canvas.referencePixelsPerUnit = referencePixels;
                    rect.sizeDelta = size; rect.localScale = scale; rect.localRotation = rotation; rect.localPosition = position;
                    if (scaler != null) scaler.enabled = scalerEnabled;
                }
            }
    }
}
