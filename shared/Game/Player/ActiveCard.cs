using System;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class ActiveCard
    {
        public Guid Id { get; init; }
        public CardType Type { get; init; }
    }
}