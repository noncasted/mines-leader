using System;
using System.Collections.Generic;
using Internal;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace Global.Background
{
    public sealed class InteractiveBackgroundDriver : IInteractiveBackgroundDriver
    {
        public InteractiveBackgroundDriver(IUpdater updater)
        {
            _updater = updater;

            for (var i = 0; i < MaxPulses; i++)
                _pulses[i] = new BackgroundPulseState();
        }

        public const int MaxPulses = 4;

        private readonly IUpdater _updater;
        private readonly BackgroundPulseState[] _pulses = new BackgroundPulseState[MaxPulses];

        private Material _material;
        private Action<float> _onTick;
        private float _primarySpeed = 1f;
        private float _secondarySpeed = 1f;
        private float _phase;
        private float _secondaryPhase;

        public Material Material => _material;
        public float Phase => _phase;
        public float SecondaryPhase => _secondaryPhase;
        public IReadOnlyList<BackgroundPulseState> Pulses => _pulses;

        public void Setup(
            IReadOnlyLifetime lifetime,
            IReadOnlyList<Image> targets,
            int requiredPropertyId,
            Action<float> onTick)
        {
            if (targets == null || targets.Count == 0)
                throw new InvalidOperationException("InteractiveBackgroundDriver requires at least one target Image");

            var template = targets[0].material;

            if (template == null || template.HasProperty(requiredPropertyId) == false)
                throw new InvalidOperationException("Background Image is missing the required interactive shader material");

            _material = new Material(template);
            _onTick = onTick;

            for (var i = 0; i < targets.Count; i++)
                targets[i].material = _material;

            lifetime.Listen(() => {
                if (_material == null)
                    return;

                if (Application.isPlaying == true)
                    Object.Destroy(_material);
                else
                    Object.DestroyImmediate(_material);
            });

            _updater.RunUpdateAction(lifetime, Tick).NoAwait();
        }

        public void SetPhaseSpeeds(float primarySpeed, float secondarySpeed)
        {
            _primarySpeed = primarySpeed;
            _secondarySpeed = secondarySpeed;
        }

        public void TriggerPulse(in BackgroundPulse pulse)
        {
            var slot = SelectSlot();
            slot.Start(pulse);
        }

        public void Tick(float delta)
        {
            _phase += delta * _primarySpeed;
            _secondaryPhase += delta * _secondarySpeed;

            for (var i = 0; i < _pulses.Length; i++)
                _pulses[i].Tick(delta);

            _onTick?.Invoke(delta);
        }

        private BackgroundPulseState SelectSlot()
        {
            var oldest = _pulses[0];

            for (var i = 0; i < _pulses.Length; i++)
            {
                if (_pulses[i].IsActive == false)
                    return _pulses[i];

                if (_pulses[i].Progress > oldest.Progress)
                    oldest = _pulses[i];
            }

            return oldest;
        }
    }
}
