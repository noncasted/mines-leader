using System;
using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class SharedAgentLegalPlaysRequest : INetworkContext
    {
    }

    [MemoryPackable]
    public partial class SharedAgentLegalPlaysResponse : INetworkContext
    {
        public bool IsOwnTurn { get; init; }
        public List<AgentLegalCardView> Cards { get; init; } = new List<AgentLegalCardView>();
    }

    [MemoryPackable]
    public partial class AgentLegalCardView
    {
        public Guid Id { get; init; }
        public string Type { get; init; } = string.Empty;
        public int ManaCost { get; init; }
        public bool NeedsPosition { get; init; }
        public bool NeedsExtraCard { get; init; }
        public bool NeedsChosenIndex { get; init; }
        public List<AgentLegalCell> Cells { get; init; } = new List<AgentLegalCell>();
        public List<Guid> ExtraCardIds { get; init; } = new List<Guid>();
        public string Error { get; init; } = string.Empty;
    }

    [MemoryPackable]
    public partial class AgentLegalCell
    {
        public int X { get; init; }
        public int Y { get; init; }
    }

    [MemoryPackUnion(1047, typeof(SharedAgentLegalPlaysRequest))]
    [MemoryPackUnion(1048, typeof(SharedAgentLegalPlaysResponse))]
    public partial class NetworkContextUnion
    {
    }
}
