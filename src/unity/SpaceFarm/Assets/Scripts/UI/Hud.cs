using UnityEngine;
using UnityEngine.UI;

namespace SpaceFarm
{
    /// <summary>Score, goal, swap button and messages.</summary>
    public class Hud : MonoBehaviour
    {
        public Text score, goal, progress, message;
        public Image bar, portrait;
        public Sprite boy, girl;
        public CanvasGroup messageBox;
        public Button swap;
        float messageLeft, scorePop;

        void Start()
        {
            swap.onClick.AddListener(() => World.I.farmer.SwapByPlayer());
            messageBox.alpha = 0;
        }

        public void ShowScore(int harvested, string goalText, float done, string progressText)
        {
            score.text = harvested.ToString();
            goal.text = goalText;
            progress.text = progressText;
            bar.rectTransform.anchorMax = new Vector2(Mathf.Clamp01(Mathf.Max(done, .001f)), 1);
            bar.enabled = done > .04f;
            scorePop = 1;
        }

        public void Announce(string text)
        {
            message.text = text;
            messageLeft = 3.8f;
        }

        void Update()
        {
            messageLeft -= Time.deltaTime;
            messageBox.alpha = Mathf.MoveTowards(messageBox.alpha, messageLeft > 0 ? 1 : 0, Time.deltaTime * 4);
            messageBox.transform.localScale = Vector3.one * Mathf.Lerp(.85f, 1, messageBox.alpha);
            scorePop = Mathf.MoveTowards(scorePop, 0, Time.deltaTime * 3);
            score.transform.localScale = Vector3.one * (1 + .35f * scorePop * scorePop);
            portrait.sprite = World.I.farmer.IsGirl ? girl : boy;
        }
    }
}
