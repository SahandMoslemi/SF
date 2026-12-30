using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Springy squash and stretch when something appears or changes.</summary>
    public class Pop : MonoBehaviour
    {
        Transform what;
        float size, velocity;

        public void Play(Transform target, float from)
        {
            if (what && what != target) what.localScale = Vector3.one;
            what = target;
            size = from;
            velocity = 0;
            Apply();
        }

        void Update()
        {
            if (!what) return;
            float dt = Mathf.Min(Time.deltaTime, .033f);
            velocity += ((1 - size) * 260 - velocity * 13) * dt;
            size += velocity * dt;
            if (Mathf.Abs(1 - size) < .002f && Mathf.Abs(velocity) < .02f) size = 1;
            Apply();
            if (size == 1) what = null;
        }

        void Apply()
        {
            float wide = Mathf.Lerp(1, 2 - size, .45f);       // tall means thin, short means wide
            what.localScale = new Vector3(Mathf.Min(wide, size + .5f), Mathf.Max(.01f, size), Mathf.Min(wide, size + .5f));
        }
    }
}
