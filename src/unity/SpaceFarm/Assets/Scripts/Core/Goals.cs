using System;
using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Counts harvests and brings new animals when a goal is reached.</summary>
    public class Goals : MonoBehaviour
    {
        [Serializable]
        public struct Goal { public int harvests; public string reward; public GameObject arrives; }

        public Goal[] goals;
        public int Harvested { get; private set; }

        int Current => Array.FindIndex(goals, g => Harvested < g.harvests);

        public void AddHarvest()
        {
            int before = Current;
            Harvested++;
            if (before >= 0 && Harvested >= goals[before].harvests) Reach(goals[before]);
            Show();
        }

        void Reach(Goal g)
        {
            World.I.sound.Play(Sound.Goal);
            World.I.hud.Announce(g.reward);
            if (!g.arrives) return;
            g.arrives.SetActive(true);
            World.I.effects.Burst(Effect.Star, g.arrives.transform.position + Vector3.up * .5f, 24);
        }

        public void Restore(int harvested)
        {
            Harvested = harvested;
            foreach (Goal g in goals)
                if (g.arrives) g.arrives.SetActive(harvested >= g.harvests);
            Show();
        }

        void Show()
        {
            int i = Current;
            int from = i > 0 ? goals[i - 1].harvests : 0;
            World.I.hud.ShowScore(Harvested, i < 0 ? "All goals done!" : $"Harvest {goals[i].harvests - from} crops",
                i < 0 ? 1 : (Harvested - from) / (float)(goals[i].harvests - from), i < 0 ? "" : $"{Harvested - from}/{goals[i].harvests - from}");
        }
    }
}
