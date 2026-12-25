using System;
using GamePlay.Loop;
using Internal;
using UnityEngine;

namespace GamePlay.Players.Resource
{
    [DisallowMultipleComponent]
    public class PlayerOpponentResources : MonoBehaviour, ISceneService, IRemotePlayerCreated
    {
        private OpponentUIBindings _bindings;

        [Inject]
        internal void Construct(OpponentUIBindings bindings)
        {
            _bindings = bindings;
        }

        public void Create(IScopeBuilder builder)
        {
            builder.RegisterComponent(this)
                   .As<IRemotePlayerCreated>();
        }

        public void OnRemotePlayer(IReadOnlyLifetime lifetime, IGamePlayer other)
        {
            var manaOptions = new PlayerResourceOptions
            {
                LargeBaseFull = Sprites.GameUI.ManaMediumBaseFull,
                LargeBaseEmpty = Sprites.GameUI.ManaMediumBaseEmpty,
                LargeAdditionalFull = Sprites.GameUI.ManaMediumAdditionalFull,
                LargeAdditionalEmpty = Sprites.GameUI.ManaMediumAdditionalEmpty,
                SmallBaseFull = Sprites.GameUI.ManaSmallBaseFull,
                SmallBaseEmpty = Sprites.GameUI.ManaSmallBaseEmpty,
                SmallAdditionalFull = Sprites.GameUI.ManaSmallAdditionalFull,
                SmallAdditionalEmpty = Sprites.GameUI.ManaSmallAdditionalEmpty
            };

            var turnsOptions = new PlayerResourceOptions
            {
                LargeBaseFull = Sprites.GameUI.TurnMediumBaseFull,
                LargeBaseEmpty = Sprites.GameUI.TurnMediumBaseEmpty,
                LargeAdditionalFull = Sprites.GameUI.TurnMediumAdditionalFull,
                LargeAdditionalEmpty = Sprites.GameUI.TurnMediumAdditionalEmpty,
                SmallBaseFull = Sprites.GameUI.TurnSmallBaseFull,
                SmallBaseEmpty = Sprites.GameUI.TurnSmallBaseEmpty,
                SmallAdditionalFull = Sprites.GameUI.TurnSmallAdditionalFull,
                SmallAdditionalEmpty = Sprites.GameUI.TurnSmallAdditionalEmpty
            };

            var healthOptions = new PlayerResourceOptions
            {
                LargeBaseFull = Sprites.GameUI.HealthMediumBaseFull,
                LargeBaseEmpty = Sprites.GameUI.HealthMediumBaseEmpty,
                LargeAdditionalFull = Sprites.GameUI.HealthMediumAdditionalFull,
                LargeAdditionalEmpty = Sprites.GameUI.HealthMediumAdditionalEmpty,
                SmallBaseFull = Sprites.GameUI.HealthSmallBaseFull,
                SmallBaseEmpty = Sprites.GameUI.HealthSmallBaseEmpty,
                SmallAdditionalFull = Sprites.GameUI.HealthSmallAdditionalFull,
                SmallAdditionalEmpty = Sprites.GameUI.HealthSmallAdditionalEmpty
            };

            var container = _bindings.Resources.Container;

            Setup(lifetime, container.Mana, other.Mana, manaOptions);
            Setup(lifetime, container.Turns, other.Turns, turnsOptions);
            Setup(lifetime, container.Health, other.Health, healthOptions);
        }

        private static void Setup(
            IReadOnlyLifetime lifetime,
            GameOpponentResourceRowBindings row,
            IPlayerResource resource,
            PlayerResourceOptions options)
        {
            var elements = new PlayerResourceRow.Elements
            {
                LargeRoot = row.LargeRow.GameObject,
                Large = Large(row),
                SmallRoot = row.SmallRow.GameObject,
                Small = Small(row)
            };

            row.PlayerResourceRow.Setup(lifetime, resource, options, elements, reverse: true);
        }

        private static PlayerResourceEntry[] Large(GameOpponentResourceRowBindings row)
        {
            var source = row.LargeRow.GameOwnResourceRowEntries;
            var entries = new PlayerResourceEntry[source.Length];

            for (var i = 0; i < source.Length; i++)
                entries[i] = source[i].PlayerResourceEntry;

            return entries;
        }

        // In the opponent row the top and the bottom are separate objects, while the row expects one list in
        // drawing order, so they are stitched in pairs. The first top pip is named differently and lies
        // in the bindings as a separate field - it comes first in the list anyway, as in the hierarchy.
        private static PlayerResourceEntry[] Small(GameOpponentResourceRowBindings row)
        {
            var top = row.SmallRow.Top;
            var bottom = row.SmallRow.Bottom.GameOwnResourceRowEntries;
            var topCount = top.GameOwnResourceRowEntries.Length + 1;
            var pairs = Math.Min(topCount, bottom.Length);
            var entries = new PlayerResourceEntry[pairs * 2];

            for (var i = 0; i < pairs; i++)
            {
                entries[i * 2] = i == 0
                    ? top.GameOwnResourceRowEntrySmall.PlayerResourceEntry
                    : top.GameOwnResourceRowEntries[i - 1].PlayerResourceEntry;

                entries[i * 2 + 1] = bottom[i].PlayerResourceEntry;
            }

            return entries;
        }
    }
}
