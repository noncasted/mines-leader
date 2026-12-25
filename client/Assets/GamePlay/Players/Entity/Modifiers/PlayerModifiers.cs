using System;
using System.Collections.Generic;
using Internal;
using Shared;

namespace GamePlay.Players
{
    public interface IPlayerModifiers
    {
        IViewableDictionary<PlayerModifier, float> Values { get; }
        IViewableDictionary<Guid, IViewableProperty<DurationalModifierOverview>> Overviews { get; }

        void Set(PlayerModifier modifier, float value);
        void UpdateOverview(DurationalModifierOverview overview);
        void RemoveOverview(Guid sourceId);
    }

    public class PlayerModifiers : IPlayerModifiers
    {
        public PlayerModifiers()
        {
            foreach (var modifier in PlayerModifierExtensions.All)
                _values.Set(modifier, 0f);
        }

        private readonly ViewableDictionary<PlayerModifier, float> _values = new();
        private readonly Dictionary<Guid, ViewableProperty<DurationalModifierOverview>> _overviewProperties = new();
        private readonly ViewableDictionary<Guid, ViewableProperty<DurationalModifierOverview>,
            IViewableProperty<DurationalModifierOverview>> _overviews = new();

        public IViewableDictionary<PlayerModifier, float> Values => _values;
        public IViewableDictionary<Guid, IViewableProperty<DurationalModifierOverview>> Overviews => _overviews;

        public void Set(PlayerModifier modifier, float value)
        {
            _values.Set(modifier, value);
        }

        public void UpdateOverview(DurationalModifierOverview overview)
        {
            if (overview.TurnsToEnd == 0)
            {
                RemoveOverview(overview.SourceId);
                return;
            }

            if (_overviewProperties.TryGetValue(overview.SourceId, out var existing))
            {
                existing.Set(overview);
            }
            else
            {
                var property = new ViewableProperty<DurationalModifierOverview>(overview);
                _overviewProperties.Add(overview.SourceId, property);
                _overviews.Add(overview.SourceId, property);
            }
        }

        public void RemoveOverview(Guid sourceId)
        {
            if (_overviewProperties.Remove(sourceId) == false)
                return;

            _overviews.Remove(sourceId);
        }
    }
}
