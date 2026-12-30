using System;
using UnityEngine;

namespace SpaceFarm
{
    /// <summary>The player: walks with the stick and does farm tasks with one button.</summary>
    public class Farmer : MonoBehaviour
    {
        public CharacterView boy, girl;
        public float topSpeed = 2.0f, reach = 1.55f, body = .22f;

        /// <summary>Where the walking direction comes from (stick, keyboard or a test).</summary>
        public Func<Vector2> Steering;

        const float Remember = .7f;                          // a press this early is not lost
        CharacterView view;
        FarmTask task;                                       // the one being done or walked to
        bool acting, hit;
        float clock, pressedAt = -10, speed, stepClock, moved;

        public bool IsGirl => view == girl;
        public bool Busy => task != null;
        public FarmTask Suggestion { get; private set; }

        void Awake() => Swap(false);

        public void Swap(bool toGirl)
        {
            view = toGirl ? girl : boy;
            boy.gameObject.SetActive(!toGirl);
            girl.gameObject.SetActive(toGirl);
        }

        public void SwapByPlayer()
        {
            if (Busy) return;
            Swap(!IsGirl);
            World.I.effects.Burst(Effect.Star, transform.position + Vector3.up * .8f, 16);
            World.I.sound.Play(Sound.Love);
            view.Restart("wave");
            cheer = 1.6f;
        }

        public void Press() => pressedAt = Time.time;

        float cheer;                                         // seconds left of a wave

        void Update()
        {
            Vector2 stick = Vector2.ClampMagnitude(Steering?.Invoke() ?? Vector2.zero, 1);
            bool moving = stick.magnitude > .12f;
            if (task == null) Suggestion = World.I.FindTask(transform.position, transform.forward, reach);

            if (acting) Act(moving);
            else if (task != null) Approach(moving);
            else Walk(stick, moving);

            if (task == null && Time.time - pressedAt < Remember && Suggestion != null) Take(Suggestion);
        }

        void Take(FarmTask t)
        {
            pressedAt = -10;
            task = t;
            clock = 0;
            acting = hit = false;
        }

        void Walk(Vector2 stick, bool moving)
        {
            float wanted = moving ? Mathf.InverseLerp(.12f, .95f, stick.magnitude) * (topSpeed - .45f) + .45f : 0;
            speed = Mathf.MoveTowards(speed, wanted, Time.deltaTime * 9);
            if (moving)
            {
                cheer = 0;
                Step(new Vector3(stick.x, 0, stick.y).normalized);
            }
            else if (speed > .05f) Step(transform.forward);
            else moved = 0;
            cheer -= Time.deltaTime;
            if (cheer <= 0) view.Move(moved);                // real speed, so nobody runs on the spot at a wall
        }

        /// <summary>Goes to the right place next to the target.</summary>
        void Approach(bool moving)
        {
            clock += Time.deltaTime;
            Vector3 to = task.Target.Position - transform.position;
            to.y = 0;
            float gap = to.magnitude - task.Target.StandDistance;
            if ((moving && clock > .25f) || !task.StillValid) { task = null; return; }
            Face(to, 14);
            bool facing = Vector3.Angle(transform.forward, to) < 8;
            if (Mathf.Abs(gap) > .06f && clock < 1.2f)
            {
                speed = Mathf.MoveTowards(speed, 1.1f, Time.deltaTime * 9);
                Vector3 step = to.normalized * Mathf.Sign(gap) * Mathf.Min(Mathf.Abs(gap), speed * Time.deltaTime);
                transform.position = World.I.ground.Free(transform.position + step, body);
                view.Move(speed, 10);
                return;
            }
            speed = 0;
            if (!facing && clock < 1.5f) { view.Move(0); return; }
            acting = true;
            clock = 0;
            task.Begin();
            view.Restart(task.Motion);
        }

        void Act(bool moving)
        {
            clock += Time.deltaTime;
            Vector3 to = task.Target.Position - transform.position;
            to.y = 0;
            Face(to, 10);
            task.During(clock);
            if (!hit && clock >= task.HitAt)
            {
                hit = true;
                task.Finish();
            }
            if (clock < task.Seconds && !(hit && moving && clock > task.HitAt + .25f)) return;   // moving skips the end
            task = null;
            acting = false;
        }

        void Step(Vector3 direction)
        {
            Face(direction, 12);
            Vector3 before = transform.position;
            transform.position = World.I.ground.Free(before + direction * speed * Time.deltaTime, body);
            float real = (transform.position - before).magnitude / Mathf.Max(Time.deltaTime, 1e-4f);
            moved = Mathf.Lerp(moved, real, 1 - Mathf.Exp(-25 * Time.deltaTime));
            stepClock += real * Time.deltaTime;
            if (stepClock < .42f) return;
            stepClock = 0;
            World.I.sound.Play(Sound.Step, .5f);
            if (speed > 1.3f) World.I.effects.Burst(Effect.Dust, before + Vector3.up * .04f, 2);
        }

        void Face(Vector3 direction, float quick)
        {
            if (direction.sqrMagnitude < 1e-5f) return;
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(direction), 1 - Mathf.Exp(-quick * Time.deltaTime));
        }
    }
}
