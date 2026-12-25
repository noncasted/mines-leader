using System;
using MemoryPack;
using UnityEngine;

namespace Shared
{
    [MemoryPackable]
    public partial class MenuPlayerPayload : IEntityPayload
    {
        public Guid PlayerId { get; init; }
        public Vector2 Position { get; init; }
    }

    [MemoryPackUnion(0, typeof(MenuPlayerPayload))]
    public partial class EntityPayloadUnion
    {
    }
}
