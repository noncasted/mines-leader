using Global.Background;
using Internal;
using Menu.Common;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Background
{
    public class MenuBackground : IMenuBackground, IScopeSetup
    {
        public MenuBackground(MenuCanvasBindings canvasBindings, IUpdater updater)
        {
            _canvasBindings = canvasBindings;
            _driver = new InteractiveBackgroundDriver(updater);
        }

        private const float TabColorLerpSpeed = 4.5f;
        private const float SearchBlendLerpSpeed = 4.0f;
        private const float MatchFoundPulseDuration = 0.65f;

        private static readonly int BaseInk0Id = Shader.PropertyToID("_BaseInk0");
        private static readonly int BaseInk1Id = Shader.PropertyToID("_BaseInk1");
        private static readonly int BaseInk2Id = Shader.PropertyToID("_BaseInk2");
        private static readonly int ThreadDimId = Shader.PropertyToID("_ThreadDim");
        private static readonly int ThreadMidId = Shader.PropertyToID("_ThreadMid");
        private static readonly int ThreadAltId = Shader.PropertyToID("_ThreadAlt");
        private static readonly int ThreadHighId = Shader.PropertyToID("_ThreadHigh");
        private static readonly int PipColorId = Shader.PropertyToID("_PipColor");
        private static readonly int NodeColorId = Shader.PropertyToID("_NodeColor");
        private static readonly int FoundColorId = Shader.PropertyToID("_FoundColor");
        private static readonly int UseExternalPhaseId = Shader.PropertyToID("_UseExternalPhase");
        private static readonly int PhaseId = Shader.PropertyToID("_Phase");
        private static readonly int SearchPhaseId = Shader.PropertyToID("_SearchPhase");
        private static readonly int SearchBlendId = Shader.PropertyToID("_SearchBlend");
        private static readonly int FoundPulseId = Shader.PropertyToID("_FoundPulse");

        private readonly MenuCanvasBindings _canvasBindings;
        private readonly InteractiveBackgroundDriver _driver;

        private MenuBackgroundTheme _current = MenuBackgroundTheme.Play;
        private MenuBackgroundTheme _target = MenuBackgroundTheme.Play;
        private MenuTab _activeTab = MenuTab.Play;

        private bool _isSearching;
        private bool _isMatchFound;
        private float _searchBlend;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            var images = new Image[]
            {
                _canvasBindings.Play.Background.Image,
                _canvasBindings.Unlocks.Background.Image,
                _canvasBindings.Decks.Background.Image,
                _canvasBindings.Profile.Background.Image,
                _canvasBindings.Settings.Background.Image
            };

            _driver.Setup(lifetime, images, BaseInk0Id, OnTick);
            _driver.Material.SetFloat(UseExternalPhaseId, 1f);
            ApplyTheme(_current);
        }

        public void SetTab(MenuTab tab)
        {
            _activeTab = tab;
            RefreshTarget();
        }

        public void SetSearching(bool isSearching)
        {
            _isSearching = isSearching;
            RefreshTarget();
        }

        public void TriggerMatchFound()
        {
            _isSearching = false;
            _isMatchFound = true;
            _driver.TriggerPulse(new BackgroundPulse
            {
                OriginUv = new Vector2(0.5f, 0.5f),
                Color = MenuBackgroundTheme.MatchFound.FoundColor,
                Radius = 2.25f,
                Duration = MatchFoundPulseDuration
            });
            RefreshTarget();
        }

        private void RefreshTarget()
        {
            if (_isMatchFound == true)
            {
                _target = MenuBackgroundTheme.MatchFound;
                return;
            }

            if (_isSearching == true)
            {
                _target = MenuBackgroundTheme.Searching;
                return;
            }

            _target = MenuBackgroundTheme.ForTab(_activeTab);
        }

        private void OnTick(float delta)
        {
            var colorLerp = 1f - Mathf.Exp(-TabColorLerpSpeed * delta);
            _current = MenuBackgroundTheme.Lerp(_current, _target, colorLerp);

            var targetSearchBlend = _isSearching == true ? 1f : 0f;
            var searchLerp = 1f - Mathf.Exp(-SearchBlendLerpSpeed * delta);
            _searchBlend = Mathf.Lerp(_searchBlend, targetSearchBlend, searchLerp);

            _driver.SetPhaseSpeeds(_current.WaveSpeed, 1.8f + 1.8f * _searchBlend);

            var material = _driver.Material;
            ApplyTheme(_current);
            material.SetFloat(PhaseId, _driver.Phase);
            material.SetFloat(SearchPhaseId, _driver.SecondaryPhase);
            material.SetFloat(SearchBlendId, _searchBlend);
            material.SetFloat(FoundPulseId, _driver.Pulses[0].Progress);
        }

        private void ApplyTheme(in MenuBackgroundTheme theme)
        {
            var material = _driver.Material;
            material.SetColor(BaseInk0Id, theme.BaseInk0);
            material.SetColor(BaseInk1Id, theme.BaseInk1);
            material.SetColor(BaseInk2Id, theme.BaseInk2);
            material.SetColor(ThreadDimId, theme.ThreadDim);
            material.SetColor(ThreadMidId, theme.ThreadMid);
            material.SetColor(ThreadAltId, theme.ThreadAlt);
            material.SetColor(ThreadHighId, theme.ThreadHigh);
            material.SetColor(PipColorId, theme.PipColor);
            material.SetColor(NodeColorId, theme.NodeColor);
            material.SetColor(FoundColorId, theme.FoundColor);
        }
    }
}
