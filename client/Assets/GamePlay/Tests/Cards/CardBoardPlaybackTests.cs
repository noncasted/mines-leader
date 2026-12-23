using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using Internal;
using NUnit.Framework;
using Shared;
using UnityEngine;

namespace GamePlay.Tests
{
    public class CardBoardPlaybackTests
    {
        private static readonly Position First = new(1, 1);
        private static readonly Position Second = new(3, 1);
        private static readonly Position Between = new(2, 1);
        private static readonly Position Spread = new(4, 1);
        private static readonly Position Hidden = new(4, 2);

        private Lifetime _lifetime;
        private FakeGameContext _context;
        private BoardProbe _board;
        private Die _die;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _context = new FakeGameContext(
                new FakePlayer(Guid.NewGuid(), FakeBoard.Match(Vector2.zero)),
                new FakePlayer(Guid.NewGuid(), FakeBoard.Match(Vector2.zero)));
            _board = new BoardProbe();
            _die = new Die();
        }

        [TearDown]
        public void TearDown()
        {
            _lifetime.Terminate();
        }

        [Test]
        public void Diamond_AwaitsDie_OnlyCascadePulsesBeyondTheTarget()
        {
            var opened = new[] { new OpenedCell { Position = First }, new OpenedCell { Position = Spread } };
            var payload = new CardActionSnapshot.ChaosDiamond
            {
                TargetPlayer = _context.Self.Id,
                ActualSize = 3,
                TargetCells = new[] { First, Second },
                OpenedCells = opened,
                FlaggedCells = new[] { Second },
                UpdatedFreeCells = opened
            };

            var play = RunDiamondWithoutPrefab(payload);
            Assert.IsEmpty(_board.Events);
            Assert.AreEqual(3, _die.Result);
            Assert.IsTrue(_die.IsOwned);

            _die.Land();
            play.GetAwaiter().GetResult();

            CollectionAssert.AreEqual(new[]
            {
                $"target {First}", $"target {Second}", $"flag {Second}", $"action {Spread}", "open"
            }, _board.Events);
            Assert.AreEqual(_context.Self.Id, _board.Player);
        }

        [Test]
        public void InterruptedPreview_LateDieDoesNotTouchTheBoard()
        {
            var play = StartDiamond();
            _lifetime.Terminate();
            _die.Land();

            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            Assert.IsEmpty(_board.Events);
        }

        [Test]
        public void Chain_OrderedImpactsOnlyCoverVisibleChanges_OverlapClosesOnce()
        {
            var play = StartChain();
            CollectionAssert.AreEqual(new[] { $"impact {First}" }, _board.Events);

            _board.FinishFirstTarget();
            play.GetAwaiter().GetResult();

            CollectionAssert.AreEqual(new[]
            {
                $"impact {First}", $"close {Between}", $"impact {Second}", $"close {Spread}", "open"
            }, _board.Events);
            Assert.AreEqual(_context.Other.Id, _board.Player);
        }

        [Test]
        public void InterruptedChain_NoLaterSeedOrResult()
        {
            var play = StartChain();
            _lifetime.Terminate();
            _board.FinishFirstTarget();

            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            CollectionAssert.AreEqual(new[] { $"impact {First}" }, _board.Events);
        }

        private async UniTask RunDiamondWithoutPrefab(CardActionSnapshot.ChaosDiamond payload)
        {
            var isOwned = _context.Self.Id == payload.TargetPlayer;
            await _die.PlayDiceRoll(_lifetime, payload.ActualSize, isOwned);
            _lifetime.Token.ThrowIfCancellationRequested();

            var timeline = new ChaosDiamondTimeline(_context.Self.Board, _board, payload);
            await timeline.Select(_lifetime);
            timeline.Advance(_lifetime, timeline.End);
            await timeline.Reveal(_lifetime);
        }

        private UniTask StartDiamond()
        {
            var opened = new[] { new OpenedCell { Position = First }, new OpenedCell { Position = Spread } };
            var action = new CardChaosDiamondAction.Snapshot(_board, _die, _context, new UnusedVfxFactory());
            return action.Sync(_lifetime, new CardActionSnapshot.ChaosDiamond
            {
                TargetPlayer = _context.Self.Id,
                ActualSize = 3,
                TargetCells = new[] { First, Second },
                OpenedCells = opened,
                FlaggedCells = new[] { Second },
                UpdatedFreeCells = opened
            });
        }

        private sealed class UnusedVfxFactory : ICardVfxFactory
        {
            public T Create<T>(IReadOnlyLifetime lifetime, T prefab, Vector2 position, float angle = 0) where T : MonoBehaviour
                => throw new NotSupportedException();
        }

        private UniTask StartChain()
        {
            var action = new CardChainReactionAction.Snapshot(_board, _board);
            return action.Sync(_lifetime, new CardActionSnapshot.ChainReaction
            {
                TargetPlayer = _context.Other.Id,
                TargetCells = new[] { First, Second },
                SpawnedMines = new[] { Between, Spread, Hidden },
                TakenCells = new[] { Between, Spread },
                UpdatedFreeCells = Array.Empty<OpenedCell>()
            });
        }

        private sealed class Die : IGameRandom
        {
            private readonly UniTaskCompletionSource<Vector2> _landing = new();

            public int Result { get; private set; }
            public bool IsOwned { get; private set; }

            public UniTask<Vector2> PlayDiceRoll(IReadOnlyLifetime lifetime, int result, bool isOwned)
            {
                Result = result;
                IsOwned = isOwned;
                return _landing.Task;
            }

            public void Land() => _landing.TrySetResult(Vector2.zero);
            public void ResetViews() => throw new NotSupportedException();
            public Vector2 GetLandingPosition(bool isOwned) => throw new NotSupportedException();

            public UniTask<Vector2> PlayCoinFlip(IReadOnlyLifetime lifetime, bool isHeads, bool isOwned)
                => throw new NotSupportedException();
        }

        private sealed class BoardProbe : IBoardCellsAnimator, IChainReactionAnimation
        {
            private readonly List<string> _events = new();
            private readonly UniTaskCompletionSource _firstTarget = new();

            public IReadOnlyList<string> Events => _events;
            public Guid Player { get; private set; }

            public async UniTask Play(
                IReadOnlyLifetime lifetime,
                Guid player,
                IReadOnlyList<Position> seeds,
                IReadOnlyList<(Position Cell, int Seed)> shutters,
                Action<int> close)
            {
                Player = player;
                for (var index = 0; index < seeds.Count; index++)
                {
                    _events.Add($"impact {seeds[index]}");

                    if (index == 0)
                        await _firstTarget.Task;

                    for (var i = 0; i < shutters.Count; i++)
                    {
                        if (shutters[i].Seed == index)
                            close(i);
                    }
                }
            }

            public void FinishFirstTarget() => _firstTarget.TrySetResult();

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Player = targetPlayer;

                foreach (var position in positions)
                    _events.Add($"target {position}");

                return UniTask.CompletedTask;
            }

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                foreach (var position in positions)
                    _events.Add($"action {position}");

                return UniTask.CompletedTask;
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                _events.Add("open");
                return UniTask.CompletedTask;
            }

            public void FlagCell(Guid targetPlayer, Position position) => _events.Add($"flag {position}");
            public void EnsureTaken(Guid targetPlayer, Position position) => _events.Add($"close {position}");
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();

            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type)
                => throw new NotSupportedException();

            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position)
                => throw new NotSupportedException();
        }
    }
}
