using System;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialBuffs : TutorialInspection
    {
        private readonly TutorialZipZap _next = new();

        public override TutorialFocus Focus => TutorialFocus.Buffs;
        public override string Title => "Modifiers";
        public override string Hint => "Active buffs and debuffs appear here. Coin Toss gave you +2 turns this round.";
        public override string Instruction => "Tap anywhere to continue";
        public override string Retry => Hint;

        public override TutorialStep Next() => _next;
        public override PlayerSnapshotRecord.CardAdd Grant(Guid playerId) => _next.Grant(playerId);
    }
}
