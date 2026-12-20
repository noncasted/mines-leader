using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    public interface IChainReactionAnimation
    {
        UniTask Play(
            IReadOnlyLifetime lifetime,
            Guid player,
            IReadOnlyList<Position> seeds,
            IReadOnlyList<(Position Cell, int Seed)> shutters,
            Action<int> close);
    }
}
