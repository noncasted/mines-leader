using System;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialMana : TutorialInspection
    {
        private readonly TutorialCoinToss _next = new();

        public override TutorialFocus Focus => TutorialFocus.Mana;
        public override string Title => "Mana";
        public override string Hint => "Playing a card spent mana. Check your mana before playing cards.";
        public override string Instruction => "Tap anywhere to continue";
        public override string Retry => Hint;

        public override TutorialStep Next() => _next;
        public override PlayerSnapshotRecord.CardAdd Grant(Guid playerId) => _next.Grant(playerId);
    }
}
