using System;
using GamePlay.Services;
using Internal;
using Meta;
using Shared;
using UnityEngine;
using Object = UnityEngine.Object;

namespace GamePlay.Players.Buffs
{
    public class PlayerBuffsList : IUpdatable
    {
        private static readonly ILog _log = Logs.Of<PlayerBuffsList>();

        public PlayerBuffsList(
            RectTransform container,
            PlayerBuffView viewPrefab,
            PlayerBuffInfo info,
            IModifiersRegistry modifiers,
            IGameInput input,
            bool showOnRight)
        {
            _container = container;
            _viewPrefab = viewPrefab;
            _info = info;
            _modifiers = modifiers;
            _input = input;
            _showOnRight = showOnRight;

            HidePlaceholders();
        }

        private readonly RectTransform _container;
        private readonly PlayerBuffView _viewPrefab;
        private readonly PlayerBuffInfo _info;
        private readonly IModifiersRegistry _modifiers;
        private readonly IGameInput _input;
        private readonly bool _showOnRight;

        private Guid _hoveredId;

        public void Bind(IReadOnlyLifetime lifetime, IPlayerModifiers modifiers)
        {
            modifiers.Overviews.View(lifetime, (itemLifetime, sourceId, overviewProperty) => {
                var initial = overviewProperty.Value;

                if (_modifiers.TryGet(initial.Key, out var definition) == false)
                {
                    _log.Warning(
                        "No modifier definition for source key '{Key}' ({Type}) — the icon will be empty. Add it to buffs-info.json.",
                        initial.Key, initial.Type);
                }

                _log.Debug("{Side} add '{Key}' value={Value} turns={Turns}",
                    _showOnRight ? "own" : "opponent", initial.Key, initial.Value, initial.TurnsToEnd);

                var view = Object.Instantiate(_viewPrefab, _container);
                view.Setup(initial, definition?.Image);

                overviewProperty.Advise(itemLifetime, current => {
                    view.Refresh(current);

                    if (_hoveredId == sourceId)
                        ShowInfo(current);
                });

                view.PointerHandler.IsHovered.View(itemLifetime, hovered => {
                    if (hovered == true)
                        ShowInfo(overviewProperty.Value);
                    else if (_hoveredId == sourceId)
                        HideInfo();
                });

                itemLifetime.Listen(() => RemoveView(sourceId, view));
            });
        }

        public void OnUpdate(float delta)
        {
            if (_hoveredId == Guid.Empty)
                return;

            _info.Follow(_input.Screen, _showOnRight);
        }

        private void ShowInfo(DurationalModifierOverview overview)
        {
            _hoveredId = overview.SourceId;
            _info.Show(GetDescription(overview));
            _info.Follow(_input.Screen, _showOnRight);
        }

        private void HideInfo()
        {
            _hoveredId = Guid.Empty;
            _info.Hide();
        }

        private string GetDescription(DurationalModifierOverview overview)
        {
            if (_modifiers.TryGet(overview.Key, out var definition) == false)
                return overview.Key;

            return definition.Describe(overview.Value);
        }

        private void HidePlaceholders()
        {
            for (var i = 0; i < _container.childCount; i++)
                _container.GetChild(i).gameObject.SetActive(false);
        }

        private void RemoveView(Guid sourceId, PlayerBuffView view)
        {
            if (_hoveredId == sourceId)
                HideInfo();

            if (view != null)
                Object.Destroy(view.gameObject);
        }
    }
}
