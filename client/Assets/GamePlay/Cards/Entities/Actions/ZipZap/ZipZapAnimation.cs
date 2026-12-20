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
    public sealed class ZipZapAnimation : IZipZapAnimation
    {
        public ZipZapAnimation(IGameContext context, ICardVfxFactory factory, IZipZapFeedback feedback)
        {
            _context = context;
            _factory = factory;
            _feedback = feedback;
        }

        private readonly IGameContext _context;
        private readonly ICardVfxFactory _factory;
        private readonly IZipZapFeedback _feedback;

        public async UniTask Play(IReadOnlyLifetime lifetime, Guid player, IReadOnlyList<Position> targets)
        {
            var board = _context.GetPlayer(player).Board;
            var route = new IBoardCell[targets.Count];

            for (var i = 0; i < targets.Count; i++)
                route[i] = board.GetSyncedCell(player, targets[i]);

            var prefab = GamePlayAssets.ZipZapOptions.LinePrefab;
            var effect = lifetime.Child();

            try
            {
                await Take().Play(effect, route, Take, _feedback);
            }
            finally
            {
                effect.Terminate();
            }

            ZipZapLine Take() => _factory.Create(effect, prefab, Vector2.zero);
        }
    }
}
