using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace SpaceFarm
{
    /// <summary>The big button. Its picture shows what will happen.</summary>
    public class ActionButton : MonoBehaviour, IPointerDownHandler
    {
        public Image icon;
        public Text label;
        public CanvasGroup group;
        [Tooltip("In the order of the TaskIcon list")] public Sprite[] pictures;
        float size = 1, velocity;
        TaskIcon shown = (TaskIcon)(-1);

        void Update()
        {
            Farmer f = World.I.farmer;
            FarmTask t = f.Suggestion;
            bool ready = t != null && !f.Busy;
            group.alpha = Mathf.MoveTowards(group.alpha, ready ? 1 : .45f, Time.deltaTime * 6);
            if (ready && t.Icon != shown)
            {
                shown = t.Icon;
                icon.sprite = pictures[(int)shown];
                icon.enabled = true;
                velocity = 3;
            }
            label.text = ready ? t.Label : "";
            Keyboard k = Keyboard.current;
            if (k != null && (k.spaceKey.wasPressedThisFrame || k.eKey.wasPressedThisFrame)) Press();
            float dt = Mathf.Min(Time.deltaTime, .033f);
            velocity += ((1 - size) * 300 - velocity * 16) * dt;
            size += velocity * dt;
            transform.localScale = Vector3.one * size;
        }

        public void OnPointerDown(PointerEventData e) => Press();

        void Press()
        {
            size = .86f;
            World.I.sound.Play(Sound.Tap, .6f);
            World.I.farmer.Press();
        }
    }
}
