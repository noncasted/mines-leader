using System;
using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    public interface ITrebuchetAnimation
    {
        UniTask Play(
            IReadOnlyLifetime lifetime,
            CardActionSnapshot.Trebuchet payload,
            Action<int> close,
            Func<UniTask> updateCounts);
    }
}
