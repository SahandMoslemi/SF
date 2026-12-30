using UnityEngine;

namespace SpaceFarm
{
    /// <summary>Walks around, snacks, rests, and is happy when greeted. Each kind picks its own motions.</summary>
    public abstract class Animal : MonoBehaviour, IUsable
    {
        public CharacterView view;
        public Bubble bubble;
        public float body = .45f, pace = .42f;

        protected abstract string Snack { get; }
        protected abstract string Joy { get; }

        enum Mood { Rest, Snack, Walk, Wait, Happy }
        Mood mood;
        float left, lonely;
        Vector3 goal, look;

        public Vector3 Position => transform.position;
        public float StandDistance => body + .62f;
        public float Politeness => .5f;                       // plants first, unless the farmer faces the animal

        void OnEnable()
        {
            World.I.Usables.Add(this);
            lonely = Random.Range(4f, 14f);
            Enter(Mood.Rest, Random.Range(.5f, 2.5f));
        }

        void OnDisable() => World.I.Usables.Remove(this);

        /// <summary>Only asks for attention when lonely, so plots stay easy to use.</summary>
        public FarmTask NextTask() => lonely <= 0 && mood != Mood.Happy ? new PetTask(this) : null;

        public void Wait(Vector3 from)
        {
            look = from - transform.position;
            Enter(Mood.Wait, 2.5f);
        }

        public void BeHappy()
        {
            lonely = Random.Range(25f, 45f);
            bubble.Hide();
            Enter(Mood.Happy, 2.2f);
            World.I.sound.Play(Sound.Love);
            World.I.effects.Burst(Effect.Heart, transform.position + Vector3.up * .9f, 9);
        }

        void Enter(Mood next, float seconds)
        {
            mood = next;
            left = seconds;
            if (next == Mood.Happy) view.Restart(Joy);
            else if (next == Mood.Snack) view.Play(Snack);
            else if (next != Mood.Walk) view.Play("idle");
        }

        void Update()
        {
            left -= Time.deltaTime;
            if (lonely > 0 && (lonely -= Time.deltaTime) <= 0) bubble.Show(TaskIcon.Heart);
            if (mood == Mood.Walk) Walk();
            if (mood == Mood.Wait) Turn(look, 5);
            if (left <= 0) Choose();
        }

        void Choose()
        {
            float dice = Random.value;
            if (dice < .25f) Enter(Mood.Rest, Random.Range(1.5f, 3.5f));
            else if (dice < .5f) Enter(Mood.Snack, Random.Range(2.5f, 5f));
            else
            {
                for (int i = 0; i < 8; i++)
                {
                    Vector2 r = Random.insideUnitCircle * 2.6f;
                    goal = transform.position + new Vector3(r.x, 0, r.y);
                    if (r.magnitude > .8f && World.I.ground.IsFree(goal, body)) { Enter(Mood.Walk, 9); return; }
                }
                Enter(Mood.Rest, 1);
            }
        }

        void Walk()
        {
            Vector3 to = goal - transform.position;
            to.y = 0;
            Turn(to, 3.2f);
            float ahead = Mathf.Clamp01(Vector3.Dot(transform.forward, to.normalized));
            float speed = pace * Mathf.Lerp(.35f, 1, ahead);
            Vector3 wanted = transform.position + transform.forward * speed * Time.deltaTime;
            Vector3 free = World.I.ground.Free(wanted, body);
            Vector3 me = World.I.farmer.transform.position - free;
            bool blocked = (free - wanted).magnitude > speed * Time.deltaTime * .6f || (me.magnitude < body + .3f && Vector3.Dot(me, transform.forward) > 0);
            if (to.magnitude < .15f || blocked) { left = 0; return; }
            transform.position = free;
            view.Move(speed, 100);
        }

        void Turn(Vector3 to, float quick)
        {
            if (to.sqrMagnitude > 1e-4f)
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(to), 1 - Mathf.Exp(-quick * Time.deltaTime));
        }
    }
}
