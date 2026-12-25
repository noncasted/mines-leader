using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Shared;

namespace Menu.Unlocks;

public interface IMenuRewardSource
{
    string Label { get; }

    UniTask<IReadOnlyList<CardType>> GetOptions();

    UniTask<bool> Claim(CardType card);
}
