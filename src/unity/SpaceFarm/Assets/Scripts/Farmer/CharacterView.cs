using UnityEngine;

namespace SpaceFarm
{
    /// <summary>The animated model of a character. Keeps the steps in time with the ground speed.</summary>
    public class CharacterView : MonoBehaviour
    {
        public Animator animator;
        [Tooltip("Speed in metres per second the steps were animated for")] public float walkSpeed = .46f, runSpeed = 1.28f;
        [Tooltip("Parts that are tiny when not in use")] public Transform[] props;
        public Transform hips;
        string playing;

        void OnEnable() => playing = null;

        public void Play(string motion, float rate = 1, float blend = .14f)
        {
            animator.speed = rate;
            if (motion == playing) return;
            animator.CrossFadeInFixedTime(motion, blend, 0, 0);
            playing = motion;
        }

        public void Restart(string motion)
        {
            playing = null;
            Play(motion);
        }

        public void Move(float speed, float runFrom = .85f)
        {
            if (speed < .05f) Play("idle");
            else if (speed < runFrom || runSpeed <= 0) Play("walk", speed / walkSpeed);
            else Play("run", speed / runSpeed);
        }

        void LateUpdate()
        {
            foreach (Transform p in props)                   // hide unused props inside the body
                if (p.localScale.x < .02f) p.position = hips.position;
        }
    }
}
