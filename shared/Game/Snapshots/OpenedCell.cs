#nullable enable annotations
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial struct OpenedCell
    {
        public Position Position { get; init; }
        public int MinesAround { get; init; }
    }
}
