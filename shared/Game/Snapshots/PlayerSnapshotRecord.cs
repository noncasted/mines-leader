using System;
using MemoryPack;

namespace Shared
{
    public partial class PlayerSnapshotRecord
    {
        [MemoryPackable]
        public partial class CardUse : IMoveSnapshotRecord
        {
            public Guid PlayerId { get; init; }
            public ICardActionData Data { get; init; }
            public Guid CardId { get; init; }
            public bool HasDropPosition { get; init; }
            public float DropX { get; init; }
            public float DropY { get; init; }
        }

        [MemoryPackable]
        public partial class CardAdd : IMoveSnapshotRecord
        {
            public Guid PlayerId { get; init; }
            public CardType Type { get; init; }
            public Guid CardId { get; init; }
            public bool IsStash { get; init; }
        }

        /// <summary>
        /// The card leaves the hand. IsStash means the card does not just vanish,
        /// but flies to the stash beyond the screen edge (a discard from the hand, not a play).
        /// </summary>
        [MemoryPackable]
        public partial class CardRemove : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
            public required Guid CardId { get; init; }
            public bool IsStash { get; init; }
        }

        [MemoryPackable]
        public partial class ManaUpdate : IMoveSnapshotRecord
        {
            public Guid PlayerId { get; init; }
            public int Current { get; init; }
            public int BaseMax { get; init; }
            public int ResultMax { get; init; }
        }

        [MemoryPackable]
        public partial class HealthUpdate : IMoveSnapshotRecord
        {
            public Guid PlayerId { get; init; }
            public int Current { get; init; }
            public int BaseMax { get; init; }
            public int ResultMax { get; init; }
        }

        [MemoryPackable]
        public partial class MovesUpdate : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
            public required int Left { get; init; }
            public required int BaseMax { get; init; }
            public required int ResultMax { get; init; }
            public required bool IsAvailable { get; init; }
        }

        [MemoryPackable]
        public partial class ModifierUpdate : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
            public DurationalModifierOverview Overview { get; init; } = new();
        }

        [MemoryPackable]
        public partial class DeckUpdate : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
            public required int Count { get; init; }
        }

        /// <summary>
        /// Cards the player has played and which lie on the table move to the stash.
        /// The server decides the moment, until then the client keeps the cards in the dropped state.
        /// </summary>
        [MemoryPackable]
        public partial class CardsStashed : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
        }

        [MemoryPackable]
        public partial class StashUpdate : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
            public required int Count { get; init; }
        }

        [MemoryPackable]
        public partial class BoardStateUpdate : IMoveSnapshotRecord
        {
            public required Guid PlayerId { get; init; }
            public required int Mines { get; init; }
            public required int Flags { get; init; }
        }
    }
}