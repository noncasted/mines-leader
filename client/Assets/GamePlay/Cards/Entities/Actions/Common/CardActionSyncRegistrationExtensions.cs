using Internal;
using Shared;

namespace GamePlay.Cards
{
    public static class CardActionSyncRegistrationExtensions
    {
        public static void AddAllCardActionSyncs(this IBuilder builder)
        {
            builder.Injectable<TrebuchetView>();
            builder.Register<TrebuchetAnimation>().As<ITrebuchetAnimation>();
            builder.AddCardActionSyncResolver<CardTrebuchetAction.Snapshot, CardActionSnapshot.Trebuchet>();
            builder.Injectable<BloodhoundView>();
            builder.AddCardActionSyncResolver<CardBloodhoundAction.Snapshot, CardActionSnapshot.Bloodhound>();
            builder.Injectable<TrebuchetAimerView>();
            builder.AddCardActionSyncResolver<CardTrebuchetAimerAction.Snapshot, CardActionSnapshot.TrebuchetAimer>();
            builder.Injectable<ErosionDozerView>();
            builder.AddCardActionSyncResolver<CardErosionDozerAction.Snapshot, CardActionSnapshot.ErosionDozer>();
            builder.Injectable<GravediggerView>();
            builder.AddCardActionSyncResolver<CardGravediggerAction.Snapshot, CardActionSnapshot.Gravedigger>();
            builder.Register<ZipZapAnimation>().As<IZipZapAnimation>();
            builder.AddCardActionSyncResolver<CardZipZapAction.Snapshot, CardActionSnapshot.ZipZap>();
            builder.Injectable<OpponentBombView>();
            builder.AddCardActionSyncResolver<CardOpponentBombAction.Snapshot, CardActionSnapshot.OpponentBomb>();
            builder.Injectable<OpponentFlagEraseView>();
            builder.AddCardActionSyncResolver<CardOpponentFlagEraseAction.Snapshot, CardActionSnapshot.OpponentFlagErase>();
            builder.Injectable<OpponentFlagReshuffleView>();
            builder.AddCardActionSyncResolver<CardOpponentFlagReshuffleAction.Snapshot, CardActionSnapshot.OpponentFlagReshuffle>();
            builder.Injectable<SmokeView>();
            builder.AddCardActionSyncResolver<CardSmokeAction.Snapshot, CardActionSnapshot.Smoke>();
            builder.Injectable<MedicView>();
            builder.AddCardActionSyncResolver<CardMedicAction.Snapshot, CardActionSnapshot.Medic>();
            builder.Injectable<MinefieldScoutView>();
            builder.AddCardActionSyncResolver<CardMinefieldScoutAction.Snapshot, CardActionSnapshot.MinefieldScout>();
            builder.AddCardActionSyncResolver<CardSiphonAction.Snapshot, CardActionSnapshot.Siphon>();
            builder.Injectable<ChainReactionView>();
            builder.Register<ChainReactionAnimation>().As<IChainReactionAnimation>();
            builder.AddCardActionSyncResolver<CardChainReactionAction.Snapshot, CardActionSnapshot.ChainReaction>();
            builder.Injectable<OverclockView>();
            builder.AddCardActionSyncResolver<CardOverclockAction.Snapshot, CardActionSnapshot.Overclock>();
            builder.Injectable<FogOfWarView>();
            builder.AddCardActionSyncResolver<CardFogOfWarAction.Snapshot, CardActionSnapshot.FogOfWar>();
            builder.AddCardActionSyncResolver<CardScavengerAction.Snapshot, CardActionSnapshot.Scavenger>();
            builder.AddCardActionSyncResolver<CardHandScrambleAction.Snapshot, CardActionSnapshot.HandScramble>();
            builder.Injectable<LockdownView>();
            builder.AddCardActionSyncResolver<CardLockdownAction.Snapshot, CardActionSnapshot.Lockdown>();
            builder.Injectable<SonarView>();
            builder.AddCardActionSyncResolver<CardSonarAction.Snapshot, CardActionSnapshot.Sonar>();
            builder.Injectable<PurgeView>();
            builder.AddCardActionSyncResolver<CardPurgeAction.Snapshot, CardActionSnapshot.Purge>();
            builder.Injectable<AdrenalineView>();
            builder.AddCardActionSyncResolver<CardAdrenalineAction.Snapshot, CardActionSnapshot.Adrenaline>();
            builder.AddCardActionSyncResolver<CardManaSurgeAction.Snapshot, CardActionSnapshot.ManaSurge>();
            builder.AddCardActionSyncResolver<CardBloodPactAction.Snapshot, CardActionSnapshot.BloodPact>();
            builder.Injectable<CoinTossView>();
            builder.AddCardActionSyncResolver<CardCoinTossAction.Snapshot, CardActionSnapshot.CoinToss>();
            builder.AddCardActionSyncResolver<CardManaFountainAction.Snapshot, CardActionSnapshot.ManaFountain>();
            builder.Injectable<FocusView>();
            builder.AddCardActionSyncResolver<CardFocusAction.Snapshot, CardActionSnapshot.Focus>();
            builder.Injectable<ShieldView>();
            builder.AddCardActionSyncResolver<CardShieldAction.Snapshot, CardActionSnapshot.Shield>();
            builder.Injectable<PowerSurgeView>();
            builder.AddCardActionSyncResolver<CardPowerSurgeAction.Snapshot, CardActionSnapshot.PowerSurge>();
            builder.Injectable<EmbargoView>();
            builder.AddCardActionSyncResolver<CardEmbargoAction.Snapshot, CardActionSnapshot.Embargo>();
            builder.AddCardActionSyncResolver<CardRecyclerAction.Snapshot, CardActionSnapshot.Recycler>();
            builder.AddCardActionSyncResolver<CardMysticDrawAction.Snapshot, CardActionSnapshot.MysticDraw>();
            builder.AddCardActionSyncResolver<CardDoubleOrNothingAction.Snapshot, CardActionSnapshot.DoubleOrNothing>();
            builder.AddCardActionSyncResolver<CardGamblersRuinAction.Snapshot, CardActionSnapshot.GamblersRuin>();
            builder.Injectable<ExcavatorView>();
            builder.AddCardActionSyncResolver<CardExcavatorAction.Snapshot, CardActionSnapshot.Excavator>();
            builder.Injectable<ThermalVisionView>();
            builder.AddCardActionSyncResolver<CardThermalVisionAction.Snapshot, CardActionSnapshot.ThermalVision>();
            builder.Injectable<ChaosDiamondView>();
            builder.AddCardActionSyncResolver<CardChaosDiamondAction.Snapshot, CardActionSnapshot.ChaosDiamond>();
            builder.Injectable<ChaosScoutView>();
            builder.AddCardActionSyncResolver<CardChaosScoutAction.Snapshot, CardActionSnapshot.ChaosScout>();
            builder.Injectable<MineClusterView>();
            builder.AddCardActionSyncResolver<CardMineClusterAction.Snapshot, CardActionSnapshot.MineCluster>();
            builder.Injectable<CarpetBombView>();
            builder.AddCardActionSyncResolver<CardCarpetBombAction.Snapshot, CardActionSnapshot.CarpetBomb>();
            builder.Injectable<FortuneBlastView>();
            builder.AddCardActionSyncResolver<CardFortuneBlastAction.Snapshot, CardActionSnapshot.FortuneBlast>();
            builder.Injectable<ChaosFogView>();
            builder.AddCardActionSyncResolver<CardChaosFogAction.Snapshot, CardActionSnapshot.ChaosFog>();
            builder.Injectable<FrostView>();
            builder.AddCardActionSyncResolver<CardFrostAction.Snapshot, CardActionSnapshot.Frost>();
            builder.Injectable<BlackoutView>();
            builder.AddCardActionSyncResolver<CardBlackoutAction.Snapshot, CardActionSnapshot.Blackout>();
            builder.Injectable<FortuneCookieView>();
            builder.AddCardActionSyncResolver<CardFortuneCookieAction.Snapshot, CardActionSnapshot.FortuneCookie>();
            builder.AddCardActionSyncResolver<CardSalvageAction.Snapshot, CardActionSnapshot.Salvage>();
            builder.AddCardActionSyncResolver<CardCardThiefAction.Snapshot, CardActionSnapshot.CardThief>();
            builder.AddCardActionSyncResolver<CardSabotageDeckAction.Snapshot, CardActionSnapshot.SabotageDeck>();
            builder.AddCardActionSyncResolver<CardDudAction.Snapshot, CardActionSnapshot.Dud>();
            builder.Injectable<SoulLinkView>();
            builder.AddCardActionSyncResolver<CardSoulLinkAction.Snapshot, CardActionSnapshot.SoulLink>();
            builder.AddCardActionSyncResolver<CardMirrorMatchAction.Snapshot, CardActionSnapshot.MirrorMatch>();
            builder.Injectable<DimensionRiftView>();
            builder.AddCardActionSyncResolver<CardDimensionRiftAction.Snapshot, CardActionSnapshot.DimensionRift>();
        }
    }
}
