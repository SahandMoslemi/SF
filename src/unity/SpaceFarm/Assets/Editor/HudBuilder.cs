using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.InputSystem.UI;
using UnityEngine.UI;

namespace SpaceFarm.Editing
{
    /// <summary>Builds the buttons and texts.</summary>
    public class HudBuilder
    {
        static readonly Color Ink = new Color(.42f, .27f, .23f), Gold = new Color(1, .80f, .34f);
        readonly World world;
        readonly Font font = SceneBuilder.Load<Font>("Assets/Fonts/Baloo2-Bold.ttf");

        public HudBuilder(World w) => world = w;

        static Sprite Picture(string n) => SceneBuilder.Load<Sprite>($"Assets/Art/UI/{n}.png");

        static RectTransform Box(string name, Transform parent, Vector2 anchor, Vector2 at, Vector2 size)
        {
            var r = new GameObject(name, typeof(RectTransform)).GetComponent<RectTransform>();
            r.SetParent(parent, false);
            r.anchorMin = r.anchorMax = r.pivot = anchor;
            r.anchoredPosition = at;
            r.sizeDelta = size;
            return r;
        }

        static Image Add(RectTransform r, string picture, bool touch = false)
        {
            var i = r.gameObject.AddComponent<Image>();
            i.sprite = Picture(picture);
            i.type = picture == "panel" ? Image.Type.Sliced : Image.Type.Simple;
            i.raycastTarget = touch;
            return i;
        }

        Text Write(RectTransform r, string text, int size, TextAnchor align)
        {
            var t = r.gameObject.AddComponent<Text>();
            t.font = font;
            t.fontSize = size;
            t.text = text;
            t.color = Ink;
            t.alignment = align;
            t.raycastTarget = false;
            t.horizontalOverflow = HorizontalWrapMode.Overflow;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            return t;
        }

        static void Fill(RectTransform r, float l = 0, float b = 0, float rgt = 0, float t = 0)
        {
            r.anchorMin = Vector2.zero;
            r.anchorMax = Vector2.one;
            r.offsetMin = new Vector2(l, b);
            r.offsetMax = new Vector2(-rgt, -t);
        }

        public void Build()
        {
            var canvas = new GameObject("Hud", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster));
            canvas.GetComponent<Canvas>().renderMode = RenderMode.ScreenSpaceOverlay;
            var scaler = canvas.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1600, 740);
            scaler.matchWidthOrHeight = 1;
            var events = new GameObject("Events", typeof(EventSystem), typeof(InputSystemUIInputModule));
            events.GetComponent<EventSystem>().sendNavigationEvents = false;
            events.GetComponent<InputSystemUIInputModule>().AssignDefaultActions();

