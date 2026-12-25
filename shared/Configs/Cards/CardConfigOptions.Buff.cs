using MemoryPack;

namespace Shared
{
    public partial class CardConfigOptions
    {
        [MemoryPackable]
        public partial class TrebuchetAimer : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int Size { get; init; } = 1;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class Gravedigger : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 4;
            public CardTarget Target => CardTarget.Self;
        }

        [MemoryPackable]
        public partial class Overclock : ICardConfig, IExtraMovesCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Self;
            public int ExtraMoves { get; init; } = 2;
        }

        [MemoryPackable]
        public partial class Scavenger : ICardConfig, IDrawCountCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.Self;
            public int DrawCount { get; init; } = 2;
        }

        [MemoryPackable]
        public partial class ManaSurge : ICardConfig, IManaGainCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.Self;
            public int ManaGain { get; init; } = 3;
        }

        [MemoryPackable]
        public partial class Adrenaline : ICardConfig, IExtraMovesCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int ExtraMoves { get; init; } = 1;
        }

        [MemoryPackable]
        public partial class BloodPact : ICardConfig, IHpCostCardConfig, IManaGainCardConfig, IExtraMovesCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 0;
            public CardTarget Target => CardTarget.Self;
            public int HpCost { get; init; } = 1;
            public int ManaGain { get; init; } = 3;
            public int ExtraMoves { get; init; } = 2;
        }

        [MemoryPackable]
        public partial class CoinToss : ICardConfig, ICoinTossCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int WinMoves { get; init; } = 2;
            public int LoseMoves { get; init; } = 1;
        }

        [MemoryPackable]
        public partial class ManaFountain : ICardConfig, IManaRangeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int MinMana { get; init; } = 1;
            public int MaxMana { get; init; } = 5;
        }

        [MemoryPackable]
        public partial class Focus : ICardConfig, IDiscountCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int Discount { get; init; } = 1;
        }

        [MemoryPackable]
        public partial class PowerSurge : ICardConfig, IDiscountCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Self;
            public int Discount { get; init; } = 1;
        }

        [MemoryPackable]
        public partial class Recycler : ICardConfig, IDrawCountCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int DrawCount { get; init; } = 2;
        }

        [MemoryPackable]
        public partial class MysticDraw : ICardConfig, IWinLoseDrawCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int WinDraw { get; init; } = 2;
            public int LoseReturn { get; init; } = 2;
        }

        [MemoryPackable]
        public partial class DoubleOrNothing : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.Self;
        }

        [MemoryPackable]
        public partial class GamblersRuin : ICardConfig, IGamblersRuinCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.Self;
            public int WinDraw { get; init; } = 3;
            public int WinMana { get; init; } = 2;
            public int LoseDiscard { get; init; } = 2;
        }

        [MemoryPackable]
        public partial class Salvage : ICardConfig, IPeekCountCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.Self;
            public int PeekCount { get; init; } = 3;
        }

        [MemoryPackable]
        public partial class MirrorMatch : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Buff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Self;
        }
    }
}
