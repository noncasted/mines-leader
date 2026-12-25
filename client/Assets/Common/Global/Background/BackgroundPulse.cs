using UnityEngine;

namespace Global.Background
{
    public readonly struct BackgroundPulse
    {
        public required Vector2 OriginUv { get; init; }
        public required Color Color { get; init; }
        public required float Radius { get; init; }
        public required float Duration { get; init; }
    }
}
