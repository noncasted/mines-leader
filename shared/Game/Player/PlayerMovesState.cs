using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class PlayerMovesState
    {
        public int Left { get; init; }
        public int BaseMax { get; init; }
        public int ResultMax { get; init; }
        public bool IsAvailable { get; init; }
    }
}