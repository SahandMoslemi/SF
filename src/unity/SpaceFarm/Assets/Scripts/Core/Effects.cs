using UnityEngine;

namespace SpaceFarm
{
    public enum Effect { Drop, Star, Heart, Dust }

    /// <summary>Small bursts of drops, stars, hearts and dust.</summary>
    public class Effects : MonoBehaviour
    {
        [Tooltip("In the order of the Effect list")] public Material[] materials;
        ParticleSystem[] systems;

        struct Look { public Color a, b; public float size, life, speed, gravity, spread; }

        static readonly Look[] Looks =
        {
            new Look { a = new Color(.55f, .85f, 1), b = new Color(.85f, .97f, 1), size = .09f, life = .45f, speed = 1.3f, gravity = .8f, spread = .28f },
            new Look { a = new Color(1, .86f, .42f), b = new Color(1, .97f, .78f), size = .17f, life = .9f, speed = 1.5f, gravity = .25f, spread = .25f },
            new Look { a = new Color(1, .52f, .56f), b = new Color(1, .70f, .76f), size = .20f, life = 1.1f, speed = .8f, gravity = -.12f, spread = .22f },
            new Look { a = new Color(.95f, .90f, .80f, .7f), b = new Color(.80f, .90f, .68f, .7f), size = .13f, life = .4f, speed = .35f, gravity = -.05f, spread = .08f },
        };

        void Awake()
        {
            systems = new ParticleSystem[Looks.Length];
            for (int i = 0; i < systems.Length; i++) systems[i] = Make(((Effect)i).ToString(), Looks[i], materials[i]);
        }

        ParticleSystem Make(string label, Look k, Material material)
        {
            var go = new GameObject(label);
            go.transform.SetParent(transform, false);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop();
            var main = ps.main;
            main.playOnAwake = false;
            main.loop = false;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.startLifetime = new ParticleSystem.MinMaxCurve(k.life * .6f, k.life);
            main.startSpeed = new ParticleSystem.MinMaxCurve(k.speed * .4f, k.speed);
            main.startSize = new ParticleSystem.MinMaxCurve(k.size * .6f, k.size * 1.2f);
            main.startColor = new ParticleSystem.MinMaxGradient(k.a, k.b);
            main.gravityModifier = k.gravity;
            main.maxParticles = 120;
            var emission = ps.emission;
            emission.enabled = false;
            var shape = ps.shape;
            shape.shapeType = ParticleSystemShapeType.Cone;
            shape.angle = 38;
            shape.radius = k.spread;
            shape.rotation = new Vector3(-90, 0, 0);
            var size = ps.sizeOverLifetime;
            size.enabled = true;
            size.size = new ParticleSystem.MinMaxCurve(1, new AnimationCurve(new Keyframe(0, .3f), new Keyframe(.2f, 1), new Keyframe(1, 0)));
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.sharedMaterial = material;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return ps;
        }

        public void Burst(Effect e, Vector3 at, int count)
        {
            ParticleSystem ps = systems[(int)e];
            ps.transform.position = at;
            ps.Emit(count);
        }
    }
}
