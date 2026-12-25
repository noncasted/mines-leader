using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class PlayerManaState
    {
        public int Current { get; init; }
        public int Max { get; init; }
    }
}