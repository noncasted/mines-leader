using System;
using GamePlay.Boards;
using UnityEngine;

namespace GamePlay.Background
{
    public static class GameBackgroundPalette
    {
        public const float ActiveIntensity = 1.0f;
        public const float InactiveIntensity = 0.62f;
        public const float NeutralIntensity = 0.92f;

        public const float ActiveWaveSpeed = 1.32f;
        public const float InactiveWaveSpeed = 0.72f;
        public const float NeutralWaveSpeed = 1.05f;

        public const float TurnLerpSpeed = 5.0f;
        public const float DamageDuration = 0.60f;
        public const float ExplosionDuration = 0.68f;
        public const float ExplosionRadius = 1.10f;

        public static readonly Color MineExplosionColor = Hex(0xcf573c);
        public static readonly Color ZipZapExplosionColor = Hex(0x73bed3);

        public static Color ExplosionColor(CellExplosionType type)
        {
            return type switch
            {
                CellExplosionType.Mine => MineExplosionColor,
                CellExplosionType.ZipZap => ZipZapExplosionColor,
                _ => throw new ArgumentOutOfRangeException(nameof(type), type, "Unsupported cell explosion type")
            };
        }

        private static Color Hex(uint rgb)
        {
            var r = ((rgb >> 16) & 0xff) / 255f;
            var g = ((rgb >> 8) & 0xff) / 255f;
            var b = (rgb & 0xff) / 255f;
            return new Color(r, g, b, 1f);
        }
    }
}
