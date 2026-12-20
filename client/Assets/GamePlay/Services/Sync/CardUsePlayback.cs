using System;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Services
{
    public static class CardUsePlayback
    {
        public static async UniTask Play(
            IReadOnlyLifetime lifetime,
            PlayerSnapshotRecord.CardUse record,
            ICard card,
            ICardTable table,
            ICardActionSyncDispatcher actionSync)
        {
            Vector2? dropPosition = record.HasDropPosition
                ? new Vector2(record.DropX, record.DropY)
                : null;

            // A new card state can interrupt the flight. Only the match ending cancels the confirmed action.
            await Drop(card, dropPosition).SuppressCancellationThrow();
            lifetime.Token.ThrowIfCancellationRequested();

            await actionSync.Dispatch(lifetime, record.Data);
            lifetime.Token.ThrowIfCancellationRequested();

            // CardsStashed drives the flight from the table to the stash.
            table.Add(card);
            card.Dropped.Enter(card.Lifetime).NoAwait();
        }

        private static UniTask Drop(ICard card, Vector2? position)
        {
            switch (card)
            {
                case IRemoteCard remote:
                    remote.Reveal();
                    return remote.Drop.Enter(position);
                case ILocalCard local:
                    return local.Drop.Enter(position);
                default:
                    throw new InvalidOperationException($"Unknown card implementation {card.GetType().Name}");
            }
        }
    }
}
