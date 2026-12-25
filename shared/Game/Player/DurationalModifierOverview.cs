using System;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class DurationalModifierOverview : IModifierOverview
    {
        public Guid SourceId { get; init; }
        public PlayerModifier Type { get; init; }
        public float Value { get; init; }
        public string Key { get; init; } = string.Empty;
        public int TurnsToEnd { get; init; }

        public override bool Equals(object obj)
        {
            return obj is DurationalModifierOverview other && SourceId == other.SourceId;
        }

        public override int GetHashCode()
        {
            return SourceId.GetHashCode();
        }
    }
}