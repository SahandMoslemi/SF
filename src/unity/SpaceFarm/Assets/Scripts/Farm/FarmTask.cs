using UnityEngine;

namespace SpaceFarm
{
    /// <summary>One action as an object (command pattern), so it can wait, start late, or be dropped.</summary>
    public abstract class FarmTask
    {
        public readonly IUsable Target;
        protected FarmTask(IUsable target) => Target = target;

        public abstract string Label { get; }
        public abstract TaskIcon Icon { get; }
        public abstract string Motion { get; }
        /// <summary>Seconds the farmer is busy, and the moment the result happens.</summary>
        public abstract float Seconds { get; }
        public abstract float HitAt { get; }

        /// <summary>False when things changed while the farmer was walking there.</summary>
        public virtual bool StillValid => Target.NextTask()?.GetType() == GetType();
        public virtual void Begin() { }
        /// <summary>Called every frame while busy.</summary>
        public virtual void During(float clock) { }
        public abstract void Finish();
    }

    public enum TaskIcon { Plant, Water, Harvest, Heart }

    public class PlantTask : FarmTask
    {
        readonly Plot plot;
        public PlantTask(Plot p) : base(p) => plot = p;
        public override string Label => "Plant";
        public override TaskIcon Icon => TaskIcon.Plant;
        public override string Motion => "harvest";          // the same bend down to the soil
        public override float Seconds => .95f;
        public override float HitAt => .60f;
        public override void Finish() => plot.Sow();
    }

    public class WaterTask : FarmTask
    {
        readonly Plot plot;
        public WaterTask(Plot p) : base(p) => plot = p;
        public override string Label => "Water";
        public override TaskIcon Icon => TaskIcon.Water;
        public override string Motion => "water";
        public override float Seconds => 2.45f;
        public override float HitAt => 1.5f;
        public override void Begin() => World.I.sound.Play(Sound.Water);

        float next = .5f;
        public override void During(float clock)
        {
            if (clock < next || clock > 2f) return;
            next += .07f;
            Vector3 spout = Vector3.Lerp(World.I.farmer.transform.position, plot.Position, .62f);
            World.I.effects.Burst(Effect.Drop, spout + Vector3.up * .22f, 2);
        }
        public override void Finish() => plot.Wet();
    }

    public class HarvestTask : FarmTask
    {
        readonly Plot plot;
        public HarvestTask(Plot p) : base(p) => plot = p;
        public override string Label => "Harvest";
        public override TaskIcon Icon => TaskIcon.Harvest;
        public override string Motion => "harvest";
        public override float Seconds => 2.15f;
        public override float HitAt => .80f;
        public override void Finish() => plot.Pick();
    }

    public class PetTask : FarmTask
    {
        readonly Animal animal;
        public PetTask(Animal a) : base(a) => animal = a;
        public override string Label => "Hello!";
        public override TaskIcon Icon => TaskIcon.Heart;
        public override string Motion => "wave";
        public override float Seconds => 1.9f;
        public override float HitAt => .45f;
        public override void Begin() => animal.Wait(World.I.farmer.transform.position);
        public override void Finish() => animal.BeHappy();
    }
}
