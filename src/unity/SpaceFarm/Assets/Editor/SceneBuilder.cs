using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

namespace SpaceFarm.Editing
{
    /// <summary>Builds the whole farm scene from the art. Menu: Space Farm / Build scene.</summary>
    public class SceneBuilder
    {
        public const string ScenePath = "Assets/Scenes/Farm.unity";
        const string Made = "Assets/Generated";

        readonly Dictionary<string, Material> materials = new Dictionary<string, Material>();
        readonly List<Ground.Obstacle> obstacles = new List<Ground.Obstacle>();
        readonly System.Random dice = new System.Random(7);
        World world;
        Transform scenery;

        [MenuItem("Space Farm/Build scene")]
        public static void Build() => new SceneBuilder().Run();

        void Run()
        {
            Directory.CreateDirectory(Made);
            AssetDatabase.Refresh();
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Materials();
            world = new GameObject("World").AddComponent<World>();
            scenery = new GameObject("Scenery").transform;
            world.ground = world.gameObject.AddComponent<Ground>();
            world.goals = world.gameObject.AddComponent<Goals>();
            Light();
            Island();
            Sky();
            Crops();
            Farmer();
            Animals();
            Helpers();
            Camera();
            new HudBuilder(world).Build();
            world.ground.obstacles = obstacles.ToArray();
            Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, ScenePath);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) };
            AssetDatabase.SaveAssets();
            Debug.Log("SCENE built");
        }

        // ---- small helpers ---------------------------------------------
        public static T Load<T>(string path) where T : Object =>
            AssetDatabase.LoadAssetAtPath<T>(path) ?? throw new FileNotFoundException("Missing " + path);

        float Range(float a, float b) => a + (b - a) * (float)dice.NextDouble();

        static void Save(Object o, string path)
        {
            AssetDatabase.DeleteAsset(path);
            AssetDatabase.CreateAsset(o, path);
        }

        void Materials()
        {
            Material Toon(string name, Action<Material> set = null)
            {
                var m = new Material(Load<Shader>("Assets/Shaders/Toon.shader")) { enableInstancing = true };
                set?.Invoke(m);
                Save(m, $"{Made}/{name}.mat");
                return materials[name] = m;
            }
            Toon("Toon");
            Toon("Character", m => m.SetFloat("_Outline", .011f));
            Toon("Ground", m => m.SetFloat("_Outline", .022f));
            Toon("Plant", m => { m.SetFloat("_Sway", .07f); m.SetFloat("_Outline", .007f); });
            Toon("Tree", m => { m.SetFloat("_Sway", .012f); m.SetFloat("_Outline", .016f); });
            Toon("SoilDry");
            Toon("SoilWet", m => m.SetColor("_Tint", new Color(.66f, .60f, .70f)));
            Toon("Far", m => { m.SetFloat("_FogAmount", 0); m.SetColor("_Shade", new Color(.70f, .66f, .92f)); });
            Toon("Cloud", m => { m.SetFloat("_FogAmount", .35f); m.SetColor("_Shade", new Color(.82f, .74f, .95f)); });
            foreach (string p in new[] { "p_drop", "p_star", "p_heart", "dot", "bubble_plant", "bubble_water", "bubble_harvest", "bubble_heart" })
            {
                var m = new Material(Load<Shader>("Assets/Shaders/Sprite.shader")) { mainTexture = Load<Texture2D>($"Assets/Art/UI/{p}.png") };
                if (p.StartsWith("bubble")) m.SetFloat("_Depth", (float)CompareFunction.Always);
                Save(m, $"{Made}/{p}.mat");
                materials[p] = m;
            }
        }

        /// <summary>Puts a model in the scene. Yaw 0 faces the camera.</summary>
        Transform Place(string model, float x, float z, float yaw = 0, float scale = 1, string material = "Toon", float y = 0, float block = 0, Transform parent = null)
        {
            var holder = new GameObject(model).transform;
            holder.SetParent(parent ? parent : scenery, false);
            holder.localPosition = new Vector3(x, y, z);
            holder.localRotation = Quaternion.Euler(0, yaw + 180, 0);
            holder.localScale = Vector3.one * scale;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(Load<GameObject>($"Assets/Art/Props/{model}.fbx"), holder);
            foreach (Renderer r in go.GetComponentsInChildren<Renderer>())
            {
                r.sharedMaterial = materials[material];
                if (material == "Far" || material == "Cloud") { r.shadowCastingMode = ShadowCastingMode.Off; }
            }
            if (block > 0) obstacles.Add(new Ground.Obstacle { at = new Vector2(x, z), radius = block });
            return holder;
        }

        // ---- the parts of the scene ------------------------------------
        void Light()
        {
            var sun = new GameObject("Sun").AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.color = new Color(1, .965f, .90f);
            sun.intensity = 1.05f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = 1;
            sun.transform.rotation = Quaternion.Euler(50, 38, 0);
            RenderSettings.sun = sun;
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(.78f, .69f, .90f);
            RenderSettings.fogStartDistance = 24;
            RenderSettings.fogEndDistance = 62;
            var sky = new Material(Load<Shader>("Assets/Shaders/Sky.shader"));
            Save(sky, $"{Made}/Sky.mat");
            RenderSettings.skybox = sky;
            var profile = ScriptableObject.CreateInstance<VolumeProfile>();
            Save(profile, $"{Made}/Look.asset");
            var bloom = profile.Add<Bloom>(true);
            bloom.threshold.value = 1.0f;
            bloom.intensity.value = .55f;
            bloom.scatter.value = .6f;
            bloom.highQualityFiltering.value = false;
            bloom.downscale.value = BloomDownscaleMode.Quarter;
            var grade = profile.Add<ColorAdjustments>();
            grade.saturation.Override(-4);
            grade.contrast.Override(4);
            profile.Add<Tonemapping>().mode.Override(TonemappingMode.None);      // the template's filter makes white look grey
            var dark = profile.Add<Vignette>();
            dark.color.Override(new Color(.30f, .22f, .45f));
            dark.intensity.Override(.20f);
            dark.smoothness.Override(.6f);
            foreach (VolumeComponent c in profile.components) AssetDatabase.AddObjectToAsset(c, profile);
            EditorUtility.SetDirty(profile);
            var volume = new GameObject("Look").AddComponent<Volume>();
            volume.sharedProfile = profile;
        }

        void Island()
        {
            Place("island", 0, 0, 0, 1, "Ground");
            Place("house", -2.75f, 2.35f, 0, 1, "Toon", 0, 1.95f);
            Transform mill = Place("windmill", 4.1f, 2.35f, 12, 1, "Toon", 0, .62f);
            Transform blades = Place("windmill_blades", 0, 0, 180, 1, "Toon", 2.05f, 0, mill);
            blades.localPosition = new Vector3(0, 2.05f, .40f);
            blades.localRotation = Quaternion.identity;
            blades.gameObject.AddComponent<Floater>().turnPerSecond = new Vector3(0, 0, 34);
            Place("screen", .75f, 3.55f, -6, 1.05f, "Toon", 0, .62f);
            Place("rocks", 2.35f, 3.95f, 20, 1.05f, "Toon", 0, .75f);
            Place("rocks", -5.15f, -1.75f, 130, .62f, "Toon", 0, .5f);
            Place("crate", -.42f, 3.15f, 8, 1, "Toon", 0, .36f);
            Place("crate", -.28f, 3.85f, -14, 1, "Toon", 0, .36f);
            Place("crate", -.34f, 3.45f, 24, .8f, "Toon", .56f);
            Place("tree", -.95f, 4.55f, 40, 1.05f, "Tree", 0, .3f);
            Place("tree", -5.25f, .30f, 200, .85f, "Tree", 0, .4f);
            Place("tree", 5.35f, .95f, 95, .70f, "Tree", 0, .32f);
            foreach (var (x, z, s) in new[] { (-4.75f, 1.35f, .9f), (3.2f, 3.55f, .9f), (5.05f, 2.0f, .75f), (-3.9f, -3.35f, .85f), (1.45f, 4.35f, .8f), (4.75f, -2.75f, .8f) })
                Place("bush", x, z, Range(0, 360), s, "Tree", 0, .34f * s);
            Fences();
            Paths();
            for (int i = 0; i < 46; i++)
            {
                Vector2 p = Spot(.45f);
                Place(i % 5 == 0 ? "flowers" : "grass_tuft", p.x, p.y, Range(-40, 40), Range(.75f, 1.15f), "Plant");
            }
            Transform bridge = Place("bridge", 5.85f, -.75f, 180, 1, "Toon", -.02f);
            bridge.localRotation = Quaternion.identity;
            bridge.localRotation = Quaternion.Euler(0, 180, 0);
            Transform isle = Place("island_small", 10.35f, -.75f, 30, 1.0f, "Ground", -.02f);
            isle.name = "island_next";
        }

        /// <summary>A random free place on the grass, away from the plots and the path.</summary>
        Vector2 Spot(float space)
        {
            for (int i = 0; i < 400; i++)
            {
                float a = Range(0, Mathf.PI * 2), r = Mathf.Sqrt(Range(.05f, 1.06f));
                var p = new Vector2(5.45f * r * Mathf.Cos(a), 4.5f * r * Mathf.Sin(a));
                if (obstacles.All(o => (o.at - p).magnitude > o.radius + .15f) && PlotSpots.All(o => (o - p).magnitude > .95f)
                    && stones.All(o => (o - p).magnitude > space)) return p;
            }
            return new Vector2(0, -4.3f);
        }

        void Fences()
        {
            // pieces follow the rim, with openings for the view and the bridge
            void Arc(float from, float to)
            {
                const float rx = 5.62f, rz = 4.66f;
                float a = from;
                while (a < to)
                {
                    float r = a * Mathf.Deg2Rad;
                    Vector2 p = new Vector2(rx * Mathf.Cos(r), rz * Mathf.Sin(r)), t = new Vector2(-rx * Mathf.Sin(r), rz * Mathf.Cos(r)).normalized;
                    Place("fence", p.x, p.y, -Mathf.Atan2(t.y, t.x) * Mathf.Rad2Deg);
                    a += 1.02f / new Vector2(rx * Mathf.Sin(r), rz * Mathf.Cos(r)).magnitude * Mathf.Rad2Deg;
                }
            }
            Arc(8, 72);
            Arc(98, 178);
            Arc(208, 232);
            Arc(312, 338);
        }

        readonly List<Vector2> stones = new List<Vector2>();

        void Paths()
        {
            void Line(Vector2 a, Vector2 b)
            {
                int n = Mathf.Max(1, Mathf.RoundToInt((b - a).magnitude / .80f));
                for (int i = 0; i <= n; i++)
                {
                    Vector2 p = Vector2.Lerp(a, b, i / (float)n) + new Vector2(Range(-.07f, .07f), Range(-.07f, .07f));
                    if (stones.Any(s => (s - p).magnitude < .55f)) continue;
                    stones.Add(p);
                    Place("path_stone", p.x, p.y, Range(-16, 16), Range(.86f, 1.02f), "Toon", -.012f);
                }
            }
            Line(new Vector2(-2.03f, -.72f), new Vector2(-1.55f, -1.30f));
            Line(new Vector2(-1.55f, -1.30f), new Vector2(5.0f, -1.30f));
            Line(new Vector2(-1.55f, -1.30f), new Vector2(-1.55f, -3.0f));
            Line(new Vector2(-1.45f, .15f), new Vector2(.75f, 2.45f));
        }

        void Sky()
        {
            void Drift(Transform t, Vector3 by, float seconds)
            {
                Floater f = t.gameObject.AddComponent<Floater>();
                f.drift = by;
                f.seconds = seconds;
            }
            Transform planet = Place("planet", 6.5f, 46, 0, 8.6f, "Far", -11.2f);
            planet.localRotation = Quaternion.Euler(12, 200, -18);
            Transform ring = Place("planet_ring", 6.5f, 46, 0, 8.9f, "Far", -11.2f);
            ring.localRotation = Quaternion.Euler(-14, 0, 17);
            ring.gameObject.AddComponent<Floater>().turnPerSecond = new Vector3(0, 1.2f, 0);
            Drift(Place("moon", 22.5f, 47, 0, 1.9f, "Far", -8.6f), Vector3.up * .5f, 23);
            Drift(Place("island_small", -15.5f, 19, 40, 1.35f, "Ground", -5.2f), Vector3.up * .25f, 9);
            Drift(Place("island_small", 17.5f, 15, 160, 1.15f, "Ground", -4.0f), Vector3.up * .25f, 11);
            foreach (var (x, y, z, s) in new[] { (-20f, -9f, 33f, 3.6f), (-9f, -14f, 30f, 2.6f), (22f, -13f, 32f, 3.2f), (-11.5f, -5.6f, 4f, 1.5f), (11.5f, -7f, 5f, 1.7f),
                                                 (-8.2f, -5.8f, -2.5f, 1.2f), (7.5f, -6.4f, -2.6f, 1.25f), (0f, -9f, 8f, 2.4f), (-27f, -4f, 44f, 3f) })
                Drift(Place("cloud", x, z, Range(-15, 15), s, "Cloud", y), new Vector3(.9f, .12f, 0), Range(26, 44));
        }

        static readonly Vector2[] PlotSpots =
        {
            new Vector2(-.15f, -.15f), new Vector2(1.70f, -.15f), new Vector2(3.55f, -.15f),
            new Vector2(-.15f, -2.45f), new Vector2(1.70f, -2.45f), new Vector2(3.55f, -2.45f),
        };

        void Crops()
        {
            string[] names = { "star", "crystal", "moon" };
            world.crops = names.Select(n =>
            {
                var kind = ScriptableObject.CreateInstance<CropKind>();
                kind.stages = Enumerable.Range(1, 3).Select(i =>
                {
                    var root = new GameObject($"crop_{n}_{i}");
                    Place($"crop_{n}_{i}", 0, 0, 0, 1, "Plant", 0, 0, root.transform);
                    GameObject made = PrefabUtility.SaveAsPrefabAsset(root, $"{Made}/crop_{n}_{i}.prefab");
                    Object.DestroyImmediate(root);
                    return made;
                }).ToArray();
                Save(kind, $"{Made}/crop_{n}.asset");
                return kind;
            }).ToArray();
            world.plots = PlotSpots.Select((p, i) =>
            {
                Transform t = new GameObject($"Plot {i + 1}").transform;
                t.position = new Vector3(p.x, 0, p.y);
                var plot = t.gameObject.AddComponent<Plot>();
                plot.cropIndex = new[] { 1, 2, 0, 0, 1, 2 }[i];
                plot.soil = Place("soil", 0, 0, 0, 1, "SoilDry", 0, 0, t).GetComponentInChildren<Renderer>();
                plot.dry = materials["SoilDry"];
                plot.wet = materials["SoilWet"];
                plot.bubble = AddBubble(t, 1.12f);
                obstacles.Add(new Ground.Obstacle { at = p, radius = .52f });
                return plot;
            }).ToArray();
        }

        Bubble AddBubble(Transform parent, float height)
        {
            GameObject q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            foreach (Component c in q.GetComponents<Component>())
                if (c.GetType().Name.EndsWith("Collider")) Object.DestroyImmediate(c);
            q.name = "Bubble";
            q.transform.SetParent(parent, false);
            var b = q.AddComponent<Bubble>();
            b.picture = q.GetComponent<MeshRenderer>();
            b.picture.shadowCastingMode = ShadowCastingMode.Off;
            b.pictures = new[] { "bubble_plant", "bubble_water", "bubble_harvest", "bubble_heart" }.Select(n => materials[n]).ToArray();
            b.picture.sharedMaterial = b.pictures[0];
            b.height = height;
            return b;
        }

        // ---- characters ------------------------------------------------
        [Serializable] class MotionFile { public Motion[] motions; }
        [Serializable] class Motion { public string name; public float speed_m_per_s; }

        CharacterView Character(string name, Transform parent)
        {
            string path = $"Assets/Art/Characters/{name}.fbx";
            var go = (GameObject)PrefabUtility.InstantiatePrefab(Load<GameObject>(path), parent);
            var skin = go.GetComponentInChildren<SkinnedMeshRenderer>();
            skin.sharedMaterials = new[] { materials["Character"] };
            skin.quality = SkinQuality.Bone2;
            skin.updateWhenOffscreen = false;
            Bounds box = skin.localBounds;
            box.Expand(box.size.magnitude * .5f);
            skin.localBounds = box;

            AnimatorController c = AnimatorController.CreateAnimatorControllerAtPath($"{Made}/{name}.controller");
            AnimationClip[] clips = AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().Where(a => !a.name.StartsWith("__")).ToArray();
            foreach (AnimationClip clip in clips)
            {
                AnimatorState s = c.layers[0].stateMachine.AddState(clip.name);
                s.motion = clip;
                if (clip.name == "idle") c.layers[0].stateMachine.defaultState = s;
            }
            Debug.Log($"CHARACTER {name}: {string.Join(" ", clips.Select(k => $"{k.name}({k.length:0.00}s{(k.isLooping ? "" : " once")})"))} height {skin.bounds.size.y:0.00}");
            var animator = go.GetComponent<Animator>() ?? go.AddComponent<Animator>();
            animator.runtimeAnimatorController = c;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.CullUpdateTransforms;

            var view = go.AddComponent<CharacterView>();
            view.animator = animator;
            view.hips = Bone(go, "hips");
            view.props = go.GetComponentsInChildren<Transform>().Where(t => t.name == "can" || t.name == "berry" || t.name.StartsWith("drop")).ToArray();
            string info = File.ReadAllText(Path.Combine(Application.dataPath, "../../../../media", name, "motions.json"));
            Motion[] speeds = JsonUtility.FromJson<MotionFile>(info).motions;
            view.walkSpeed = speeds.First(m => m.name == "walk").speed_m_per_s;
            view.runSpeed = speeds.FirstOrDefault(m => m.name == "run")?.speed_m_per_s ?? 0;
            return view;
        }

        static Transform Bone(GameObject go, string name) =>
            go.GetComponentsInChildren<Transform>().FirstOrDefault(t => t.name == name) ?? go.transform;

        void Farmer()
        {
            var f = new GameObject("Farmer").AddComponent<Farmer>();
            f.transform.position = new Vector3(-1.55f, 0, -1.5f);
            f.transform.rotation = Quaternion.Euler(0, 150, 0);
            f.boy = Character("boy", f.transform);
            f.girl = Character("girl", f.transform);
            f.girl.gameObject.SetActive(false);
            world.farmer = f;
        }

        T AddAnimal<T>(string model, string label, float x, float z, float body, float bubbleHeight, bool here) where T : Animal
        {
            var a = new GameObject(label).AddComponent<T>();
            a.transform.position = new Vector3(x, 0, z);
            a.transform.rotation = Quaternion.Euler(0, Range(120, 240), 0);
            a.view = Character(model, a.transform);
            a.bubble = AddBubble(a.transform, bubbleHeight);
            a.body = body;
            a.pace = a.view.walkSpeed * 1.25f;
            a.gameObject.SetActive(here);
            return a;
        }

        void Animals()
        {
            AddAnimal<Sheep>("sheep", "Sheep", -3.5f, -1.2f, .52f, 1.75f, true);
            AddAnimal<SpaceChicken>("space_chicken", "Space chicken", 1.6f, 1.6f, .42f, 1.95f, true);
            Animal lamb = AddAnimal<Sheep>("lamb", "Lamb", -2.9f, -2.7f, .36f, 1.5f, false);
            Animal chick = AddAnimal<SpaceChicken>("chick", "Chick", 2.6f, 1.7f, .22f, 1.05f, false);
            world.goals.goals = new[]
            {
                new Goals.Goal { harvests = 5, reward = "A lamb joined your farm!", arrives = lamb.gameObject },
                new Goals.Goal { harvests = 12, reward = "A chick hatched!", arrives = chick.gameObject },
                new Goals.Goal { harvests = 25, reward = "You are a star farmer!" },
            };
        }

        void Helpers()
        {
            world.effects = new GameObject("Effects").AddComponent<Effects>();
            world.effects.materials = new[] { "p_drop", "p_star", "p_heart", "dot" }.Select(n => materials[n]).ToArray();
            world.sound = new GameObject("Sounds").AddComponent<SoundBox>();
            world.sound.clips = Enum.GetNames(typeof(Sound)).Select(n => Load<AudioClip>($"Assets/Audio/{n.ToLower()}.wav")).ToArray();
            world.sound.music = Load<AudioClip>("Assets/Audio/music.wav");
        }

        void Camera()
        {
            var cam = new GameObject("Main Camera") { tag = "MainCamera" }.AddComponent<Camera>();
            cam.gameObject.AddComponent<AudioListener>();
            cam.fieldOfView = 27;
            cam.nearClipPlane = 2;
            cam.farClipPlane = 90;
            cam.clearFlags = CameraClearFlags.Skybox;
            var data = cam.GetUniversalAdditionalCameraData();
            data.renderPostProcessing = true;
            var follow = cam.gameObject.AddComponent<FollowCamera>();
            follow.target = world.farmer.transform;
        }
    }
}
