using System;
using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class SharedAgentObservation : INetworkContext
    {
        public int Sequence { get; init; }
        public int EventCursor { get; init; }
        public bool IsOwnTurn { get; init; }
        public bool GameOver { get; init; }
        public Guid WinnerId { get; init; }
        public string WinReason { get; init; } = string.Empty;
        public string Trigger { get; init; } = string.Empty;
        public bool HasError { get; init; }
        public string Error { get; init; } = string.Empty;
        public List<string> Events { get; init; } = new List<string>();
        public AgentPlayerView Self { get; init; } = new AgentPlayerView();
        public AgentPlayerView Opponent { get; init; } = new AgentPlayerView();
    }

    [MemoryPackable]
    public partial class AgentPlayerView
    {
        public Guid Id { get; init; }
        public int Health { get; init; }
        public int HealthMax { get; init; }
        public int Mana { get; init; }
        public int ManaMax { get; init; }
        public int MovesLeft { get; init; }
        public int MovesMax { get; init; }
        public bool MovesAvailable { get; init; }
        public int Mines { get; init; }
        public int Flags { get; init; }
        public List<string> Modifiers { get; init; } = new List<string>();
        public List<AgentCardView> Hand { get; init; } = new List<AgentCardView>();
        public int DeckCount { get; init; }
        public int StashCount { get; init; }
        public string BoardAscii { get; init; } = string.Empty;
        public List<AgentCellView> Cells { get; init; } = new List<AgentCellView>();
    }

    [MemoryPackable]
    public partial class AgentCardView
    {
        public Guid Id { get; init; }
        public string Type { get; init; } = string.Empty;
        public int ManaCost { get; init; }

        /// <summary>OwnBoard | OpponentBoard | Self | Opponent.</summary>
        public string Target { get; init; } = string.Empty;

        /// <summary>Rhombus | Line | Cross | Chain | Single | None. See <see cref="AgentCardCatalog"/>.</summary>
        public string Shape { get; init; } = string.Empty;

        /// <summary>Pattern size from config; 0 when Shape is None. Random sizes report the maximum.</summary>
        public int Size { get; init; }

        public bool NeedsPosition { get; init; }

        /// <summary>One English line describing the effect and the required target cells.</summary>
        public string Summary { get; init; } = string.Empty;
    }

    [MemoryPackable]
    public partial class AgentCellView
    {
        public int X { get; init; }
        public int Y { get; init; }
        public string Status { get; init; } = string.Empty;
        public int MinesAround { get; init; }
        public List<string> Effects { get; init; } = new List<string>();
        public bool HasMine { get; init; }
    }

    [MemoryPackUnion(1045, typeof(SharedAgentObservation))]
    public partial class NetworkContextUnion
    {
    }
}
