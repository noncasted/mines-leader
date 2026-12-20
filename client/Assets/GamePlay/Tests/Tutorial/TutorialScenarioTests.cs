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
        private TutorialScenario _lesson;

        [SetUp]
        public void SetUp()
        {
            _lesson = new TutorialScenario(_player, new CardConfigOptions());
        }

        [Test]
        public void Inspections_AdvanceOnlyOnMatchingTap_WithoutPlaying()
        {
            Assert.That(TutorialScenario.StepCount, Is.EqualTo(10));
            Assert.That(_lesson.Title, Is.EqualTo("Your board"));
            Assert.That(_lesson.Hint, Is.EqualTo("Open safe squares and flag mines."));
            Assert.That(_lesson.Instruction, Is.EqualTo("Tap the board to continue"));
            var open = Open(TutorialOptions.Opening);
            CheckInspection(TutorialFocus.Board, 1, TutorialFocus.Mana);
            CheckInspection(TutorialFocus.Mana, 2, TutorialFocus.Board);
            CheckInspection(TutorialFocus.Turns, 3, TutorialFocus.Mana);

            Assert.That(_lesson.Inspect(TutorialFocus.Opening), Is.False);
            AssertStep(TutorialFocus.Opening, 4);
            var first = _lesson.Apply(open);
            Assert.That(first.Opened.Any(c => c.Position == TutorialOptions.MineClue), Is.True);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.MineClue));
            CheckInspection(TutorialFocus.Clue, 5, TutorialFocus.Turns);
            Assert.That(_lesson.Inspect(TutorialFocus.Clue), Is.False);
            AssertStep(TutorialFocus.Flag, 6);

            void CheckInspection(TutorialFocus focus, int number, TutorialFocus wrong)
            {
                AssertStep(focus, number);
                var hint = _lesson.Hint;
                Assert.That(_lesson.Inspect(wrong), Is.False);
                Assert.That(_lesson.Hint, Is.Not.EqualTo(hint));
                AssertRejected(open);
                AssertRejected(Flag(TutorialOptions.Mine));
                AssertRejected(new SharedGameAction.CardUse());
                AssertStep(focus, number);
                Assert.That(_lesson.Inspect(focus), Is.True);
                Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count));
                Assert.That(_lesson.Flags, Is.Zero);
            }
        }

        // The coordinator ships a size of 3, the shared defaults use 4.
        [TestCase(3, 8, 4, 7, 3)]
        [TestCase(4, 7, 3, 8, 3)]
        [TestCase(3, 8, 4, 7, 4)]
        [TestCase(4, 7, 3, 8, 4)]
        public void Lesson_DeducesMine_GrantsOneCardPerSuccess_EndsWithoutHighlight(
            int firstX, int firstY, int lastX, int lastY, int size)
        {
            _lesson = new TutorialScenario(_player, new CardConfigOptions
            {
                BloodHound_Normal = new CardConfigOptions.Bloodhound { Size = size }
            });
            InspectResources(_lesson);
            AssertStep(TutorialFocus.Opening, 4);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.Opening));
            var start = _lesson.Apply(Open(TutorialOptions.Opening));
            Assert.That(start.Grant, Is.Null);
            Assert.That(start.Opened.Count, Is.GreaterThan(1));
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.MineClue));
            AssertClue(start.Opened, TutorialOptions.MineClue, TutorialOptions.Mine);
            AssertClue(start.Opened, TutorialOptions.SafeClue, TutorialOptions.Mine, new Position(3, 8));

            AssertStep(TutorialFocus.Clue, 5);
            Assert.That(_lesson.Inspect(TutorialFocus.Clue), Is.True);
            AssertStep(TutorialFocus.Flag, 6);
            var flag = _lesson.Apply(Flag(TutorialOptions.Mine));
            AssertStep(TutorialFocus.Neighbour, 7);
            Assert.That(flag.Grant, Is.Null);
            Assert.That(flag.Flag.IsFlagged, Is.True);
            Assert.That(flag.Flag.Position, Is.EqualTo(TutorialOptions.Mine));
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.SafeClue));

            var move = Open(new Position(firstX, firstY));
            var safe = _lesson.Apply(move);
            Assert.That(safe.Opened.Single().Position, Is.EqualTo(move.Position));
            AssertStep(TutorialFocus.Bloodhound, 8);
            AssertGrant(safe.Grant, CardType.Bloodhound);
            AssertRejected(move);

            var bloodhound = Play(safe.Grant, TutorialOptions.Bloodhound);
            var first = _lesson.Apply(bloodhound);
            Assert.That(first.Use.CardId, Is.EqualTo(safe.Grant.CardId));
            var cleared = (CardActionSnapshot.Bloodhound)first.Use.Data;
            Assert.That(cleared.TargetPlayer, Is.EqualTo(_player));
            Assert.That(cleared.ExplodedCells, Is.EquivalentTo(new[] { new Position(11, 10), TutorialOptions.Bloodhound }));
            Assert.That(cleared.OpenedCells.Any(c => c.Position == TutorialOptions.ZipZap), Is.False);
            Assert.That(cleared.OpenedCells.Any(c => c.Position.DistanceTo(TutorialOptions.ZipZap) == 1), Is.True);
            Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count - 2));
            AssertStep(TutorialFocus.ZipZap, 9);
            AssertGrant(first.Grant, CardType.ZipZap);
            Assert.That(first.Grant.CardId, Is.Not.EqualTo(safe.Grant.CardId));
            AssertRejected(bloodhound);

            var zipZap = Play(first.Grant, TutorialOptions.ZipZap);
            var second = _lesson.Apply(zipZap);
            Assert.That(second.Grant, Is.Null);
            Assert.That(second.Use.CardId, Is.EqualTo(first.Grant.CardId));
            var chain = (CardActionSnapshot.ZipZap)second.Use.Data;
            Assert.That(chain.TargetCells, Is.EqualTo(new[] { TutorialOptions.ZipZap, new Position(4, 13), new Position(3, 13) }));
            Assert.That(chain.OpenedCells.Select(c => c.Position), Is.SupersetOf(chain.TargetCells));
            Assert.That(_lesson.Mines, Is.EqualTo(TutorialOptions.Mines.Count - 5));
            Assert.That(_lesson.Flags, Is.EqualTo(1));
            AssertRejected(zipZap);
            Assert.That(_lesson.Target, Is.Null);
            Assert.That(_lesson.Completed, Is.False);
            AssertStep(TutorialFocus.FreePlay, 10);

            AssertRejected(Open(new Position(4, 10)));
            var last = Open(new Position(lastX, lastY));
            var finish = _lesson.Apply(last);
            Assert.That(finish.Grant, Is.Null);
            Assert.That(finish.Opened.Single().Position, Is.EqualTo(last.Position));
            Assert.That(_lesson.Completed, Is.True);
            AssertStep(TutorialFocus.Complete, 10);
            AssertRejected(last);
        }

        [Test]
        public void MistakesAndRepeatedInput_KeepTheClueAndAllowRetry()
        {
            var initial = _lesson.Hint;
            AssertRejected(Flag(TutorialOptions.Mine));
            Assert.That(_lesson.Hint, Is.Not.EqualTo(initial));
            InspectResources(_lesson);
            var first = Open(TutorialOptions.Opening);
            var opening = _lesson.Apply(first);
            AssertRejected(first);
            Assert.That(_lesson.Inspect(TutorialFocus.Clue), Is.True);
            AssertRejected(Open(TutorialOptions.Mine));
            AssertRejected(Flag(new Position(3, 8)));
            Assert.That(_lesson.Flags, Is.Zero);
            Assert.That(_lesson.Target, Is.EqualTo(TutorialOptions.MineClue));

            var flag = Flag(TutorialOptions.Mine);
            Assert.That(_lesson.Apply(flag).Accepted, Is.True);
            AssertRejected(flag);
            AssertRejected(new SharedGameAction.RemoveFlag { Position = TutorialOptions.Mine });
            AssertRejected(Open(TutorialOptions.Bloodhound));
            AssertGrant(_lesson.Apply(Open(new Position(3, 8))).Grant, CardType.Bloodhound);

            var replay = new TutorialScenario(_player, new CardConfigOptions());
            Assert.That(replay.Flags, Is.Zero);
            Assert.That(replay.Hint, Is.EqualTo(initial));
            InspectResources(replay);
            Assert.That(replay.Apply(first).Opened, Is.EquivalentTo(opening.Opened));
        }

        [Test]
        public void CancelledDropOrWrongCard_LeavesTheSameCardPlayable()
        {
            InspectResources(_lesson);
            _lesson.Apply(Open(TutorialOptions.Opening));
            Assert.That(_lesson.Inspect(TutorialFocus.Clue), Is.True);
            _lesson.Apply(Flag(TutorialOptions.Mine));
            var card = _lesson.Apply(Open(new Position(3, 8))).Grant;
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

            var next = _lesson.Apply(Play(card, TutorialOptions.Bloodhound)).Grant;
            AssertGrant(next, CardType.ZipZap);
            AssertRejected(Play(next, CardDropResult.Failed.Position.ToPosition()));
            Assert.That(_lesson.Apply(Play(next, TutorialOptions.ZipZap)).Accepted, Is.True);
        }

        private static void InspectResources(TutorialScenario scenario)
        {
            Assert.That(scenario.Inspect(TutorialFocus.Board), Is.True);
            Assert.That(scenario.Inspect(TutorialFocus.Mana), Is.True);
            Assert.That(scenario.Inspect(TutorialFocus.Turns), Is.True);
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
        }

        private void AssertGrant(PlayerSnapshotRecord.CardAdd grant, CardType type)
        {
            Assert.That(grant.PlayerId, Is.EqualTo(_player));
            Assert.That(grant.CardId, Is.Not.EqualTo(Guid.Empty));
            Assert.That(grant.Type, Is.EqualTo(type));
            Assert.That(grant.IsStash, Is.False);
        }

        private static SharedGameAction.Open Open(Position position) => new() { Position = position };

        private static SharedGameAction.SetFlag Flag(Position position) => new() { Position = position };

        private static SharedGameAction.CardUse Play(PlayerSnapshotRecord.CardAdd card, Position position)
        {
            return new SharedGameAction.CardUse
            {
                CardId = card.CardId,
                Payload = card.Type == CardType.Bloodhound
                    ? new CardUsePayload.Bloodhound { Type = card.Type, Position = position }
                    : new CardUsePayload.ZipZap { CardId = card.CardId, Type = card.Type, Position = position }
            };
        }
    }
}
