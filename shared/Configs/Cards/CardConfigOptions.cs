using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    [SharedGrainState(Table = "configs", State = "card_config", Key = GrainKeyType.String, Lookup = "CardConfig")]
    public partial class CardConfigOptions : INetworkContext
    {
        public Bloodhound BloodHound_Normal { get; init; } = new();
        public Bloodhound BloodHound_Max { get; init; } = new();

        public Trebuchet Trebuchet_Normal { get; init; } = new();
        public Trebuchet Trebuchet_Max { get; init; } = new();

        public TrebuchetAimer TrebuchetAimer_Normal { get; init; } = new();
        public TrebuchetAimer TrebuchetAimer_Max { get; init; } = new();

        public ErosionDozer ErosionDozer_Normal { get; init; } = new();
        public ErosionDozer ErosionDozer_Max { get; init; } = new();

        public Gravedigger Gravedigger_Normal { get; init; } = new();

        public ZipZap ZipZap_Normal { get; init; } = new();
        public ZipZap ZipZap_Max { get; init; } = new();

        public OpponentFlagErase OpponentFlagErase_Normal { get; init; } = new();
        public OpponentFlagErase OpponentFlagErase_Max { get; init; } = new();

        public OpponentBomb OpponentBomb_Normal { get; init; } = new();

        public OpponentFlagReshuffle OpponentFlagReshuffle_Normal { get; init; } = new();
        public OpponentFlagReshuffle OpponentFlagReshuffle_Max { get; init; } = new();

        public Smoke Smoke_Normal { get; init; } = new();
        public Smoke Smoke_Max { get; init; } = new();

        public Medic Medic_Normal { get; init; } = new();

        public MinefieldScout MinefieldScout_Normal { get; init; } = new();
        public MinefieldScout MinefieldScout_Max { get; init; } = new();

        public Siphon Siphon_Normal { get; init; } = new();

        public ChainReaction ChainReaction_Normal { get; init; } = new();

        public Overclock Overclock_Normal { get; init; } = new();

        public FogOfWar FogOfWar_Normal { get; init; } = new();
        public FogOfWar FogOfWar_Max { get; init; } = new();

        public Scavenger Scavenger_Normal { get; init; } = new();

        public HandScramble HandScramble_Normal { get; init; } = new();

        public Lockdown Lockdown_Normal { get; init; } = new();

        public Sonar Sonar_Normal { get; init; } = new();

        public Purge Purge_Normal { get; init; } = new();

        public Adrenaline Adrenaline_Normal { get; init; } = new();

        public ManaSurge ManaSurge_Normal { get; init; } = new();

        public BloodPact BloodPact_Normal { get; init; } = new();

        public CoinToss CoinToss_Normal { get; init; } = new();

        public ManaFountain ManaFountain_Normal { get; init; } = new();

        public Focus Focus_Normal { get; init; } = new();

        public Shield Shield_Normal { get; init; } = new();

        public PowerSurge PowerSurge_Normal { get; init; } = new();

        public Embargo Embargo_Normal { get; init; } = new();

        public Recycler Recycler_Normal { get; init; } = new();

        public MysticDraw MysticDraw_Normal { get; init; } = new();

        public DoubleOrNothing DoubleOrNothing_Normal { get; init; } = new();

        public GamblersRuin GamblersRuin_Normal { get; init; } = new();

        public Excavator Excavator_Normal { get; init; } = new();
        public Excavator Excavator_Max { get; init; } = new() { Size = 5 };

        public ThermalVision ThermalVision_Normal { get; init; } = new();
        public ThermalVision ThermalVision_Max { get; init; } = new() { Size = 5 };

        public ChaosDiamond ChaosDiamond_Normal { get; init; } = new();

        public ChaosScout ChaosScout_Normal { get; init; } = new();

        public MineCluster MineCluster_Normal { get; init; } = new();
        public MineCluster MineCluster_Max { get; init; } = new() { Size = 3 };

        public CarpetBomb CarpetBomb_Normal { get; init; } = new();
        public CarpetBomb CarpetBomb_Max { get; init; } = new() { Length = 7 };

        public FortuneBlast FortuneBlast_Normal { get; init; } = new();

        public ChaosFog ChaosFog_Normal { get; init; } = new();

        public Frost Frost_Normal { get; init; } = new();
        public Frost Frost_Max { get; init; } = new() { Size = 3, TurnsDuration = 2 };

        public Blackout Blackout_Normal { get; init; } = new();
        public Blackout Blackout_Max { get; init; } = new() { Size = 3, TurnsDuration = 2 };

        public FortuneCookie FortuneCookie_Normal { get; init; } = new();

        public Salvage Salvage_Normal { get; init; } = new();

        public CardThief CardThief_Normal { get; init; } = new();

        public SabotageDeck SabotageDeck_Normal { get; init; } = new();

        public Dud Dud_Normal { get; init; } = new();

        public SoulLink SoulLink_Normal { get; init; } = new();

        public MirrorMatch MirrorMatch_Normal { get; init; } = new();

        public DimensionRift DimensionRift_Normal { get; init; } = new();
    }

    [MemoryPackUnion(1040, typeof(CardConfigOptions))]
    public partial class NetworkContextUnion
    {
    }
}
