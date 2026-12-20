using System;
using System.Linq;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using GamePlay.Loop;
using Global.Audio;
using Internal;
using Shared;

namespace GamePlay.Services
{
    public class CardRemoveSnapshotHandler : ISnapshotHandler<PlayerSnapshotRecord.CardRemove>
    {
        public CardRemoveSnapshotHandler(IGameContext gameContext, IAudioPlayer audioPlayer, ICardResourceFloatingText floatingText)
        {
            _gameContext = gameContext;
            _audioPlayer = audioPlayer;
            _floatingText = floatingText;
        }

        private readonly IGameContext _gameContext;
        private readonly IAudioPlayer _audioPlayer;
        private readonly ICardResourceFloatingText _floatingText;

        public async UniTask Handle(PlayerSnapshotRecord.CardRemove record)
        {
            var player = _gameContext.GetPlayer(record.PlayerId);
            var card = player.Hand.Entries.FirstOrDefault(c => c.Id == record.CardId);

            if (card == null)
            {
                // A played card leaves the hand with its CardUse record and stays on the table until CardsStashed:
                // the CardRemove the server sends after the use has nothing to do. Any other missing card is a
                // broken sync.
                if (player.Table.Entries.Any(c => c.Id == record.CardId) == false)
                {
                    throw new InvalidOperationException(
                        $"Card {record.CardId} of player {record.PlayerId} is neither in the hand nor on the table");
                }

                return;
            }

            if (record.IsStash == false)
            {
                await card.Destroy();
                return;
            }

            // The card is discarded from hand: it leaves the layout right away and
            // flies off the screen into the stash before being destroyed.
            _floatingText.ShowHandChange(card.Transform.Position, player == _gameContext.Self, added: false);
            card.Hand.Remove(card);
            StashThenDestroy(card).NoAwait();
            _audioPlayer.PlaySound(GamePlayAudio.GameCardStash);
        }

        private async UniTask StashThenDestroy(ICard card)
        {
            // The flight is canceled with the card lifetime (the match is torn down): nothing is left to destroy then.
            await card.Stash.Enter(card.Lifetime).SuppressCancellationThrow();

            if (card.Lifetime.IsTerminated == false)
                await card.Destroy();
        }
    }
}
