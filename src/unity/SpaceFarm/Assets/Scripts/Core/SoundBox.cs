using UnityEngine;

namespace SpaceFarm
{
    public enum Sound { Plant, Water, Grow, Harvest, Love, Goal, Step, Tap }

    /// <summary>Plays the sounds, each time a little different in pitch.</summary>
    public class SoundBox : MonoBehaviour
    {
        [Tooltip("In the order of the Sound list")] public AudioClip[] clips;
        public AudioClip music;
        AudioSource[] voices;
        int next;

        void Awake()
        {
            voices = new AudioSource[6];
            for (int i = 0; i < voices.Length; i++)
            {
                voices[i] = gameObject.AddComponent<AudioSource>();
                voices[i].playOnAwake = false;
            }
            var m = gameObject.AddComponent<AudioSource>();
            m.clip = music;
            m.loop = true;
            m.volume = .45f;
            m.Play();
        }

        public void Play(Sound s, float volume = 1)
        {
            AudioSource v = voices[next = (next + 1) % voices.Length];
            v.pitch = Random.Range(.95f, 1.06f);
            v.clip = clips[(int)s];
            v.volume = volume;
            v.Play();
        }
    }
}
