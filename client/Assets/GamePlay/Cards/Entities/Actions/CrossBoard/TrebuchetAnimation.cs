using System;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class TrebuchetAnimation : ITrebuchetAnimation
    {
        public TrebuchetAnimation(IGameContext context, ICardVfxFactory factory)
        {
            _context = context;
            _factory = factory;
        }

        private readonly IGameContext _context;
        private readonly ICardVfxFactory _factory;

        public async UniTask Play(
            IReadOnlyLifetime lifetime,
            CardActionSnapshot.Trebuchet payload,
            Action<int> close,
            Func<UniTask> updateCounts)
        {
            var player = payload.TargetPlayer;
            var target = _context.GetPlayer(player);
            var board = target.Board;
            var timeline = new TrebuchetTimeline(payload.TakenCells);
            var targets = new IBoardCell[payload.TakenCells.Count];
            var changes = new (IBoardCell Cell, int Count)[payload.UpdatedFreeCells.Count];

            for (var i = 0; i < targets.Length; i++)
                targets[i] = board.GetSyncedCell(player, payload.TakenCells[i]);

            for (var i = 0; i < changes.Length; i++)
            {
                var cell = payload.UpdatedFreeCells[i];
                changes[i] = (board.GetSyncedCell(player, cell.Position), cell.MinesAround);
            }

            var prefab = GamePlayPrefabs.Trebuchet;
            var effect = lifetime.Child();

            try
            {
                await Take().Play(effect, timeline, target == _context.Self, targets, changes, Take, close, updateCounts);
            }
            finally
            {
                effect.Terminate();
            }

            TrebuchetView Take() => _factory.Create(effect, prefab, Vector2.zero);
        }
    }
}
