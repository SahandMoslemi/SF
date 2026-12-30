using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Slow drifting for clouds, islands and planets, and turning for the windmill.</summary>
    public class Floater : MonoBehaviour
    {
        public Vector3 drift;
        public float seconds = 8;
        public Vector3 turnPerSecond;
        Vector3 home;

        void Start() => home = transform.localPosition;

        void Update()
        {
            transform.localPosition = home + drift * Mathf.Sin(Time.time * 2 * Mathf.PI / seconds + home.x);
            transform.Rotate(turnPerSecond * Time.deltaTime, Space.Self);
        }
    }
}
