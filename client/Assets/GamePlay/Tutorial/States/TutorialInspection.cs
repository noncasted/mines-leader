using System;
using Shared;

namespace GamePlay.Tutorial
{
    internal abstract class TutorialInspection : TutorialStep
    {
        public virtual bool IsDetour => false;
        public abstract TutorialStep Next();
        public virtual PlayerSnapshotRecord.CardAdd Grant(Guid playerId) => null;

        public sealed override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent) => TutorialChange.Rejected;
    }
}
