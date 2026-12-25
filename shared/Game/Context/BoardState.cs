using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class BoardState
    {
        public int Mines { get; init; }
        public int Flags { get; init; }
    }
}