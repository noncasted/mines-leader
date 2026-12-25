using Shared;

namespace GamePlay.Tutorial
{
    internal abstract class TutorialStep
    {
        public abstract TutorialFocus Focus { get; }
        public abstract string Title { get; }
        public abstract string Instruction { get; }
        public abstract string Hint { get; }
        public abstract string Retry { get; }
        public virtual Position? Target => null;
        public abstract TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent);
    }
}
