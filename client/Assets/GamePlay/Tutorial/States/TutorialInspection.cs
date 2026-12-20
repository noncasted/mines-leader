using Shared;

namespace GamePlay.Tutorial
{
    internal abstract class TutorialInspection : TutorialStep
    {
        public abstract TutorialStep Next();

        public sealed override TutorialChange Apply(INetworkContext action, TutorialBoard board) => TutorialChange.Rejected;
    }
}
