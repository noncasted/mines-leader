#nullable enable annotations
using System;
using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    public partial class CardActionSnapshot
    {
        [MemoryPackable]
        public partial class Trebuchet : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> TakenCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class OpponentBomb : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<OpenedCell> OpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
            public IReadOnlyList<Position> ExplodedCells { get; init; }
        }

        [MemoryPackable]
        public partial class OpponentFlagErase : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> UnflaggedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class OpponentFlagReshuffle : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> FlaggedCells { get; init; }
            public IReadOnlyList<Position> UnflaggedCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class Smoke : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> OpenedCells { get; init; }
            public Position[] AffectedCells { get; init; }
            public Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class ChainReaction : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> SpawnedMines { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> TakenCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class FogOfWar : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public Position[] AffectedCells { get; init; }
            public Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class MineCluster : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> TakenCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class CarpetBomb : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> TakenCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class FortuneBlast : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public int ActualSize { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public IReadOnlyList<Position> TakenCells { get; init; }
            public IReadOnlyList<OpenedCell> UpdatedFreeCells { get; init; }
        }

        [MemoryPackable]
        public partial class ChaosFog : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public int ActualSize { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public Position[] AffectedCells { get; init; }
            public Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class Frost : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> FrozenCells { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public Position[] AffectedCells { get; init; }
            public Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class Blackout : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public IReadOnlyList<Position> AffectedCells { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }
            public Guid EffectId { get; init; }
        }

        [MemoryPackable]
        public partial class DimensionRift : ICardActionData
        {
            public Guid TargetPlayer { get; init; }
            public Guid OwnerPlayer { get; init; }
            public IReadOnlyList<Position> TargetCells { get; init; }

            public IReadOnlyList<Position> OwnerTakenCells { get; init; }
            public IReadOnlyList<Position> OwnerFlaggedCells { get; init; }
            public IReadOnlyList<Position> OwnerUnflaggedCells { get; init; }
            public IReadOnlyList<OpenedCell> OwnerOpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> OwnerUpdatedFreeCells { get; init; }

            public IReadOnlyList<Position> TargetTakenCells { get; init; }
            public IReadOnlyList<Position> TargetFlaggedCells { get; init; }
            public IReadOnlyList<Position> TargetUnflaggedCells { get; init; }
            public IReadOnlyList<OpenedCell> TargetOpenedCells { get; init; }
            public IReadOnlyList<OpenedCell> TargetUpdatedFreeCells { get; init; }
        }
    }
}
