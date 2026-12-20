namespace GamePlay.Tutorial
{
    internal sealed class TutorialMana : TutorialInspection
    {
        public override TutorialFocus Focus => TutorialFocus.Mana;
        public override string Title => "Mana";
        public override string Hint => "Playing a card costs mana.";
        public override string Instruction => "Tap the mana counter";
        public override string Retry => "Look for the mana you can spend.";

        public override TutorialStep Next() => new TutorialTurns();
    }
}
