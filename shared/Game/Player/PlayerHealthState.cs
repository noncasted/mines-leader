using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class PlayerHealthState
    {
        public int Current { get; init; }
        public int BaseMax { get; init; }
        public int ResultMax { get; init; }
    }
}