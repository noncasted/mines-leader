using System;
using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class TimeLimitedRoundState
    {
        public Guid CurrentPlayer { get; init; }
        public Dictionary<Guid, long> SecondsLeft { get; init; }
    }
}