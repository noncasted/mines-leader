using Cysharp.Threading.Tasks;
using GamePlay.Services;
using GamePlay.UI;
using Internal;

namespace GamePlay.Cards
{
    public static class CardDropImpact
    {
        public static void Play(
            IReadOnlyLifetime cardLifetime,
            IGameCamera camera,
            ICardVfxFactory vfxFactory,
            CardDropSlot slot,
            ICardDropOptions options)
        {
            if (options.ShakeTime > 0f && options.ShakeIntensity > 0f)
                camera.Shake(options.ShakeTime, options.ShakeIntensity);

            PlayDust(cardLifetime, vfxFactory, slot, options).NoAwait();
        }

        private static async UniTask PlayDust(
            IReadOnlyLifetime cardLifetime,
            ICardVfxFactory vfxFactory,
            CardDropSlot slot,
            ICardDropOptions options)
        {
            var dustLifetime = cardLifetime.Child();

            try
            {
                var dust = vfxFactory.Create(dustLifetime, options.SlamDustPrefab, slot.Position);
                await dust.Play(dustLifetime, slot.Position, CardSorting.OverlayLayer, slot.SortingOrder - 1);
            }
            finally
            {
                dustLifetime.Terminate();
            }
        }
    }
}
