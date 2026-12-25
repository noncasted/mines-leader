using System;
using System.Collections.Generic;
using Internal;
using UnityEngine;
using UnityEngine.UI;

namespace Global.Background
{
    public interface IInteractiveBackgroundDriver
    {
        Material Material { get; }
        float Phase { get; }
        float SecondaryPhase { get; }
        IReadOnlyList<BackgroundPulseState> Pulses { get; }

        void Setup(
            IReadOnlyLifetime lifetime,
            IReadOnlyList<Image> targets,
            int requiredPropertyId,
            Action<float> onTick);

        void SetPhaseSpeeds(float primarySpeed, float secondarySpeed);
        void TriggerPulse(in BackgroundPulse pulse);
        void Tick(float delta);
    }
}
