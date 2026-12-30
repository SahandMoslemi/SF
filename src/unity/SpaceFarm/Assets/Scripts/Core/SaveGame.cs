using System;
using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Remembers the farm between visits.</summary>
    [Serializable]
    public class SaveGame
    {
        public static string Key = "farm";
        public int harvested;
        public bool girl;
        public PlotState[] plots;

        [Serializable]
        public struct PlotState { public int crop, stage; public bool wet; public float growth; }

        public static void Save(World w)
        {
            var s = new SaveGame { harvested = w.goals.Harvested, girl = w.farmer.IsGirl, plots = Array.ConvertAll(w.plots, p => p.State) };
            PlayerPrefs.SetString(Key, JsonUtility.ToJson(s));
            PlayerPrefs.Save();
        }

        public static void Load(World w)
        {
            SaveGame s = null;
            try { s = JsonUtility.FromJson<SaveGame>(PlayerPrefs.GetString(Key, "")); }
            catch (ArgumentException) { }                    // a damaged save starts a new farm
            w.goals.Restore(s?.harvested ?? 0);
            if (s == null) return;
            if (s.girl) w.farmer.Swap(true);
            for (int i = 0; s.plots != null && i < Mathf.Min(s.plots.Length, w.plots.Length); i++) w.plots[i].State = s.plots[i];
        }

        public static void Clear() => PlayerPrefs.DeleteKey(Key);
    }
}
