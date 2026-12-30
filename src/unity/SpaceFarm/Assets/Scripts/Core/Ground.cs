using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Where characters can walk: an oval island with round obstacles.</summary>
    public class Ground : MonoBehaviour
    {
        [System.Serializable]
        public struct Obstacle { public Vector2 at; public float radius; }

        public Vector2 size = new Vector2(5.4f, 4.4f);
        public Obstacle[] obstacles;

        /// <summary>The closest free place to p for a body with this radius.</summary>
        public Vector3 Free(Vector3 p, float body)
        {
            Vector2 q = new Vector2(p.x, p.z);
            for (int pass = 0; pass < 3; pass++)
            {
                foreach (Obstacle o in obstacles)
                {
                    Vector2 d = q - o.at;
                    float min = o.radius + body;
                    if (d.sqrMagnitude >= min * min) continue;
                    q = o.at + (d.sqrMagnitude < 1e-6f ? Vector2.down : d.normalized) * min;
                }
                Vector2 k = new Vector2(q.x / size.x, q.y / size.y);
                if (k.sqrMagnitude > 1) q = Vector2.Scale(k.normalized, size);
            }
            return new Vector3(q.x, 0, q.y);
        }

        public bool IsFree(Vector3 p, float body) => (Free(p, body) - new Vector3(p.x, 0, p.z)).sqrMagnitude < 1e-4f;
    }
}
