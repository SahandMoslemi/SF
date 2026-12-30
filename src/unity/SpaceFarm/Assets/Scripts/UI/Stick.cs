using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem;

namespace SpaceFarm
{
    /// <summary>Touch anywhere on the left side to walk. Arrow keys and WASD work too.</summary>
    public class Stick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public RectTransform ring, knob;
        public CanvasGroup group;
        public float range = 95;
        RectTransform area;
        Vector2 home, value;
        int finger = int.MinValue;

        void Awake()
        {
            area = (RectTransform)transform;
            home = ring.anchoredPosition;
        }

        void Start() => World.I.farmer.Steering ??= Read;

        void OnDisable() => Release();

        public Vector2 Read()
        {
            Keyboard k = Keyboard.current;
            if (k == null) return value;
            Vector2 keys = new Vector2((k.dKey.isPressed || k.rightArrowKey.isPressed ? 1 : 0) - (k.aKey.isPressed || k.leftArrowKey.isPressed ? 1 : 0),
                (k.wKey.isPressed || k.upArrowKey.isPressed ? 1 : 0) - (k.sKey.isPressed || k.downArrowKey.isPressed ? 1 : 0));
            return keys == Vector2.zero ? value : keys.normalized;
        }

        bool Local(PointerEventData e, out Vector2 p) =>
            RectTransformUtility.ScreenPointToLocalPointInRectangle(area, e.position, e.pressEventCamera, out p);

        public void OnPointerDown(PointerEventData e)
        {
            if (finger != int.MinValue || !Local(e, out Vector2 p)) return;
            finger = e.pointerId;
            ring.anchoredPosition = p - area.rect.min;       // the ring is anchored to the lower left corner
            group.alpha = 1;
        }

        public void OnDrag(PointerEventData e)
        {
            if (e.pointerId != finger || !Local(e, out Vector2 p)) return;
            Vector2 d = Vector2.ClampMagnitude(p - area.rect.min - ring.anchoredPosition, range);
            knob.anchoredPosition = d;
            value = d / range;
        }

        public void OnPointerUp(PointerEventData e) { if (e.pointerId == finger) Release(); }

        void Release()
        {
            finger = int.MinValue;
            value = Vector2.zero;
            knob.anchoredPosition = Vector2.zero;
            ring.anchoredPosition = home;
            group.alpha = .6f;
        }
    }
}
