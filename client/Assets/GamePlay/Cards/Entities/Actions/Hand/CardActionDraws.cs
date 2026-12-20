using System.Collections.Generic;
using Shared;

namespace GamePlay.Cards
{
    // CardAdd is also used for opening hands and turn draws. Keep the actual records of a play
    // until the snapshot queue reaches them, even if the next play arrives during the first.
    public sealed class CardActionDraws
    {
        private readonly HashSet<PlayerSnapshotRecord.CardAdd> _draws = new();

        public void Observe(SharedMoveSnapshot snapshot)
        {
            foreach (var record in snapshot.Records)
            {
                if (record is PlayerSnapshotRecord.CardUse)
                {
                    RememberDraws(snapshot);
                    return;
                }
            }
        }

        public bool Take(PlayerSnapshotRecord.CardAdd record)
        {
            return _draws.Remove(record);
        }

        private void RememberDraws(SharedMoveSnapshot snapshot)
        {
            // MirrorMatch can place the copied action's draws before its own CardUse.
            foreach (var record in snapshot.Records)
            {
                if (record is PlayerSnapshotRecord.CardAdd { IsStash: false } draw)
                    _draws.Add(draw);
            }
        }
    }
}
