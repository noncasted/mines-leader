using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class AgentMatchFixture
    {
        public string SelfBoardLayout { get; init; } = string.Empty;
        public List<CardType> SelfHand { get; init; } = new List<CardType>();
        public List<CardType> SelfDeck { get; init; } = new List<CardType>();
        public List<CardType> BotDeck { get; init; } = new List<CardType>();
        public BotProfile? BotProfile { get; init; }
        public bool HumanGoesFirst { get; init; } = true;
        public int? Mana { get; init; }
        public int? Moves { get; init; }
    }
}
