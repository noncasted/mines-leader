using System;
using System.Collections.Generic;
using Shared;

namespace GamePlay.Tutorial
{
    public sealed class TutorialChange
    {
        internal TutorialChange(
            TutorialStep next,
            IReadOnlyList<OpenedCell> opened = null,
            BoardSnapshotRecord.Flag flag = null,
            PlayerSnapshotRecord.CardUse use = null,
            PlayerSnapshotRecord.CardAdd grant = null,
            Position? explosion = null,
            bool damaged = false,
            DurationalModifierOverview modifier = null)
        {
            Next = next;
            Opened = opened ?? Array.Empty<OpenedCell>();
            Flag = flag;
            Use = use;
            Grant = grant;
            Explosion = explosion;
            Damaged = damaged;
            Modifier = modifier;
        }

        internal static TutorialChange Rejected { get; } = new(null);
        internal TutorialStep Next { get; }
        public bool Accepted => Next != null;
        public IReadOnlyList<OpenedCell> Opened { get; }
        public BoardSnapshotRecord.Flag Flag { get; }
        public PlayerSnapshotRecord.CardUse Use { get; }
        public PlayerSnapshotRecord.CardAdd Grant { get; }
        public Position? Explosion { get; }
        public bool Damaged { get; }
        public DurationalModifierOverview Modifier { get; }
    }
}
