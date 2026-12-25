using UnityEngine;

namespace Global.Background
{
    public readonly struct BackgroundPulse
    {
        public BackgroundPulse(Vector2 originUv, Color color, float radius, float duration)
        {
            OriginUv = originUv;
            Color = color;
            Radius = radius;
            Duration = duration;
        }

        public readonly Vector2 OriginUv;
        public readonly Color Color;
        public readonly float Radius;
        public readonly float Duration;
    }
}