            RectTransform safe = Box("Safe area", canvas.transform, Vector2.zero, Vector2.zero, Vector2.zero);
            Fill(safe);
            safe.gameObject.AddComponent<SafeArea>();
            var hud = canvas.AddComponent<Hud>();
            world.hud = hud;
            Walking(safe);
            Action(safe);
            Farmer(hud, safe);
            Goal(hud, safe);
            Message(hud, safe);
        }

        void Walking(Transform parent)
        {
            RectTransform area = Box("Stick", parent, Vector2.zero, Vector2.zero, Vector2.zero);
            area.anchorMax = new Vector2(.5f, .78f);
            area.offsetMin = area.offsetMax = Vector2.zero;
            var touch = area.gameObject.AddComponent<Image>();
            touch.color = Color.clear;
            var stick = area.gameObject.AddComponent<Stick>();
            stick.ring = Box("Ring", area, Vector2.zero, new Vector2(190, 170), new Vector2(210, 210));
            stick.ring.pivot = new Vector2(.5f, .5f);
            Add(stick.ring, "stick_base");
            stick.group = stick.ring.gameObject.AddComponent<CanvasGroup>();
            stick.group.alpha = .6f;
            stick.group.blocksRaycasts = false;
            stick.knob = Box("Knob", stick.ring, new Vector2(.5f, .5f), Vector2.zero, new Vector2(92, 92));
            Add(stick.knob, "stick_knob");
        }

        void Action(Transform parent)
        {
            RectTransform r = Box("Action", parent, new Vector2(1, 0), new Vector2(-148, 158), new Vector2(190, 190));
            r.pivot = new Vector2(.5f, .5f);
            Add(r, "button", true);
            var b = r.gameObject.AddComponent<ActionButton>();
            b.group = r.gameObject.AddComponent<CanvasGroup>();
            b.pictures = new[] { Picture("icon_plant"), Picture("icon_water"), Picture("icon_harvest"), Picture("icon_heart") };
            b.icon = Add(Box("Icon", r, new Vector2(.5f, .5f), new Vector2(0, 2), new Vector2(132, 132)), "icon_plant");
            RectTransform tag = Box("Label", r, new Vector2(.5f, 0), new Vector2(0, -44), new Vector2(180, 50));
            b.label = Write(tag, "", 36, TextAnchor.MiddleCenter);
            b.label.color = new Color(1, .98f, .94f);
            var edge = tag.gameObject.AddComponent<Outline>();
            edge.effectColor = Ink;
            edge.effectDistance = new Vector2(2.5f, 2.5f);
        }

        void Farmer(Hud hud, Transform parent)
        {
            RectTransform pill = Box("Score", parent, new Vector2(0, 1), new Vector2(92, -34), new Vector2(210, 74));
            Add(pill, "panel");
            Add(Box("Berry", pill, new Vector2(0, .5f), new Vector2(52, 3), new Vector2(62, 62)), "icon_harvest");
            RectTransform number = Box("Number", pill, new Vector2(.5f, .5f), new Vector2(44, -1), new Vector2(90, 60));
            hud.score = Write(number, "0", 40, TextAnchor.MiddleCenter);
            RectTransform face = Box("Swap farmer", parent, new Vector2(0, 1), new Vector2(22, -14), new Vector2(116, 116));
            Image frame = Add(face, "button", true);
            hud.swap = face.gameObject.AddComponent<Button>();
            hud.swap.targetGraphic = frame;
            hud.boy = Picture("boy_portrait");
            hud.girl = Picture("girl_portrait");
            RectTransform window = Box("Window", face, new Vector2(.5f, .5f), Vector2.zero, new Vector2(100, 100));
            Image round = Add(window, "dot");
            round.color = new Color(.75f, .90f, .86f);
            window.gameObject.AddComponent<Mask>().showMaskGraphic = true;
            hud.portrait = Add(Box("Face", window, new Vector2(.5f, 1), new Vector2(0, 2), new Vector2(158, 158)), "boy_portrait");
        }

        void Goal(Hud hud, Transform parent)
        {
            RectTransform box = Box("Goal", parent, new Vector2(1, 1), new Vector2(-24, -20), new Vector2(330, 104));
            Add(box, "panel");
            hud.goal = Write(Box("Text", box, new Vector2(.5f, 1), new Vector2(0, -12), new Vector2(290, 40)), "", 29, TextAnchor.MiddleCenter);
            RectTransform track = Box("Track", box, new Vector2(0, 0), new Vector2(28, 22), new Vector2(205, 22));
            Add(track, "panel").color = new Color(.86f, .78f, .72f);
            track.GetComponent<Image>().pixelsPerUnitMultiplier = 4;
            RectTransform bar = Box("Bar", track, Vector2.zero, Vector2.zero, Vector2.zero);
            Fill(bar);
            hud.bar = Add(bar, "panel");
            hud.bar.color = Gold;
            hud.bar.pixelsPerUnitMultiplier = 4;
            hud.progress = Write(Box("Count", box, new Vector2(1, 0), new Vector2(-24, 13), new Vector2(70, 40)), "", 27, TextAnchor.MiddleRight);
        }

        void Message(Hud hud, Transform parent)
        {
            RectTransform box = Box("Message", parent, new Vector2(.5f, 1), new Vector2(0, -138), new Vector2(560, 96));
            Add(box, "panel");
            hud.messageBox = box.gameObject.AddComponent<CanvasGroup>();
            hud.messageBox.blocksRaycasts = false;
            hud.messageBox.alpha = 0;
            RectTransform t = Box("Text", box, new Vector2(.5f, .5f), Vector2.zero, new Vector2(520, 80));
            hud.message = Write(t, "", 40, TextAnchor.MiddleCenter);
        }
    }
}
