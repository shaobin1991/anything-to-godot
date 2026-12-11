using UnityEditor;
using UnityEngine;
using UnityEditor.SceneManagement;
public static class BuildContextProbe {
 [System.Serializable] public class PixelSample { public string local_id, asset; public Color color; }
 [System.Serializable] public class PixelSamples { public System.Collections.Generic.List<PixelSample> sprites = new System.Collections.Generic.List<PixelSample>(); }
 public static void Build() {
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
  var a = new GameObject("SameName"); var b = new GameObject("SameName");
  var camera = new GameObject("SourceCamera").AddComponent<Camera>();
  camera.orthographic = true; camera.orthographicSize = 3.5f;
  camera.transform.position = new Vector3(1.25f, -2.5f, -10);
  camera.transform.rotation = Quaternion.Euler(0, 0, 17);
  camera.nearClipPlane = .5f; camera.farClipPlane = 20;
  camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(.1f, .2f, .3f, 1);
  camera.cullingMask = ~(1 << 7);
  var probe = a.AddComponent<ContextProbe>(); probe.target = b.transform;
  probe.testAudio = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/AudioProbe.wav");
  probe.unavailableAudio = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/AudioStreaming.wav");
  var audio = a.AddComponent<AudioSource>();
  audio.volume = .25f; audio.pitch = 1.5f; audio.loop = true; audio.playOnAwake = false;
  EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), "Assets/Probe.unity");
  a.transform.localScale = new Vector3(2, 3, 1); a.transform.rotation = Quaternion.Euler(0,0,-15);
  var texture = new Texture2D(8, 8); var pixels = new Color[64];
  for (int i = 0; i < pixels.Length; ++i) pixels[i] = i / 8 < 4 ? (i % 8 < 4 ? Color.red : Color.green) : (i % 8 < 4 ? Color.blue : Color.yellow);
  texture.SetPixels(pixels); texture.Apply();
  System.IO.File.WriteAllBytes("Assets/Sprites.png", texture.EncodeToPNG());
  AssetDatabase.ImportAsset("Assets/Sprites.png");
  var importer = (TextureImporter)AssetImporter.GetAtPath("Assets/Sprites.png");
  importer.textureType = TextureImporterType.Sprite; importer.spriteImportMode = SpriteImportMode.Multiple;
  importer.spritePixelsPerUnit = 4;
  importer.isReadable = true;
  importer.spritesheet = new [] {
   new SpriteMetaData {name="Left", rect=new Rect(0,0,4,4), alignment=9, pivot=new Vector2(.25f,.75f)},
   new SpriteMetaData {name="Right", rect=new Rect(4,4,4,4), alignment=9, pivot=new Vector2(.5f,.5f)} };
  importer.SaveAndReimport();
  var tint = new Material(Shader.Find("Sprites/Default"));
  tint.color = new Color(.5f, .25f, 1, .75f);
  AssetDatabase.CreateAsset(tint, "Assets/Tint.mat");
  var samples = new PixelSamples();
  foreach (var obj in AssetDatabase.LoadAllAssetsAtPath("Assets/Sprites.png")) {
   var sprite = obj as Sprite; if (sprite == null) continue;
   string guid; long localId; AssetDatabase.TryGetGUIDAndLocalFileIdentifier(sprite, out guid, out localId);
   samples.sprites.Add(new PixelSample {asset=AssetDatabase.GetAssetPath(sprite), local_id=localId.ToString(System.Globalization.CultureInfo.InvariantCulture), color=sprite.texture.GetPixel((int)sprite.rect.x + 1, (int)sprite.rect.y + 1)});
   var go = new GameObject(sprite.name);
   go.layer = sprite.name == "Right" ? 7 : 0;
   go.transform.SetParent(a.transform, false);
   go.transform.localPosition = new Vector3(2, -1, 0);
   go.transform.localRotation = Quaternion.Euler(0, 0, 27);
   go.transform.localScale = new Vector3(-1.5f, .75f, 1);
   var renderer = go.AddComponent<SpriteRenderer>(); renderer.sprite = sprite;
   renderer.flipX = sprite.name == "Left"; renderer.flipY = sprite.name == "Right";
   renderer.sortingOrder = sprite.name == "Left" ? 3 : 7;
   renderer.color = new Color(.25f, .5f, .75f, .8f);
   if (sprite.name == "Left") renderer.sharedMaterial = tint;
  }
  var photoSource = new Texture2D(64,32);
  for (int y = 0; y < 32; ++y) for (int x = 0; x < 64; ++x) photoSource.SetPixel(x,y,texture.GetPixel(x / 8, y / 4));
  photoSource.Apply();
  System.IO.File.WriteAllBytes("Assets/Photo.jpg", photoSource.EncodeToJPG(95));
  AssetDatabase.ImportAsset("Assets/Photo.jpg");
  var photoImporter = (TextureImporter)AssetImporter.GetAtPath("Assets/Photo.jpg");
  photoImporter.textureType = TextureImporterType.Sprite; photoImporter.spritePixelsPerUnit = 4;
  photoImporter.spriteImportMode = SpriteImportMode.Single; photoImporter.maxTextureSize = 32;
  photoImporter.isReadable = true; photoImporter.textureCompression = TextureImporterCompression.Uncompressed;
  photoImporter.SaveAndReimport();
  var photo = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/Photo.jpg");
  var photoRenderer = new GameObject("Photo").AddComponent<SpriteRenderer>(); photoRenderer.sprite = photo;
  photoRenderer.transform.position = new Vector3(-2, 1, 0); photoRenderer.sortingOrder = 10;
  photoRenderer.color = new Color(.5f, .75f, .25f, .5f);
  string photoGuid; long photoId; AssetDatabase.TryGetGUIDAndLocalFileIdentifier(photo, out photoGuid, out photoId);
  samples.sprites.Add(new PixelSample {asset="Assets/Photo.jpg", local_id=photoId.ToString(System.Globalization.CultureInfo.InvariantCulture), color=photo.texture.GetPixel(1,1)});
  EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), "Assets/Probe.unity");
  AssetDatabase.SaveAssets();
  System.IO.File.WriteAllText("Assets/SpriteProbeExpected.json", JsonUtility.ToJson(samples));
 }
}
