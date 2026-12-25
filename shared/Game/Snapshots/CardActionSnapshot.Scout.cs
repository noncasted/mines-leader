#nullable enable annotations
using System;
using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    public partial class CardActionSnapshot
    {
        [MemoryPackable]
        public partial class ZipZap : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class Bloodhound : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> ExplodedCells { get; init; }
        }

        [MemoryPackable]
        public partial class ErosionDozer : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> ExplodedCells { get; init; }
        }

        [MemoryPackable]
        public partial class MinefieldScout : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> RevealedCells { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> FlaggedCells { get; init; }
        }

        [MemoryPackable]
        public partial class Sonar : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> FlaggedCells { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class Excavator : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> FlaggedCells { get; init; }
        }

        [MemoryPackable]
        public partial class ThermalVision : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> HighlightedMines { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public Position[] AffectedCells { get; init; }
            public Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class ChaosDiamond : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public int ActualSize { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> FlaggedCells { get; init; }
        }

        [MemoryPackable]
        public partial class ChaosScout : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public int ActualLength { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> FlaggedCells { get; init; }
        }

        [MemoryPackable]
        public partial class FortuneCookie : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> RevealedMines { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public Position[] AffectedCells { get; init; }
            public Guid EffectId { get; init; }
        }
    }
}
