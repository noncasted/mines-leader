using System;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialYourTurn : TutorialInspection
    {
        private readonly TutorialTrebuchet _next = new();

        public override TutorialFocus Focus => TutorialFocus.YourTurn;
        public override string Title => "Your turn!";
        public override string Hint => "Your opponent ended their turn — your board lit up and your resources refilled.";
        public override string Instruction => "Tap anywhere to receive Trebuchet";
        public override string Retry => Hint;

        public override TutorialStep Next() => _next;
        public override PlayerSnapshotRecord.CardAdd Grant(Guid playerId) => _next.Grant(playerId);
    }
}
