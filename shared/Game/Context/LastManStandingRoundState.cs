using System;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class LastManStandingRoundState
    {
        public Guid CurrentPlayer { get; init; }
        public int CurrentRound { get; init; }
        public int SecondsLeft { get; init; }
    }
}