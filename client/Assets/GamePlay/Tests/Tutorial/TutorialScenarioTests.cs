using System;
using System.Collections.Generic;
using System.Linq;
using GamePlay.Cards;
using GamePlay.Tutorial;
using NUnit.Framework;
using Shared;

namespace GamePlay.Tests
{
    public class TutorialScenarioTests
    {
        private readonly Guid _player = Guid.NewGuid();
        private readonly Guid _opponent = Guid.NewGuid();
        private TutorialScenario _lesson;

        [SetUp]
        public void SetUp()
        {
            _lesson = new TutorialScenario(_player, _opponent, new CardConfigOptions());
        }

        [Test]
        public void Inspections_FollowActions_AdvanceOnlyOnMatchingFocus()
        {
            Assert.That(TutorialScenario.StepCount, Is.EqualTo(13));
            AssertStep(TutorialFocus.Opening, 1);
            Assert.That(_lesson.Title, Is.EqualTo("First move"));
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.Opening));
            Assert.That(_lesson.Inspect(TutorialFocus.Turns).Accepted, Is.False);

            var open = Open(TutorialOptions.Opening);
            var first = _lesson.Apply(open);
            Assert.That(first.Opened.Any(c => c.Position == TutorialOptions.MineClue), Is.True);

            CheckInspection(TutorialFocus.Turns, 2, TutorialFocus.Mana, expectGrant: null);
            Assert.That(_lesson.Inspect(TutorialFocus.Turns).Accepted, Is.False);
            AssertStep(TutorialFocus.Flag, 3);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.MineClue));

            _lesson.Apply(Flag(TutorialOptions.Mine));
            var chord = _lesson.Apply(OpenMultiple(TutorialOptions.SafeClue));
            var bloodhound = _lesson.Apply(Play(chord.Grant, TutorialOptions.Bloodhound));
            Assert.That(bloodhound.Grant, Is.Null);

            var coinGrant = CheckInspection(TutorialFocus.Mana, 6, TutorialFocus.Turns, expectGrant: CardType.CoinToss);
            AssertStep(TutorialFocus.CoinToss, 7);

            var coinResult = _lesson.Apply(PlaySelf(coinGrant));
            Assert.That(coinResult.Accepted, Is.True);
            Assert.That(coinResult.Modifier, Is.Not.Null);
            Assert.That(coinResult.Modifier.Key, Is.EqualTo("cointoss"));
            Assert.That(coinResult.Modifier.Type, Is.EqualTo(PlayerModifier.AdditionalMoves));

            var zipGrant = CheckInspection(TutorialFocus.Buffs, 8, TutorialFocus.Mana, expectGrant: CardType.ZipZap);
            AssertStep(TutorialFocus.ZipZap, 9);

            _lesson.Apply(Play(zipGrant, TutorialOptions.ZipZap));
            CheckInspection(TutorialFocus.OpponentIntro, 10, TutorialFocus.Turns, expectGrant: null);
            AssertStep(TutorialFocus.OpponentTurn, 11);

            Assert.That(_lesson.PlayOpponentOpen(TutorialOptions.OpponentOpening).Count, Is.GreaterThan(1));
            Assert.That(_lesson.PlayOpponentFlag(TutorialOptions.OpponentFlag).IsFlagged, Is.True);
            Assert.That(_lesson.PlayOpponentOpen(TutorialOptions.OpponentSecondMove).Single().Position, Is.EqualTo(TutorialOptions.OpponentSecondMove));
            _lesson.CompleteOpponentTurn();

            CheckInspection(TutorialFocus.YourTurn, 12, TutorialFocus.OpponentIntro, expectGrant: CardType.Trebuchet);
            AssertStep(TutorialFocus.Trebuchet, 13);

            PlayerSnapshotRecord.CardAdd CheckInspection(TutorialFocus focus, int number, TutorialFocus wrong, CardType? expectGrant)
            {
                AssertStep(focus, number);
                Assert.That(_lesson.Inspect(wrong).Accepted, Is.False);
                AssertRejected(open);
                AssertRejected(Flag(TutorialOptions.Mine));
                AssertRejected(new SharedGameAction.CardUse());
                AssertStep(focus, number);

                var result = _lesson.Inspect(focus);
                Assert.That(result.Accepted, Is.True);
                if (expectGrant.HasValue)
                    AssertGrant(result.Grant, expectGrant.Value);
                else
                    Assert.That(result.Grant, Is.Null);

                return result.Grant;
            }
        }

        // The coordinator ships a size of 3, the shared defaults use 4.
        [TestCase(3)]
        [TestCase(4)]
        public void Lesson_FullFlow_ChordBuffOpponentAndTrebuchet(int size)
        {
            _lesson = new TutorialScenario(_player, _opponent, new CardConfigOptions
            {
                BloodHound_Normal = new CardConfigOptions.Bloodhound { Size = size }
            });
            AssertStep(TutorialFocus.Opening, 1);
            Assert.That(_lesson.Health, Is.EqualTo(TutorialOptions.Health));
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.Opening));

            var start = _lesson.Apply(Open(TutorialOptions.Opening));
            Assert.That(start.Grant, Is.Null);
            Assert.That(start.Opened.Count, Is.GreaterThan(1));
            AssertClue(start.Opened, TutorialOptions.MineClue, TutorialOptions.Mine);
            AssertClue(start.Opened, TutorialOptions.SafeClue, TutorialOptions.Mine, TutorialOptions.SafeNeighbour);

            AssertStep(TutorialFocus.Turns, 2);
            Assert.That(_lesson.Inspect(TutorialFocus.Turns).Accepted, Is.True);

            AssertStep(TutorialFocus.Flag, 3);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.MineClue));
            var flag = _lesson.Apply(Flag(TutorialOptions.Mine));
            AssertStep(TutorialFocus.Chord, 4);
            Assert.That(flag.Grant, Is.Null);
            Assert.That(flag.Flag.IsFlagged, Is.True);
            Assert.That(flag.Flag.Position, Is.EqualTo(TutorialOptions.Mine));
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.SafeClue));

            // Single open on safe neighbour is rejected; player must chord the highlighted 1.
            AssertRejected(Open(TutorialOptions.SafeNeighbour));
            var chord = _lesson.Apply(OpenMultiple(TutorialOptions.SafeClue));
            Assert.That(chord.Opened.Single().Position, Is.EqualTo(TutorialOptions.SafeNeighbour));
            AssertStep(TutorialFocus.Bloodhound, 5);
            AssertGrant(chord.Grant, CardType.Bloodhound);

            var bloodhound = Play(chord.Grant, TutorialOptions.Bloodhound);
            var first = _lesson.Apply(bloodhound);
            Assert.That(first.Grant, Is.Null);
            Assert.That(first.Use.CardId, Is.EqualTo(chord.Grant.CardId));
            var cleared = (CardActionSnapshot.Bloodhound)first.Use.Data;
            Assert.That(cleared.TargetPlayer, Is.EqualTo(_player));
            Assert.That(cleared.ExplodedCells, Is.EquivalentTo(new[] { new Position(11, 10), TutorialOptions.Bloodhound }));
            Assert.That(cleared.OpenedCells.Any(c => c.Position == TutorialOptions.ZipZap), Is.False);
            Assert.That(cleared.OpenedCells.Any(c => c.Position.DistanceTo(TutorialOptions.ZipZap) == 1), Is.True);
            Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count - 2));
            AssertRejected(bloodhound);

            AssertStep(TutorialFocus.Mana, 6);
            var coinGrant = _lesson.Inspect(TutorialFocus.Mana).Grant;
            AssertGrant(coinGrant, CardType.CoinToss);
            AssertStep(TutorialFocus.CoinToss, 7);

            var coin = _lesson.Apply(PlaySelf(coinGrant));
            Assert.That(coin.Accepted, Is.True);
            var coinData = (CardActionSnapshot.CoinToss)coin.Use.Data;
            Assert.That(coinData.TargetPlayer, Is.EqualTo(_player));
            Assert.That(coinData.IsHeads, Is.True);
            Assert.That(coin.Modifier, Is.Not.Null);

            AssertStep(TutorialFocus.Buffs, 8);
            var zipGrant = _lesson.Inspect(TutorialFocus.Buffs).Grant;
            AssertGrant(zipGrant, CardType.ZipZap);
            AssertStep(TutorialFocus.ZipZap, 9);

            var zipZap = Play(zipGrant, TutorialOptions.ZipZap);
            var second = _lesson.Apply(zipZap);
            Assert.That(second.Grant, Is.Null);
            Assert.That(second.Use.CardId, Is.EqualTo(zipGrant.CardId));
            var chain = (CardActionSnapshot.ZipZap)second.Use.Data;
            Assert.That(chain.TargetCells, Is.EqualTo(new[] { TutorialOptions.ZipZap, new Position(4, 13), new Position(3, 13) }));
            Assert.That(chain.OpenedCells.Select(c => c.Position), Is.SupersetOf(chain.TargetCells));
            Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count - 5));
            Assert.That(_lesson.Flags, Is.EqualTo(1));

            AssertStep(TutorialFocus.OpponentIntro, 10);
            Assert.That(_lesson.Inspect(TutorialFocus.OpponentIntro).Accepted, Is.True);
            AssertStep(TutorialFocus.OpponentTurn, 11);

            Assert.That(_lesson.PlayOpponentOpen(TutorialOptions.OpponentOpening).Count, Is.GreaterThan(1));
            Assert.That(_lesson.PlayOpponentFlag(TutorialOptions.OpponentFlag).IsFlagged, Is.True);
            Assert.That(_lesson.OpponentFlags, Is.EqualTo(1));
            Assert.That(_lesson.PlayOpponentOpen(TutorialOptions.OpponentSecondMove).Count, Is.EqualTo(1));
            _lesson.CompleteOpponentTurn();

            AssertStep(TutorialFocus.YourTurn, 12);
            var trebuchetGrant = _lesson.Inspect(TutorialFocus.YourTurn).Grant;
            AssertGrant(trebuchetGrant, CardType.Trebuchet);
            AssertStep(TutorialFocus.Trebuchet, 13);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.TrebuchetTarget));

            var opponentMinesBefore = _lesson.OpponentMines;
            var trebuchet = _lesson.Apply(Play(trebuchetGrant, TutorialOptions.TrebuchetTarget));
            Assert.That(trebuchet.Accepted, Is.True);
            var trebData = (CardActionSnapshot.Trebuchet)trebuchet.Use.Data;
            Assert.That(trebData.TargetPlayer, Is.EqualTo(_opponent));
            Assert.That(trebData.TakenCells.Count, Is.GreaterThan(0));
            Assert.That(_lesson.OpponentMines, Is.GreaterThan(opponentMinesBefore));

            Assert.That(_lesson.Completed, Is.True);
            AssertStep(TutorialFocus.Complete, 13);
            Assert.That(_lesson.Health, Is.EqualTo(TutorialOptions.Health));
            AssertRejected(Open(TutorialOptions.Opening));
        }

        [Test]
        public void OpeningReservedMine_ExplainsHealthOnce_AndKeepsMineFlaggable()
        {
            _lesson.Apply(Open(TutorialOptions.Opening));
            _lesson.Inspect(TutorialFocus.Turns);
            AssertStep(TutorialFocus.Flag, 3);

            var hit = _lesson.Apply(Open(TutorialOptions.Mine));
            Assert.That(hit.Accepted, Is.True);
            Assert.That(hit.Damaged, Is.True);
            Assert.That(hit.Explosion, Is.Null);
            Assert.That(hit.Opened, Is.Empty);
            Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count));
            Assert.That(_lesson.Health, Is.EqualTo(TutorialOptions.Health - 1));
            AssertStep(TutorialFocus.Health, 3);

            Assert.That(_lesson.Inspect(TutorialFocus.Health).Accepted, Is.True);
            AssertStep(TutorialFocus.Flag, 3);

            // Second attempt on the reserved mine does not re-show health or drain HP again.
            AssertRejected(Open(TutorialOptions.Mine));
            Assert.That(_lesson.Health, Is.EqualTo(TutorialOptions.Health - 1));
            AssertStep(TutorialFocus.Flag, 3);

            // The mine is still intact and flaggable.
            Assert.That(_lesson.Apply(Flag(TutorialOptions.Mine)).Accepted, Is.True);
            AssertStep(TutorialFocus.Chord, 4);
        }

        [Test]
        public void OpeningNonReservedMine_Explodes_ShowsHealthOnce_AndClampsHealthAtOne()
        {
            _lesson.Apply(Open(TutorialOptions.Opening));
            _lesson.Inspect(TutorialFocus.Turns);
            _lesson.Apply(Flag(TutorialOptions.Mine));
            AssertStep(TutorialFocus.Chord, 4);

            var minesBefore = _lesson.Mines;
            var firstMine = new Position(4, 10);
            var hit = _lesson.Apply(Open(firstMine));
            Assert.That(hit.Accepted, Is.True);
            Assert.That(hit.Damaged, Is.True);
            Assert.That(hit.Explosion, Is.EqualTo(firstMine));
            Assert.That(hit.Opened.Any(c => c.Position == firstMine), Is.True);
            Assert.That(_lesson.Mines, Is.EqualTo(minesBefore - 1));
            Assert.That(_lesson.Health, Is.EqualTo(TutorialOptions.Health - 1));
            AssertStep(TutorialFocus.Health, 4);

            Assert.That(_lesson.Inspect(TutorialFocus.Health).Accepted, Is.True);
            AssertStep(TutorialFocus.Chord, 4);

            // Further mine hits explode without repeating the Health detour and never kill the player.
            var secondHit = _lesson.Apply(Open(new Position(5, 9)));
            Assert.That(secondHit.Accepted, Is.True);
            Assert.That(secondHit.Damaged, Is.True);
            Assert.That(secondHit.Explosion, Is.EqualTo(new Position(5, 9)));
            Assert.That(_lesson.Health, Is.EqualTo(1));
            AssertStep(TutorialFocus.Chord, 4);

            var thirdHit = _lesson.Apply(Open(new Position(8, 9)));
            Assert.That(thirdHit.Accepted, Is.True);
            Assert.That(_lesson.Health, Is.EqualTo(1));
            AssertStep(TutorialFocus.Chord, 4);

            // Chord still advances the lesson.
            Assert.That(_lesson.Apply(OpenMultiple(TutorialOptions.SafeClue)).Accepted, Is.True);
            AssertStep(TutorialFocus.Bloodhound, 5);
        }

        [Test]
        public void MistakesAndRepeatedInput_KeepTheClueAndAllowRetry()
        {
            var initial = _lesson.Hint;
            AssertRejected(Flag(TutorialOptions.Mine));
            Assert.That(_lesson.Hint, Is.Not.EqualTo(initial));

            var first = Open(TutorialOptions.Opening);
            var opening = _lesson.Apply(first);
            AssertRejected(first);
            Assert.That(_lesson.Inspect(TutorialFocus.Turns).Accepted, Is.True);

            AssertRejected(Flag(TutorialOptions.SafeNeighbour));
            Assert.That(_lesson.Flags, Is.Zero);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.MineClue));

            var flag = Flag(TutorialOptions.Mine);
            Assert.That(_lesson.Apply(flag).Accepted, Is.True);
            AssertRejected(flag);
            AssertRejected(new SharedGameAction.RemoveFlag { Position = TutorialOptions.Mine });
            AssertGrant(_lesson.Apply(OpenMultiple(TutorialOptions.SafeClue)).Grant, CardType.Bloodhound);

            var replay = new TutorialScenario(_player, _opponent, new CardConfigOptions());
            Assert.That(replay.Flags, Is.Zero);
            Assert.That(replay.Health, Is.EqualTo(TutorialOptions.Health));
            Assert.That(replay.Hint, Is.EqualTo(initial));
            Assert.That(replay.Apply(first).Opened, Is.EquivalentTo(opening.Opened));
        }

        [Test]
        public void CancelledDropOrWrongCard_LeavesTheSameCardPlayable()
        {
            _lesson.Apply(Open(TutorialOptions.Opening));
            _lesson.Inspect(TutorialFocus.Turns);
            _lesson.Apply(Flag(TutorialOptions.Mine));
            var card = _lesson.Apply(OpenMultiple(TutorialOptions.SafeClue)).Grant;
            AssertRejected(Play(card, CardDropResult.Failed.Position.ToPosition()));
            AssertRejected(Play(card, TutorialOptions.ZipZap));
            AssertRejected(new SharedGameAction.CardUse
            {
                CardId = Guid.NewGuid(),
                Payload = Play(card, TutorialOptions.Bloodhound).Payload
            });
            AssertRejected(new SharedGameAction.CardUse
            {
                CardId = card.CardId,
                Payload = new CardUsePayload.ZipZap { Type = CardType.ZipZap, Position = TutorialOptions.Bloodhound }
            });
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.Bloodhound));
            Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count));

            Assert.That(_lesson.Apply(Play(card, TutorialOptions.Bloodhound)).Accepted, Is.True);
            var coin = _lesson.Inspect(TutorialFocus.Mana).Grant;
            AssertGrant(coin, CardType.CoinToss);
            Assert.That(_lesson.Apply(PlaySelf(coin)).Accepted, Is.True);

            var zip = _lesson.Inspect(TutorialFocus.Buffs).Grant;
            AssertGrant(zip, CardType.ZipZap);
            AssertRejected(Play(zip, CardDropResult.Failed.Position.ToPosition()));
            Assert.That(_lesson.Apply(Play(zip, TutorialOptions.ZipZap)).Accepted, Is.True);
        }

        private void AssertStep(TutorialFocus focus, int number)
        {
            Assert.That(_lesson.Focus, Is.EqualTo(focus));
            Assert.That(_lesson.StepNumber, Is.EqualTo(number));
            Assert.That(_lesson.Title, Is.Not.Empty);
            Assert.That(_lesson.Hint, Is.Not.Empty);
            Assert.That(_lesson.Instruction, Is.Not.Empty);
        }

        private static void AssertClue(IReadOnlyList<OpenedCell> opened, Position clue, params Position[] covered)
        {
            Assert.That(opened.Single(cell => cell.Position == clue).MinesAround, Is.EqualTo(1));
            var neighbours = new List<Position>();

            for (var x = clue.x - 1; x <= clue.x + 1; x++)
            {
                for (var y = clue.y - 1; y <= clue.y + 1; y++)
                    neighbours.Add(new Position(x, y));
            }

            Assert.That(neighbours.Except(opened.Select(c => c.Position)), Is.EquivalentTo(covered));
        }

        private void AssertRejected(INetworkContext action)
        {
            var result = _lesson.Apply(action);
            Assert.That(result.Accepted, Is.False);
            Assert.That(result.Grant, Is.Null);
            Assert.That(result.Use, Is.Null);
            Assert.That(result.Opened, Is.Empty);
            Assert.That(result.Flag, Is.Null);
            Assert.That(result.Explosion, Is.Null);
            Assert.That(result.Damaged, Is.False);
            Assert.That(result.Modifier, Is.Null);
        }

        private void AssertGrant(PlayerSnapshotRecord.CardAdd grant, CardType type)
        {
            Assert.That(grant.PlayerId, Is.EqualTo(_player));
            Assert.That(grant.CardId, Is.Not.EqualTo(Guid.Empty));
            Assert.That(grant.Type, Is.EqualTo(type));
            Assert.That(grant.IsStash, Is.False);
        }

        private static SharedGameAction.Open Open(Position position) => new() { Position = position };

        private static SharedGameAction.OpenMultiple OpenMultiple(Position position) => new() { Position = position };

        private static SharedGameAction.SetFlag Flag(Position position) => new() { Position = position };

        private static SharedGameAction.CardUse PlaySelf(PlayerSnapshotRecord.CardAdd card)
        {
            return new SharedGameAction.CardUse
            {
                CardId = card.CardId,
                Payload = new CardUsePayload.CoinToss { Type = card.Type }
            };
        }

        private static SharedGameAction.CardUse Play(PlayerSnapshotRecord.CardAdd card, Position position)
        {
            ICardUsePayload payload = card.Type switch
            {
                CardType.Bloodhound => new CardUsePayload.Bloodhound { Type = card.Type, Position = position },
                CardType.ZipZap => new CardUsePayload.ZipZap { CardId = card.CardId, Type = card.Type, Position = position },
                CardType.Trebuchet => new CardUsePayload.Trebuchet { Type = card.Type, Position = position },
                _ => throw new ArgumentOutOfRangeException(nameof(card.Type), card.Type, null)
            };

            return new SharedGameAction.CardUse
            {
                CardId = card.CardId,
                Payload = payload
            };
        }
    }
}
