using MemoryPack;

namespace Shared
{
    public partial class CardConfigOptions
    {
        [MemoryPackable]
        public partial class Siphon : ICardConfig, IDrainAmountCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 2;
            public int DrainAmount { get; init; } = 1;
            public CardTarget Target => CardTarget.Opponent;
        }

        [MemoryPackable]
        public partial class HandScramble : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Opponent;
        }

        [MemoryPackable]
        public partial class Lockdown : ICardConfig, IDurationalCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Opponent;
            public int TurnsDuration { get; init; } = 2;
            public int MovesReduction { get; init; } = 1;
        }

        [MemoryPackable]
        public partial class Embargo : ICardConfig, ICostIncreaseCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Opponent;
            public int CostIncrease { get; init; } = 1;
        }

        [MemoryPackable]
        public partial class CardThief : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Opponent;
        }

        [MemoryPackable]
        public partial class SabotageDeck : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 2;
            public CardTarget Target => CardTarget.Opponent;
        }

        [MemoryPackable]
        public partial class Dud : ICardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 99;
            public CardTarget Target => CardTarget.Self;
        }

        [MemoryPackable]
        public partial class SoulLink : ICardConfig, IDurationalCardConfig
        {
            public CardType Type { get; init; }
            public CardGroup Group => CardGroup.Debuff;
            public int ManaCost { get; init; } = 3;
            public CardTarget Target => CardTarget.Opponent;
            public int TurnsDuration { get; init; } = 2;
        }
    }
}
