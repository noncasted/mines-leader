using System;
using GamePlay.Loop;
using GamePlay.Services;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    public interface ICardResourceFloatingText
    {
        float StepDelay { get; }

        void Show(Guid player, Sprite icon, int amount, float delay = 0f, bool? beneficial = null, Vector2? origin = null);
        void Show(Guid player, Sprite icon, string text, bool beneficial, Vector2? origin = null);
        void ShowHandChange(Vector2 position, bool isLocal, bool added);
    }

    public class CardResourceFloatingText : ICardResourceFloatingText
    {
        public CardResourceFloatingText(IGameFloatingText floatingText, IGameContext context)
        {
            _floatingText = floatingText;
            _context = context;
        }

        private readonly IGameFloatingText _floatingText;
        private readonly IGameContext _context;

        public float StepDelay => 0.25f;

        public void Show(Guid player, Sprite icon, int amount, float delay = 0f, bool? beneficial = null, Vector2? origin = null)
        {
            var text = amount > 0 ? $"+{amount}" : amount.ToString();
            Label(player, icon, text, beneficial ?? amount > 0, origin, delay / StepDelay).WithDelay(delay).RunDetached();
        }

        public void Show(Guid player, Sprite icon, string text, bool beneficial, Vector2? origin = null)
        {
            Label(player, icon, text, beneficial, origin).RunDetached();
        }

        public void ShowHandChange(Vector2 position, bool isLocal, bool added)
        {
            // The hand is at the screen edge. Drift into the play area and never use a hidden card's face.
            var direction = isLocal ? Vector2.up : Vector2.down;
            _floatingText.Create(position + direction * 1.75f)
                         .WithText(added ? "+1" : "-1", CueColor(added))
                         .WithScale(0.95f)
                         .WithTime(0.85f)
                         .WithDistance(1f)
                         .WithDirection(direction)
                         .RunDetached();
        }

        private static Color CueColor(bool beneficial)
        {
            return beneficial ? Colors.GameEnd.Win : Colors.Game.TextActive;
        }

        private GameFloatingTextBuilder Label(Guid player, Sprite icon, string text, bool beneficial, Vector2? origin, float slot = 0f)
        {
            var isOwned = player == _context.Self.Id;
            var direction = isOwned ? Vector2.right : Vector2.left;
            // The HUD runs just outside the bottom of the local board and the top of the opponent board.
            // Use the nearest row as a reference and reserve a separate slot for each line of a multi-resource play.
            var board = _context.GetPlayer(player).Board;
            var size = board.ConstructionDataData.Size;
            var row = isOwned ? 0 : size.y - 1;
            var edge = board.Cells[new Vector2Int(size.x / 2, row)].WorldPosition;
            var position = edge + Vector2.up * (isOwned ? -1.35f : 1.9f);
            position.x = origin?.x ?? position.x;
            position += direction * (slot * 3f);

            return _floatingText.Create(position)
                                .WithText(text, CueColor(beneficial))
                                .WithIcon(icon, 0.8f)
                                .WithScale(1.15f)
                                .WithTime(1.1f)
                                .WithDistance(1f)
                                .WithDirection(direction);
        }
    }
}
