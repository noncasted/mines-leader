using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    public interface IZipZapAnimation
    {
        UniTask Play(IReadOnlyLifetime lifetime, Guid player, IReadOnlyList<Position> targets);
    }
}
