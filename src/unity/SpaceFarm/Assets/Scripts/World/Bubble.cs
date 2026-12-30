using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Speech bubble that always faces the camera.</summary>
    public class Bubble : MonoBehaviour
    {
        [Tooltip("In the order of the TaskIcon list")] public Material[] pictures;
        public MeshRenderer picture;
        public float height = 1;
        float size, wanted, hideAt = float.MaxValue;

        void Awake() => transform.localScale = Vector3.zero;

        public void Show(TaskIcon icon, float seconds = float.MaxValue)
        {
            picture.sharedMaterial = pictures[(int)icon];
            wanted = 1;
            hideAt = seconds == float.MaxValue ? seconds : Time.time + seconds;
        }

        public void Hide() => wanted = 0;

        void LateUpdate()
        {
            if (Time.time > hideAt) Hide();
            size = Mathf.MoveTowards(size, wanted, Time.deltaTime * 5);
            picture.enabled = size > .01f;
            if (!picture.enabled) return;
            float s = size * size * (3 - 2 * size) * .58f;
            transform.localScale = new Vector3(s, s, s);
            transform.position = transform.parent.position + Vector3.up * (height + .035f * Mathf.Sin(Time.time * 2.6f + transform.parent.position.x * 2));
            transform.rotation = Camera.main.transform.rotation;
        }
    }
}
