using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class ChainReactionAnimation : IChainReactionAnimation
    {
        public ChainReactionAnimation(IGameContext context, ICardVfxFactory factory)
        {
            _context = context;
            _factory = factory;
        }

        private readonly IGameContext _context;
        private readonly ICardVfxFactory _factory;

        public async UniTask Play(
            IReadOnlyLifetime lifetime,
            Guid player,
            IReadOnlyList<Position> seeds,
            IReadOnlyList<(Position Cell, int Seed)> shutters,
            Action<int> close)
        {
            var board = _context.GetPlayer(player).Board;
            var route = new IBoardCell[seeds.Count];
            var covers = new (IBoardCell Cell, int Seed)[shutters.Count];

            for (var i = 0; i < seeds.Count; i++)
                route[i] = board.GetSyncedCell(player, seeds[i]);

            for (var i = 0; i < shutters.Count; i++)
                covers[i] = (board.GetSyncedCell(player, shutters[i].Cell), shutters[i].Seed);

            var prefab = GamePlayPrefabs.ChainReaction;
            var effect = lifetime.Child();

            try
            {
                await Take().Play(effect, route, covers, Take, close);
            }
            finally
            {
                effect.Terminate();
            }

            ChainReactionView Take() => _factory.Create(effect, prefab, Vector2.zero);
        }
    }
}
