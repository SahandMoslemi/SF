using System.Collections.Generic;
using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Something the farmer can use: a plot or an animal.</summary>
    public interface IUsable
    {
        Vector3 Position { get; }
        /// <summary>How close the farmer stands while using it.</summary>
        float StandDistance { get; }
        /// <summary>Bigger numbers let other things go first when both are near.</summary>
        float Politeness { get; }
        /// <summary>What can be done right now, or null.</summary>
        FarmTask NextTask();
    }

    /// <summary>Holds the parts of the scene so they can find each other.</summary>
    [DefaultExecutionOrder(-100)]
    public class World : MonoBehaviour
    {
        public static World I { get; private set; }

        public Ground ground;
        public Farmer farmer;
        public Effects effects;
        public SoundBox sound;
        public Goals goals;
        public Hud hud;
        public CropKind[] crops;
        public Plot[] plots;

        public readonly List<IUsable> Usables = new List<IUsable>();

        void Awake()
        {
            I = this;
            Application.targetFrameRate = 60;
            QualitySettings.vSyncCount = 0;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
        }

        void Start() => SaveGame.Load(this);

        void OnApplicationPause(bool paused) { if (paused) SaveGame.Save(this); }
        void OnApplicationQuit() => SaveGame.Save(this);

        /// <summary>The nearest usable thing that has something to do.</summary>
        public FarmTask FindTask(Vector3 from, Vector3 forward, float reach)
        {
            FarmTask best = null;
            float bestScore = float.MaxValue;
            foreach (IUsable u in Usables)
            {
                Vector3 to = u.Position - from;
                to.y = 0;
                if (to.magnitude > reach) continue;
                float score = to.magnitude - .7f * Vector3.Dot(to.normalized, forward) + u.Politeness;   // prefer what is in front
                if (score >= bestScore) continue;
                FarmTask task = u.NextTask();
                if (task == null) continue;
                best = task;
                bestScore = score;
            }
            return best;
        }
    }
}
