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
        private static readonly Color TitleIdle = new(0.922f, 0.929f, 0.914f, 1f);
        private static readonly Color TitleSelected = new(0.910f, 0.757f, 0.439f, 1f);
        private static readonly Color DescIdle = new(0.506f, 0.592f, 0.588f, 1f);
        private static readonly Color DescSelected = new(0.906f, 0.835f, 0.702f, 1f);

        private static readonly Color GlowCampaign = new(0.251f, 0.153f, 0.318f, 1f);
        private static readonly Color GlowTimeLimited = new(0.090f, 0.125f, 0.220f, 1f);
        private static readonly Color GlowClassic = new(0.459f, 0.141f, 0.220f, 1f);
        private static readonly Color GlowTutorial = new(0.098f, 0.200f, 0.176f, 1f);

        [SerializeField] private Image _plate;
        [SerializeField] private Image _glow;
        [SerializeField] private Image _icon;
        [SerializeField] private TMP_Text _name;
        [SerializeField] private TMP_Text _description;
        [SerializeField] private Button _button;
        [SerializeField] private Sprite _plateBase;
        [SerializeField] private Sprite _plateSelected;
        [SerializeField] private Sprite _campaignIcon;
        [SerializeField] private Sprite _campaignIconSelected;
        [SerializeField] private Sprite _timeLimitedIcon;
        [SerializeField] private Sprite _timeLimitedIconSelected;
        [SerializeField] private Sprite _classicIcon;
        [SerializeField] private Sprite _classicIconSelected;
        [SerializeField] private Sprite _tutorialIcon;
        [SerializeField] private Sprite _tutorialIconSelected;

        private Sprite _idleIcon;
        private Sprite _selectedIcon;

        public GameMatchType Type { get; private set; }
        public bool IsTutorial { get; private set; }
        public bool IsCampaign { get; private set; }

        public void Setup(IGameModeDefinition definition)
        {
            IsTutorial = false;
            IsCampaign = false;
            Type = definition.Type;
            ConfigureTitle(definition.Name);
            _description.text = definition.Description;

            if (definition.Type == GameMatchType.TimeLimited)
                ConfigureVisuals(_timeLimitedIcon, _timeLimitedIconSelected, GlowTimeLimited);
            else if (definition.Type == GameMatchType.LastManStanding)
                ConfigureVisuals(_classicIcon, _classicIconSelected, GlowClassic);
            else
                ConfigureVisuals(definition.Image, definition.Image, GlowClassic);

            SetSelected(false);
        }

        public void SetupTutorial(string title, string description, Sprite icon)
        {
            IsTutorial = true;
            IsCampaign = false;
            ConfigureTitle(title);
            _description.text = description;
            ConfigureVisuals(_tutorialIcon, _tutorialIconSelected, GlowTutorial);
            SetSelected(false);
        }

        public void SetupCampaign(string title, string description, Sprite icon)
        {
            IsTutorial = false;
            IsCampaign = true;
            ConfigureTitle(title);
            _description.text = description;
            ConfigureVisuals(_campaignIcon, _campaignIconSelected, GlowCampaign);
            SetSelected(false);
        }

        public void SetDescription(string description)
        {
            _description.text = description;
        }

        public void SetSelected(bool selected)
        {
            _plate.sprite = selected ? _plateSelected : _plateBase;
            _glow.gameObject.SetActive(selected == false);
            _icon.sprite = selected ? _selectedIcon : _idleIcon;
            _name.color = selected ? TitleSelected : TitleIdle;
            _description.color = selected ? DescSelected : DescIdle;
        }

        public void ListenClick(IReadOnlyLifetime lifetime, Action callback)
        {
            _button.ListenClick(lifetime, callback.Invoke);
        }

        private void ConfigureTitle(string title)
        {
            _name.enableAutoSizing = true;
            _name.fontSizeMin = 34f;
            _name.fontSizeMax = 56f;
            _name.text = title;
        }

        private void ConfigureVisuals(Sprite idleIcon, Sprite selectedIcon, Color idleGlow)
        {
            _idleIcon = idleIcon;
            _selectedIcon = selectedIcon;
            _icon.preserveAspect = true;
            _glow.color = idleGlow;
        }
    }
}
