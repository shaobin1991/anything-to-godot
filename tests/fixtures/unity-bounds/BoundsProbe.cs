using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor.SceneManagement;
using UnityEngine;
public static class BoundsProbe {
 [Serializable] public class Sample {public Vector2 center,geometry_size,expected;public bool scaled;}
 [Serializable] public class Report {public string engine=Application.unityVersion;public List<Sample> samples=new List<Sample>();}
 public static void Run(){
  if(!Application.unityVersion.StartsWith("2021.3."))throw new Exception("Bounds fixture requires Unity 2021.3");
  EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
  var centers=new[]{Vector2.zero,new Vector2(-8.18f,3.250645875930786f),new Vector2(8.18f,-3.250645875930786f),new Vector2(1024,1024),new Vector2(-1024,-1024),new Vector2(.25f,-.75f)};
  var sizes=new[]{Vector2.one,new Vector2(.47f,2.5f),new Vector2(.47f,2.5f),new Vector2(.47f,2.5f),new Vector2(.47f,2.5f),new Vector2(.125f,.5f)};
  var report=new Report();
  foreach(bool scaled in new[]{false,true})for(int i=0;i<centers.Length;++i){
   var node=new GameObject("BoundsFixture");node.transform.position=centers[i];
   if(scaled)node.transform.localScale=new Vector3(sizes[i].x,sizes[i].y,1);
   var body=node.AddComponent<Rigidbody2D>();body.gravityScale=0;body.constraints=RigidbodyConstraints2D.FreezeRotation;
   var collider=node.AddComponent<BoxCollider2D>();collider.size=scaled?Vector2.one:sizes[i];
   Physics2D.SyncTransforms();
   report.samples.Add(new Sample{center=body.position,geometry_size=sizes[i],expected=collider.bounds.size,scaled=scaled});
   UnityEngine.Object.DestroyImmediate(node);
  }
  File.WriteAllText(Environment.GetEnvironmentVariable("X2G_BOUNDS_OUTPUT"),JsonUtility.ToJson(report,true));
 }
}
