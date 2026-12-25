using GamePlay.Loop;
using Internal;
using UnityEngine;

namespace GamePlay.Players.Resource
{
    [DisallowMultipleComponent]
    public class PlayerOwnResources : MonoBehaviour, ISceneService, ILocalPlayerCreated
    {
        private PlayerUIBindings _bindings;

        [Inject]
        internal void Construct(PlayerUIBindings bindings)
        {
            _bindings = bindings;
        }

        public void Create(IScopeBuilder builder)
        {
            builder.RegisterComponent(this)
                   .As<ILocalPlayerCreated>();
        }

        public void OnLocalPlayer(IReadOnlyLifetime lifetime, IGamePlayer player)
        {
            var manaOptions = new PlayerResourceOptions
            {
                LargeBaseFull = Sprites.GameUI.ManaLargeBaseFull,
                LargeBaseEmpty = Sprites.GameUI.ManaLargeBaseEmpty,
                LargeAdditionalFull = Sprites.GameUI.ManaLargeAdditionalFull,
                LargeAdditionalEmpty = Sprites.GameUI.ManaLargeAdditionalEmpty,
                SmallBaseFull = Sprites.GameUI.ManaMediumBaseFull,
                SmallBaseEmpty = Sprites.GameUI.ManaMediumBaseEmpty,
                SmallAdditionalFull = Sprites.GameUI.ManaMediumAdditionalFull,
                SmallAdditionalEmpty = Sprites.GameUI.ManaMediumAdditionalEmpty
            };

            var turnsOptions = new PlayerResourceOptions
            {
                LargeBaseFull = Sprites.GameUI.TurnLargeBaseFull,
                LargeBaseEmpty = Sprites.GameUI.TurnLargeBaseEmpty,
                LargeAdditionalFull = Sprites.GameUI.TurnLargeAdditionalFull,
                LargeAdditionalEmpty = Sprites.GameUI.TurnLargeAdditionalEmpty,
                SmallBaseFull = Sprites.GameUI.TurnMediumBaseFull,
                SmallBaseEmpty = Sprites.GameUI.TurnMediumBaseEmpty,
                SmallAdditionalFull = Sprites.GameUI.TurnMediumAdditionalFull,
                SmallAdditionalEmpty = Sprites.GameUI.TurnMediumAdditionalEmpty
            };

            var healthOptions = new PlayerResourceOptions
            {
                LargeBaseFull = Sprites.GameUI.HealthLargeBaseFull,
                LargeBaseEmpty = Sprites.GameUI.HealthLargeBaseEmpty,
                LargeAdditionalFull = Sprites.GameUI.HealthLargeAdditionalFull,
                LargeAdditionalEmpty = Sprites.GameUI.HealthLargeAdditionalEmpty,
                SmallBaseFull = Sprites.GameUI.HealthMediumBaseFull,
                SmallBaseEmpty = Sprites.GameUI.HealthMediumBaseEmpty,
                SmallAdditionalFull = Sprites.GameUI.HealthMediumAdditionalFull,
                SmallAdditionalEmpty = Sprites.GameUI.HealthMediumAdditionalEmpty
            };

            var container = _bindings.Resources.Container;

            Setup(lifetime, container.Mana, player.Mana, manaOptions);
            Setup(lifetime, container.Turns, player.Turns, turnsOptions);
            Setup(lifetime, container.Health, player.Health, healthOptions);
        }

        private static void Setup(
            IReadOnlyLifetime lifetime,
            GameOwnResourceRowBindings row,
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

            row.PlayerResourceRow.Setup(lifetime, resource, options, elements, reverse: false);
        }

        private static PlayerResourceEntry[] Large(GameOwnResourceRowBindings row)
        {
            var source = row.LargeRow.GameOwnResourceRowEntries;
            var entries = new PlayerResourceEntry[source.Length];

            for (var i = 0; i < source.Length; i++)
                entries[i] = source[i].PlayerResourceEntry;

            return entries;
        }

        // The small row lies in a two-line grid with a horizontal flow, so the children order
        // already goes in "top, bottom" pairs - exactly as the row expects it.
        private static PlayerResourceEntry[] Small(GameOwnResourceRowBindings row)
        {
            var source = row.SmallRow.GameOwnResourceRowEntries;
            var entries = new PlayerResourceEntry[source.Length];

            for (var i = 0; i < source.Length; i++)
                entries[i] = source[i].PlayerResourceEntry;

            return entries;
        }
    }
}
