using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Looks down from a three-quarter angle and follows softly.</summary>
    public class FollowCamera : MonoBehaviour
    {
        public Transform target;
        public Vector3 center = new Vector3(0, 0, .1f);
        public float tilt = 31, distance = 16, follow = .55f, smooth = .35f;
        [Tooltip("Narrower screens move the camera back")] public float wideAspect = 2;
        Vector3 focus, velocity;

        void Start()
        {
            focus = Wanted();
            Place();
        }

        Vector3 Wanted() => center + (target.position - center) * follow;

        void LateUpdate()
        {
            focus = Vector3.SmoothDamp(focus, Wanted(), ref velocity, smooth);
            Place();
        }

        void Place()
        {
            transform.rotation = Quaternion.Euler(tilt, 0, 0);
            float far = distance * Mathf.Max(1, wideAspect / Camera.main.aspect);
            transform.position = focus + Vector3.up * .6f - transform.forward * far;
        }
    }
}
