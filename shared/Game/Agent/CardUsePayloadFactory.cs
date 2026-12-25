using System;

namespace Shared
{
    public static class CardUsePayloadFactory
    {
        public static ICardUsePayload Create(
            CardType type,
            Position? position,
            Guid? extraCardId,
            int? chosenIndex)
        {
            return CreatePayload(type, position, extraCardId, chosenIndex, requireArgs: true);
        }

        public static ICardUsePayload CreateDefault(CardType type)
        {
            return CreatePayload(type, position: null, extraCardId: null, chosenIndex: null, requireArgs: false);
        }

        private static Position RequirePosition(Position? position, bool requireArgs)
        {
            if (requireArgs && position.HasValue == false)
                throw new ArgumentException("position required");

            return position ?? default;
        }

        private static Guid RequireExtraCard(Guid? extraCardId, bool requireArgs)
        {
            if (requireArgs && extraCardId.HasValue == false)
                throw new ArgumentException("extraCardId required");

            return extraCardId ?? Guid.Empty;
        }

        private static ICardUsePayload CreatePayload(
            CardType type,
            Position? position,
            Guid? extraCardId,
            int? chosenIndex,
            bool requireArgs)
        {
            return type switch
            {
                CardType.Trebuchet or CardType.Trebuchet_Max =>
                    new CardUsePayload.Trebuchet { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Bloodhound or CardType.Bloodhound_Max =>
                    new CardUsePayload.Bloodhound { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.TrebuchetAimer or CardType.TrebuchetAimer_Max =>
                    new CardUsePayload.TrebuchetAimer { Type = type },
                CardType.ErosionDozer or CardType.ErosionDozer_Max =>
                    new CardUsePayload.ErosionDozer { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Gravedigger => new CardUsePayload.Gravedigger { Type = type },
                CardType.ZipZap or CardType.ZipZap_Max => new CardUsePayload.ZipZap
                {
                    Type = type,
                    Position = RequirePosition(position, requireArgs),
                    CardId = extraCardId ?? Guid.Empty
                },
                CardType.OpponentBomb =>
                    new CardUsePayload.OpponentBomb { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.OpponentFlagErase or CardType.OpponentFlagErase_Max =>
                    new CardUsePayload.OpponentFlagErase { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.OpponentFlagReshuffle or CardType.OpponentFlagReshuffle_Max =>
                    new CardUsePayload.OpponentFlagReshuffle { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Smoke or CardType.Smoke_Max =>
                    new CardUsePayload.Smoke { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Medic => new CardUsePayload.Medic { Type = type },
                CardType.MinefieldScout or CardType.MinefieldScout_Max =>
                    new CardUsePayload.MinefieldScout { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Siphon => new CardUsePayload.Siphon { Type = type },
                CardType.ChainReaction =>
                    new CardUsePayload.ChainReaction { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Overclock => new CardUsePayload.Overclock { Type = type },
                CardType.FogOfWar or CardType.FogOfWar_Max =>
                    new CardUsePayload.FogOfWar { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Scavenger => new CardUsePayload.Scavenger { Type = type },
                CardType.HandScramble => new CardUsePayload.HandScramble { Type = type },
                CardType.Lockdown => new CardUsePayload.Lockdown { Type = type },
                CardType.Sonar =>
                    new CardUsePayload.Sonar { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Purge => new CardUsePayload.Purge { Type = type },
                CardType.Adrenaline => new CardUsePayload.Adrenaline { Type = type },
                CardType.ManaSurge => new CardUsePayload.ManaSurge { Type = type },
                CardType.BloodPact => new CardUsePayload.BloodPact { Type = type },
                CardType.CoinToss => new CardUsePayload.CoinToss { Type = type },
                CardType.ManaFountain => new CardUsePayload.ManaFountain { Type = type },
                CardType.Focus => new CardUsePayload.Focus { Type = type },
                CardType.Shield => new CardUsePayload.Shield { Type = type },
                CardType.PowerSurge => new CardUsePayload.PowerSurge { Type = type },
                CardType.Embargo => new CardUsePayload.Embargo { Type = type },
                CardType.Recycler => new CardUsePayload.Recycler
                {
                    Type = type,
                    DiscardCardId = RequireExtraCard(extraCardId, requireArgs)
                },
                CardType.MysticDraw => new CardUsePayload.MysticDraw { Type = type },
                CardType.DoubleOrNothing => new CardUsePayload.DoubleOrNothing { Type = type },
                CardType.GamblersRuin => new CardUsePayload.GamblersRuin { Type = type },
                CardType.Excavator or CardType.Excavator_Max =>
                    new CardUsePayload.Excavator { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.ThermalVision or CardType.ThermalVision_Max =>
                    new CardUsePayload.ThermalVision { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.ChaosDiamond =>
                    new CardUsePayload.ChaosDiamond { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.ChaosScout =>
                    new CardUsePayload.ChaosScout { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.MineCluster or CardType.MineCluster_Max =>
                    new CardUsePayload.MineCluster { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.CarpetBomb or CardType.CarpetBomb_Max =>
                    new CardUsePayload.CarpetBomb { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.FortuneBlast =>
                    new CardUsePayload.FortuneBlast { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.ChaosFog =>
                    new CardUsePayload.ChaosFog { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Frost or CardType.Frost_Max =>
                    new CardUsePayload.Frost { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.Blackout or CardType.Blackout_Max =>
                    new CardUsePayload.Blackout { Type = type, Position = RequirePosition(position, requireArgs) },
                CardType.FortuneCookie => new CardUsePayload.FortuneCookie { Type = type },
                CardType.Salvage => new CardUsePayload.Salvage
                {
                    Type = type,
                    ChosenIndex = chosenIndex ?? 0
                },
                CardType.CardThief => new CardUsePayload.CardThief { Type = type },
                CardType.SabotageDeck => new CardUsePayload.SabotageDeck { Type = type },
                CardType.Dud => new CardUsePayload.Dud { Type = type },
                CardType.SoulLink => new CardUsePayload.SoulLink { Type = type },
                CardType.MirrorMatch => new CardUsePayload.MirrorMatch { Type = type },
                CardType.DimensionRift =>
                    new CardUsePayload.DimensionRift { Type = type, Position = RequirePosition(position, requireArgs) },
                _ => throw new ArgumentException($"unknown card type {type}"),
            };
        }
    }
}
