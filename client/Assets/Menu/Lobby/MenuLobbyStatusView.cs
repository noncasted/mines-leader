using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Lobby
{
    [DisallowMultipleComponent]
    public class MenuLobbyStatusView : MonoBehaviour
    {
        [SerializeField] private Image _background;
        [SerializeField] private Image _icon;
        [SerializeField] private TMP_Text _text;
        [SerializeField] private Sprite _neutralSprite;
        [SerializeField] private Sprite _okSprite;
        [SerializeField] private Sprite _errorSprite;
        [SerializeField] private Sprite _checkIcon;
        [SerializeField] private Sprite _errorIcon;

        private static readonly Color NeutralTextColor = new(0.65882355f, 0.70980394f, 0.69803923f, 1f);
        private static readonly Color CheckingTextColor = new(0.9098039f, 0.75686276f, 0.4392157f, 1f);
        private static readonly Color OkTextColor = new(0.8156863f, 0.85490197f, 0.5686275f, 1f);
        private static readonly Color OkIconColor = new(0.65882355f, 0.7921569f, 0.34509805f, 1f);
        private static readonly Color ErrorTextColor = new(0.92156863f, 0.92941177f, 0.9137255f, 1f);
        private static readonly Color ErrorIconColor = new(0.85490197f, 0.5254902f, 0.24313726f, 1f);

        public void ShowHint(string message)
        {
            _background.sprite = _neutralSprite;
            _icon.gameObject.SetActive(false);
            _text.color = NeutralTextColor;
            _text.alignment = TextAlignmentOptions.Center;
            _text.text = message;
        }

        public void ShowChecking(string message)
        {
            _background.sprite = _neutralSprite;
            _icon.gameObject.SetActive(false);
            _text.color = CheckingTextColor;
            _text.alignment = TextAlignmentOptions.Center;
            _text.text = message;
        }

        public void ShowSuccess(string message)
        {
            _background.sprite = _okSprite;
            _icon.sprite = _checkIcon;
            _icon.color = OkIconColor;
            _icon.gameObject.SetActive(true);
            _text.color = OkTextColor;
            _text.alignment = TextAlignmentOptions.MidlineLeft;
            _text.text = message;
        }

        public void ShowError(string message)
        {
            _background.sprite = _errorSprite;
            _icon.sprite = _errorIcon;
            _icon.color = ErrorIconColor;
            _icon.gameObject.SetActive(true);
            _text.color = ErrorTextColor;
            _text.alignment = TextAlignmentOptions.MidlineLeft;
            _text.text = message;
        }
    }
}
