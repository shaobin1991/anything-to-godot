using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;

public static class BuildUIProbe
{
    public static void Build()
    {
        BuildContextProbe.Build();
        foreach (bool scaled in new [] {false, true})
        {
            var root = new GameObject(scaled ? "OverlayScaled" : "OverlayConstant", typeof(RectTransform), typeof(Canvas), typeof(CanvasScaler));
            var canvas = root.GetComponent<Canvas>(); canvas.renderMode = RenderMode.ScreenSpaceOverlay; canvas.sortingOrder = scaled ? 2 : 1;
            var scaler = root.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = scaled ? CanvasScaler.ScaleMode.ScaleWithScreenSize : CanvasScaler.ScaleMode.ConstantPixelSize;
            scaler.scaleFactor = 1.5f; scaler.referenceResolution = new Vector2(640,480); scaler.matchWidthOrHeight = .5f;
            var child = new GameObject("Title", typeof(RectTransform), typeof(CanvasRenderer), typeof(Text));
            var rect = child.GetComponent<RectTransform>(); rect.SetParent(root.transform, false);
            rect.anchorMin = rect.anchorMax = new Vector2(0,1); rect.pivot = new Vector2(0,1);
            rect.anchoredPosition = new Vector2(20,-30); rect.sizeDelta = new Vector2(180,60);
            if (scaled)
            {
                rect.anchorMin = new Vector2(.25f,.25f); rect.anchorMax = new Vector2(.75f,.75f);
                rect.pivot = new Vector2(.3f,.8f); rect.anchoredPosition = new Vector2(7,-11); rect.sizeDelta = new Vector2(-20,-10);
                rect.localRotation = Quaternion.Euler(0,0,12);
            }
            var text = child.GetComponent<Text>(); text.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            text.text = scaled ? "Scaled layout" : "Reference \"UI\"\nsecond line";
            text.fontSize = 18; text.fontStyle = FontStyle.Bold; text.alignment = TextAnchor.MiddleCenter;
            text.color = new Color(.25f,.5f,.75f,.8f); text.horizontalOverflow = HorizontalWrapMode.Wrap;
            text.verticalOverflow = VerticalWrapMode.Truncate; text.supportRichText = false;
            root.AddComponent<CanvasGroup>().alpha = .5f;
        }
        var texture = new Texture2D(16,12);
        for (int y = 0; y < 12; ++y) for (int x = 0; x < 16; ++x) texture.SetPixel(x,y,new Color(x/15f,y/11f,.5f,1));
        texture.Apply(); System.IO.File.WriteAllBytes("Assets/UI.png", texture.EncodeToPNG()); AssetDatabase.ImportAsset("Assets/UI.png");
        var importer = (TextureImporter)AssetImporter.GetAtPath("Assets/UI.png"); importer.textureType = TextureImporterType.Sprite;
        importer.spriteImportMode = SpriteImportMode.Single; importer.spritePixelsPerUnit = 8;
        importer.spriteBorder = new Vector4(2,3,4,1); importer.SaveAndReimport();
        var sprite = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/UI.png");
        var parent = GameObject.Find("OverlayConstant").transform;
        for (int i = 0; i < 5; ++i)
        {
            var graphic = new GameObject("Image" + i, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            var rect = graphic.GetComponent<RectTransform>(); rect.SetParent(parent, false);
            rect.anchorMin = rect.anchorMax = rect.pivot = new Vector2(0,1); rect.anchoredPosition = new Vector2(80 + i*40,-180 - i*50);
            rect.sizeDelta = new Vector2(150,90);
            var image = graphic.GetComponent<Image>(); image.sprite = i == 0 ? null : sprite;
            image.color = new Color(.25f,.5f,.75f,.8f);
            image.type = i < 2 ? Image.Type.Simple : i == 2 ? Image.Type.Sliced : i == 3 ? Image.Type.Filled : Image.Type.Tiled;
            image.preserveAspect = i == 1; image.fillCenter = i != 2;
            image.fillMethod = Image.FillMethod.Radial360; image.fillAmount = .37f;
        }
        EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), "Assets/Probe.unity");
        AssetDatabase.SaveAssets();
    }
}
