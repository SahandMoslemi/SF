using UnityEngine;

namespace SpaceFarm
{
    /// <summary>One kind of plant and how it looks at each stage.</summary>
    [CreateAssetMenu(menuName = "Space Farm/Crop")]
    public class CropKind : ScriptableObject
    {
        public GameObject[] stages;
        [Tooltip("Seconds to grow after each watering")] public float[] growSeconds = { 5, 8 };
        public int LastStage => stages.Length - 1;
    }
}
