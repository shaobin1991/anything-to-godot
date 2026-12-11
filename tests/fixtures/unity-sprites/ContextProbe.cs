using UnityEngine;
public class ContextProbe : MonoBehaviour {
 [SerializeField, HideInInspector] private int score = 37;
 public Transform target;
 public AudioClip testAudio;
 public AudioClip unavailableAudio;
 public string label = "context probe";
 public float[] speeds = new float[] { 1.25f, 2.5f };
 void Awake() { score += 1; }
 void Update() { if(target != null) transform.position = target.position; }
}
