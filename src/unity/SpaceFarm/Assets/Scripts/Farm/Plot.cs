using UnityEngine;

namespace SpaceFarm
{
    /// <summary>A soil patch: empty, growing, thirsty or ripe.</summary>
    public class Plot : MonoBehaviour, IUsable
    {
        public int cropIndex;
        public Renderer soil;
        public Material dry, wet;
        public Bubble bubble;

        int stage = -1;                                      // -1 is empty
        bool watered;
        float growth;                                        // seconds since watering
        GameObject plant;
        Pop pop;

        CropKind Kind => World.I.crops[cropIndex];
        public bool Empty => stage < 0;
        public bool Ripe => stage >= 0 && stage == Kind.LastStage;
        public bool Thirsty => stage >= 0 && !Ripe && !watered;
        public Vector3 Position => transform.position;
        public float StandDistance => .92f;
        public float Politeness => Empty ? .35f : 0;           // empty soil is not urgent

        void Awake() => pop = gameObject.AddComponent<Pop>();
        void OnEnable() => World.I.Usables.Add(this);
        void OnDisable() => World.I.Usables.Remove(this);
        void Start() => Refresh(false);

        void Update()
        {
            if (!watered || Ripe || Empty) return;
            growth += Time.deltaTime;
            if (growth < Kind.growSeconds[Mathf.Min(stage, Kind.growSeconds.Length - 1)]) return;
            stage++;
            watered = false;
            growth = 0;
            Refresh(true);
            World.I.sound.Play(Sound.Grow, .7f);
            World.I.effects.Burst(Effect.Star, Position + Vector3.up * .25f, Ripe ? 12 : 5);
        }

        public FarmTask NextTask()
        {
            if (Empty) return new PlantTask(this);
            if (Ripe) return new HarvestTask(this);
            return Thirsty ? new WaterTask(this) : null;
        }

        public void Sow()
        {
            stage = 0;
            watered = false;
            growth = 0;
            Refresh(true);
            World.I.sound.Play(Sound.Plant);
            World.I.effects.Burst(Effect.Dust, Position + Vector3.up * .1f, 10);
        }

        public void Wet()
        {
            watered = true;
            growth = 0;
            Refresh(false);
            pop.Play(plant.transform, .9f);
            World.I.effects.Burst(Effect.Drop, Position + Vector3.up * .15f, 22);
        }

        public void Pick()
        {
            World.I.effects.Burst(Effect.Star, Position + Vector3.up * .35f, 18);
            World.I.sound.Play(Sound.Harvest);
            stage = -1;
            watered = false;
            Refresh(false);
            World.I.goals.AddHarvest();
        }

        void Refresh(bool bounce)
        {
            if (plant) Destroy(plant);
            plant = null;
            if (!Empty)
            {
                plant = Instantiate(Kind.stages[stage], transform);
                plant.transform.localPosition = Vector3.zero;
                if (bounce) pop.Play(plant.transform, .2f);
            }
            soil.sharedMaterial = watered ? wet : dry;
            if (Thirsty) bubble.Show(TaskIcon.Water);
            else if (Ripe) bubble.Show(TaskIcon.Harvest);
            else bubble.Hide();
        }

        public SaveGame.PlotState State
        {
            get => new SaveGame.PlotState { crop = cropIndex, stage = stage, wet = watered, growth = growth };
            set
            {
                stage = Mathf.Clamp(value.stage, -1, Kind.LastStage);
                watered = value.wet && stage >= 0 && !Ripe;
                growth = value.growth;
                Refresh(false);
            }
        }
    }
}
