using System.Collections.Generic;
using Shared;

namespace GamePlay.Cards
{
    // CardAdd is also used for opening hands and turn draws. Keep the actual records of a play
    // until the snapshot queue reaches them, even if the next play arrives during the first.
    public sealed class CardActionDraws
    {
        private readonly HashSet<PlayerSnapshotRecord.CardAdd> _draws = new();
        private readonly HashSet<PlayerSnapshotRecord.CardAdd> _graveDraws = new();

        public void Observe(SharedMoveSnapshot snapshot)
        {
            foreach (var record in snapshot.Records)
            {
                if (record is PlayerSnapshotRecord.CardUse use)
                {
                    RememberDraws(snapshot, IsGravedigger(use.Data));
                    return;
                }
            }
        }

        public bool Take(PlayerSnapshotRecord.CardAdd record)
        {
            return Take(record, out _);
        }

        public bool Take(PlayerSnapshotRecord.CardAdd record, out bool fromGrave)
        {
            fromGrave = _graveDraws.Remove(record);
            return _draws.Remove(record);
        }

        private void RememberDraws(SharedMoveSnapshot snapshot, bool fromGrave)
        {
            // MirrorMatch can place the copied action's draws before its own CardUse.
            foreach (var record in snapshot.Records)
            {
                if (record is PlayerSnapshotRecord.CardAdd { IsStash: false } draw)
                {
                    _draws.Add(draw);

                    if (fromGrave == true)
                        _graveDraws.Add(draw);
                }
            }
        }

        private static bool IsGravedigger(ICardActionData data)
        {
            if (data is CardActionSnapshot.Gravedigger)
                return true;

            if (data is CardActionSnapshot.MirrorMatch mirror && mirror.CopiedAction != null)
                return IsGravedigger(mirror.CopiedAction);

            return false;
        }
    }
}
