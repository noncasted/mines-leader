using System;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class CardCreatePayload : IEntityPayload
    {
        public CardType Type { get; init; }
        public Guid OwnerId { get; init; }
    }

    [MemoryPackUnion(1, typeof(CardCreatePayload))]
    public partial class EntityPayloadUnion
    {
    }
}
