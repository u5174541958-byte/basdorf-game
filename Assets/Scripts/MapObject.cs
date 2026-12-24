using UnityEngine;

/// <summary>Origin of a map object. Set by the map builder, shown in the Inspector and in the audit report.</summary>
[DisallowMultipleComponent]
public sealed class MapObject : MonoBehaviour {
 public string kind;
 [TextArea(1,3)] public string source;
 [Tooltip("Off: size and position are measured, but windows, colours or details are plausible assumptions and need a photo.")]
 public bool verified;
}
