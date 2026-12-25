using MemoryPack;

namespace Shared
{
    public partial class CardConfigOptions
    {
        [MemoryPackable]
        public partial class Bloodhound : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int Size { get; init; } = 4;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class ErosionDozer : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int Size { get; init; } = 5;
            public int ManaCost { get; init; } = 4;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class ZipZap : ICardConfig, IAreaSizeCardConfig, ISearchRadiusCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int Size { get; init; } = 3;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.OwnBoard;
            public int SearchRadius { get; init; } = 4;
        }

        [MemoryPackable]
        public partial class MinefieldScout : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int Size { get; init; } = 5;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class Sonar : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int Size { get; init; } = 4;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class Excavator : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int ManaCost { get; init; } = 3;
            public int Size { get; init; } = 2;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class ThermalVision : ICardConfig, IAreaSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int ManaCost { get; init; } = 3;
            public int Size { get; init; } = 3;
            public CardTarget Target => CardTarget.OwnBoard;
        }

        [MemoryPackable]
        public partial class ChaosDiamond : ICardConfig, IRandomSizeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.OwnBoard;
            public int MinSize { get; init; } = 2;
            public int MaxSize { get; init; } = 5;
        }

        [MemoryPackable]
        public partial class ChaosScout : ICardConfig, IRandomLengthCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.OwnBoard;
            public int MinLength { get; init; } = 3;
            public int MaxLength { get; init; } = 7;
        }

        [MemoryPackable]
        public partial class FortuneCookie : ICardConfig, IMinesRangeCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Scout;
            public int ManaCost { get; init; } = 1;
            public CardTarget Target => CardTarget.Self;
            public int MinMines { get; init; } = 1;
            public int MaxMines { get; init; } = 3;
        }
    }
}
