#if SELFPLAY
using System;
using System.Collections;
using System.IO;
using System.Linq;
using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Plays the real game by itself, checks the rules and saves pictures. Not part of the released game.</summary>
    public class SelfPlay : MonoBehaviour
    {
        static int seed;
        string folder;
        int failed, pictures;
        Vector2 stick;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Begin()
        {
            string[] args = Environment.GetCommandLineArgs();
            int at = Array.IndexOf(args, "-seed");
            seed = at < 0 ? 5 : int.Parse(args[at + 1]);
            SaveGame.Key = "selfplay" + seed;                 // never touches the player's farm
            SaveGame.Clear();
            Application.runInBackground = true;
            UnityEngine.Random.InitState(seed);
            DontDestroyOnLoad(new GameObject("Self play").AddComponent<SelfPlay>().gameObject);
        }

        World W => World.I;
        Farmer F => W.farmer;

        void Check(string what, bool ok, string more = "")
        {
            if (!ok) failed++;
            Log($"{(ok ? "PASS" : "FAIL")} {what} {more}");
        }

        void Log(string s) => File.AppendAllText(Path.Combine(folder, "result.txt"), s + "\n");

        IEnumerator Picture(string name)
        {
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(folder, $"{++pictures:00}_{name}.png"));
            yield return null;
            yield return null;
        }

        IEnumerator Until(Func<bool> done, float seconds)
        {
            float end = Time.time + seconds;
            while (!done() && Time.time < end) yield return null;
        }

        IEnumerator WalkTo(Vector3 p, float near, float seconds = 12)
        {
            float end = Time.time + seconds, stuck = 0;
            Vector3 last = F.transform.position;
            while (Time.time < end)
            {
                Vector3 d = p - F.transform.position;
                d.y = 0;
                if (d.magnitude < near) break;
                Vector2 go = new Vector2(d.x, d.z).normalized;
                stuck = (F.transform.position - last).magnitude < .3f * Time.deltaTime ? stuck + Time.deltaTime : Mathf.Max(0, stuck - Time.deltaTime * .5f);
                if (stuck > .1f) go = (go + new Vector2(-go.y, go.x) * 1.6f).normalized;     // slide around things
                last = F.transform.position;
                stick = go;
                yield return null;
            }
            stick = Vector2.zero;
        }

        IEnumerator Do(Plot p, string label)
        {
            yield return WalkTo(p.Position, 1.15f);
            yield return Until(() => F.Suggestion != null && F.Suggestion.Target == (IUsable)p, 1);
            Check($"{label} offered", F.Suggestion?.Label == label && F.Suggestion.Target == (IUsable)p, $"got {F.Suggestion?.Label}");
            F.Press();
            yield return null;
            yield return null;
        }

        IEnumerator Start()
        {
            folder = Path.Combine(Directory.GetParent(Application.dataPath).FullName, "result", seed.ToString());
            if (Directory.Exists(folder)) Directory.Delete(folder, true);
            Directory.CreateDirectory(folder);
            Application.logMessageReceived += (m, trace, type) =>
            {
                if (type == LogType.Log || type == LogType.Warning) return;
                failed++;
                Log($"FAIL error: {m} {trace.Split('\n').FirstOrDefault()}");
            };
            yield return null;
            F.Steering = () => stick;
            yield return new WaitForSeconds(1.2f);
            yield return Picture("start");

            // walking: stays on the island, feet follow the ground speed
            float worst = 0, outside = 0;
            for (int i = 0; i < 4; i++)
            {
                stick = Quaternion.Euler(0, 0, 90 * i + 225) * Vector2.right;
                float end = Time.time + 2.2f;
                while (Time.time < end)
                {
                    yield return null;
                    outside = Mathf.Max(outside, (W.ground.Free(F.transform.position, 0) - F.transform.position).magnitude);
                }
                if (i == 1) yield return Picture("running");
            }
            stick = Vector2.zero;
            Check("stays on free ground", outside < .02f, $"{outside:0.000} m");
            yield return FeetTest(v => worst = Mathf.Max(worst, v));

            // one crop from seed to harvest
            Plot a = W.plots[3];
            yield return Do(a, "Plant");
            yield return new WaitForSeconds(.5f);
            yield return Picture("planting");
            yield return Until(() => !F.Busy, 4);
            Check("seed planted", a.Thirsty);
            yield return new WaitForSeconds(.4f);
            F.Press();
            yield return Until(() => F.Busy, 1);
            yield return new WaitForSeconds(1.35f);
            yield return Picture("watering");
            float left = Time.time;
            F.Press();                                       // pressed early: should not break anything
            yield return Until(() => !F.Busy, 4);
            Check("watered", !a.Thirsty && !a.Empty && !a.Ripe);
            yield return Until(() => a.Thirsty, 8);
            Check("grew one stage", a.Thirsty, $"{Time.time - left:0.0}s");

            // the rest of the farm, faster
            Time.timeScale = 3;
            foreach (Plot p in W.plots.Where(p => p.Empty)) { yield return Do(p, "Plant"); yield return Until(() => !F.Busy, 4); }
            for (int round = 0; round < 2; round++)
            {
                foreach (Plot p in W.plots)
                {
                    yield return Until(() => p.Thirsty || p.Ripe, 15);
                    if (p.Ripe) continue;
                    yield return Do(p, "Water");
                    yield return Until(() => !F.Busy, 5);
                }
                if (round == 0) { Time.timeScale = 1; yield return Picture("young_plants"); Time.timeScale = 3; }
            }
            yield return Until(() => W.plots.All(p => p.Ripe), 20);
            Time.timeScale = 1;
            Check("all six crops ripe", W.plots.All(p => p.Ripe));
            yield return WalkTo(new Vector3(.8f, 0, -1.3f), .2f);
            yield return new WaitForSeconds(.8f);
            yield return Picture("ripe");

            // save and load must give the same farm
            string before = JsonUtility.ToJson(new Wrap { p = W.plots.Select(p => p.State).ToArray() });
            SaveGame.Save(W);
            foreach (Plot p in W.plots) p.State = new SaveGame.PlotState { stage = -1 };
            SaveGame.Load(W);
            Check("save and load", before == JsonUtility.ToJson(new Wrap { p = W.plots.Select(p => p.State).ToArray() }));

            int count = 0;
            foreach (Plot p in W.plots)
            {
                yield return Do(p, "Harvest");
                if (count++ == 1) { yield return new WaitForSeconds(1.25f); yield return Picture("harvest"); }
                yield return Until(() => !F.Busy, 4);
                if (count == 5) { yield return new WaitForSeconds(.5f); yield return Picture("goal"); }
            }
            Check("six harvests counted", W.goals.Harvested == 6, W.goals.Harvested.ToString());
            Check("lamb arrived", W.goals.goals[0].arrives.activeSelf && !W.goals.goals[1].arrives.activeSelf);

            // greet an animal as the girl
            F.SwapByPlayer();
            Check("girl is playing", F.IsGirl);
            yield return new WaitForSeconds(1.8f);
            Animal sheep = FindAnyObjectByType<Sheep>();
            Time.timeScale = 3;
            yield return Until(() => sheep.NextTask() != null, 40);
            Time.timeScale = 1;
            for (int i = 0; i < 6 && !(F.Suggestion is PetTask); i++) 
            {
                yield return WalkTo(sheep.Position, 1.25f, 5);
                Vector3 to = sheep.Position - F.transform.position;    // look at the animal, as a player would
                stick = new Vector2(to.x, to.z).normalized * .3f;
                yield return new WaitForSeconds(.2f);
                stick = Vector2.zero;
                yield return null;
            }
            Check("animal can be greeted", F.Suggestion is PetTask,
                $"{F.Suggestion?.Label}, {(sheep.Position - F.transform.position).magnitude:0.00} m, {Vector3.Angle(F.transform.forward, sheep.Position - F.transform.position):0} degrees");
            F.Press();
            yield return Until(() => F.Busy, 1);
            yield return new WaitForSeconds(1.3f);
            yield return Picture("hello");
            yield return Until(() => !F.Busy, 4);

            // nobody may stand inside something
            Time.timeScale = 4;
            float deepest = 0, end2 = Time.time + 60;
            Animal[] animals = FindObjectsByType<Animal>();
            while (Time.time < end2)
            {
                foreach (Animal x in animals) deepest = Mathf.Max(deepest, (W.ground.Free(x.Position, x.body) - x.Position).magnitude);
                yield return null;
            }
            Time.timeScale = 1;
            Check("animals stay on free ground", deepest < .03f, $"{deepest:0.000} m, {animals.Length} animals");

            Application.targetFrameRate = -1;
            yield return new WaitForSeconds(.5f);
            int frames = Time.frameCount;
            float t0 = Time.realtimeSinceStartup;
            yield return new WaitForSeconds(3);
            Log($"SPEED {(Time.frameCount - frames) / (Time.realtimeSinceStartup - t0):0} frames per second on {SystemInfo.graphicsDeviceName}");
            Log(failed == 0 ? "ALL PASSED" : $"{failed} FAILED");
            SaveGame.Clear();
            Application.Quit(failed == 0 ? 0 : 1);
        }

        [Serializable] class Wrap { public SaveGame.PlotState[] p; }

        /// <summary>While a foot is down it must not slide over the ground.</summary>
        IEnumerator FeetTest(Action<float> report)
        {
            foreach (float push in new[] { .35f, 1f })
            {
                yield return WalkTo(new Vector3(-1.5f, 0, -1.3f), .3f);
                stick = new Vector2(push, 0);
                yield return new WaitForSeconds(.6f);
                Transform[] feet = F.boy.GetComponentsInChildren<Transform>().Where(t => t.name == "foot.L" || t.name == "foot.R" || t.name == "foot_L" || t.name == "foot_R").ToArray();
                if (feet.Length < 2) { Check("feet found", false); yield break; }
                float slide = 0, travelled = 0, low = float.MaxValue;
                float look = Time.time + .8f;                // find the height of a foot that is on the ground
                while (Time.time < look) { yield return new WaitForEndOfFrame(); low = Mathf.Min(low, feet.Min(f => f.position.y)); }
                Vector3 bodyBefore;
                bodyBefore = F.transform.position;
                Vector3[] was = feet.Select(f => f.position).ToArray();
                float until = Time.time + 1.4f;
                while (Time.time < until)
                {
                    yield return new WaitForEndOfFrame();
                    float went = (F.transform.position - bodyBefore).magnitude;
                    float step = float.MaxValue;              // the planted foot is the one that moves least
                    for (int i = 0; i < 2; i++)
                    {
                        Vector3 d = feet[i].position - was[i];
                        d.y = 0;
                        if (feet[i].position.y < low + .006f) step = Mathf.Min(step, d.magnitude);
                        was[i] = feet[i].position;
                    }
                    if (step < float.MaxValue) { slide += step; travelled += went; }
                    bodyBefore = F.transform.position;
                }
                Check(push < 1 ? "feet planted, walking" : "feet planted, running", slide < travelled * .15f, $"slid {slide:0.00} of {travelled:0.00} m");
            }
            stick = Vector2.right;                           // the bridge side is closed: he must stop, not run on the spot
            yield return new WaitForSeconds(3);
            var a = F.boy.animator.GetCurrentAnimatorStateInfo(0);
            Vector3 at = F.transform.position;
            float t = Time.time;
            yield return new WaitForSeconds(.5f);
            float real = (F.transform.position - at).magnitude / (Time.time - t);
            float steps = a.IsName("idle") ? 0 : F.boy.animator.speed * (a.IsName("run") ? F.boy.runSpeed : F.boy.walkSpeed);
            Check("does not run on the spot at the edge", Mathf.Abs(steps - real) < .12f, $"steps {steps:0.00}, real {real:0.00} m/s");
            stick = Vector2.zero;
        }
    }
}
#endif
