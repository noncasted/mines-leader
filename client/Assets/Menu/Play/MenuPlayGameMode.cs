using System;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Play
{
    [DisallowMultipleComponent]
    public class MenuPlayGameMode : MonoBehaviour
    {
        [SerializeField] private Image _plate;
        [SerializeField] private Image _icon;
        [SerializeField] private TMP_Text _name;
        [SerializeField] private TMP_Text _description;
        [SerializeField] private Button _button;

        public GameMatchType Type { get; private set; }
        public bool IsTutorial { get; private set; }
        public bool IsCampaign { get; private set; }

        public void Setup(IGameModeDefinition definition)
        {
            IsTutorial = false;
            IsCampaign = false;
            Type = definition.Type;
            _name.text = definition.Name;
            _description.text = definition.Description;
            _icon.sprite = definition.Image;
            SetSelected(false);
        }

        public void SetupTutorial(string title, string description, Sprite icon)
        {
            IsTutorial = true;
            IsCampaign = false;
            _name.text = title;
            _description.text = description;
            _icon.sprite = icon;
            SetSelected(false);
        }

        public void SetupCampaign(string title, string description, Sprite icon)
        {
            IsTutorial = false;
            IsCampaign = true;
            _name.enableAutoSizing = true;
            _name.fontSizeMin = 34f;
            _name.fontSizeMax = 64f;
            _name.text = title;
            _description.text = description;
            _icon.sprite = icon;
            _icon.preserveAspect = true;
            _icon.rectTransform.sizeDelta = new Vector2(104f, 104f);
            SetSelected(false);
        }

        public void SetDescription(string description)
        {
            _description.text = description;
        }

        public void SetSelected(bool selected)
        {
            _plate.sprite = selected == true ? Sprites.MenuPlay.PlateSelected : Sprites.MenuPlay.PlateBase;
        }

        public void ListenClick(IReadOnlyLifetime lifetime, Action callback)
        {
            _button.ListenClick(lifetime, callback.Invoke);
        }
    }
}
