using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Keeps buttons away from the camera hole and rounded corners.</summary>
    public class SafeArea : MonoBehaviour
    {
        Rect used;

        void Update()
        {
            Rect s = Screen.safeArea;
            if (s == used || Screen.width == 0) return;
            used = s;
            var r = (RectTransform)transform;
            r.anchorMin = new Vector2(s.xMin / Screen.width, s.yMin / Screen.height);
            r.anchorMax = new Vector2(s.xMax / Screen.width, s.yMax / Screen.height);
        }
    }
}
