using System;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class GameRoundState
    {
        public Guid CurrentPlayer { get; init; }
        public int SecondsLeft { get; init; }
    }
}