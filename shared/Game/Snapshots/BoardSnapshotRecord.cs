using System;
using MemoryPack;

namespace Shared
{
    public partial class BoardSnapshotRecord
    {
        /// <summary>
        /// The opponent board is generated - until then it is empty and cards cannot be played
        /// on it. The client keeps a flag of availability of such cards by this record.
        /// </summary>
        [MemoryPackable]
        public partial class Generated : IBoardSnapshotRecord
        {
        }

        [MemoryPackable]
        public partial class CellTaken : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }
        }

        [MemoryPackable]
        public partial class CellFree : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }
        }

        [MemoryPackable]
        public partial class Flag : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }
            public required bool IsFlagged { get; init; }
        }

        [MemoryPackable]
        public partial class MinesAround : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }
            public required int Count { get; init; }
        }

        [MemoryPackable]
        public partial class Explosion : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }
        }

        [MemoryPackable]
        public partial class EffectAdded : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }
            public required CellEffectType Type { get; init; }

            [MemoryPackAllowSerialize]
            public required Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class EffectRemoved : IBoardSnapshotRecord
        {
            public required Position Position { get; init; }

            [MemoryPackAllowSerialize]
            public required Guid EffectId { get; init; }
        }
    }

    [MemoryPackable]
    [MemoryPackUnion(0, typeof(BoardSnapshotRecord.CellTaken))]
    [MemoryPackUnion(1, typeof(BoardSnapshotRecord.CellFree))]
    [MemoryPackUnion(2, typeof(BoardSnapshotRecord.Flag))]
    [MemoryPackUnion(3, typeof(BoardSnapshotRecord.MinesAround))]
    [MemoryPackUnion(4, typeof(BoardSnapshotRecord.Explosion))]
    [MemoryPackUnion(5, typeof(BoardSnapshotRecord.EffectAdded))]
    [MemoryPackUnion(6, typeof(BoardSnapshotRecord.EffectRemoved))]
    [MemoryPackUnion(7, typeof(BoardSnapshotRecord.Generated))]
    public partial interface IBoardSnapshotRecord
    {
    }
}