using System;
using GamePlay.Boards;
using Global.Background;
using Internal;
using UnityEngine;
using UnityEngine.UI;

namespace GamePlay.Background
{
    public class GameBackground : IGameBackground, IScopeSetup
    {
        public GameBackground(IGameFieldBackgroundView view, IUpdater updater)
        {
            _view = view;
            _driver = new InteractiveBackgroundDriver(updater);
        }

        private static readonly int UseExternalPhaseId = Shader.PropertyToID("_UseExternalPhase");
        private static readonly int LeftPhaseId = Shader.PropertyToID("_LeftPhase");
        private static readonly int RightPhaseId = Shader.PropertyToID("_RightPhase");
        private static readonly int LeftIntensityId = Shader.PropertyToID("_LeftIntensity");
        private static readonly int RightIntensityId = Shader.PropertyToID("_RightIntensity");
        private static readonly int LeftDamagePulseId = Shader.PropertyToID("_LeftDamagePulse");
        private static readonly int RightDamagePulseId = Shader.PropertyToID("_RightDamagePulse");

        private static readonly int[] ExplosionIds =
        {
            Shader.PropertyToID("_Explosion0"),
            Shader.PropertyToID("_Explosion1"),
            Shader.PropertyToID("_Explosion2"),
            Shader.PropertyToID("_Explosion3")
        };

        private static readonly int[] ExplosionColorIds =
        {
            Shader.PropertyToID("_ExplosionColor0"),
            Shader.PropertyToID("_ExplosionColor1"),
            Shader.PropertyToID("_ExplosionColor2"),
            Shader.PropertyToID("_ExplosionColor3")
        };

        private readonly IGameFieldBackgroundView _view;
        private readonly InteractiveBackgroundDriver _driver;

        private float _leftIntensity = GameBackgroundPalette.NeutralIntensity;
        private float _rightIntensity = GameBackgroundPalette.NeutralIntensity;
        private float _targetLeftIntensity = GameBackgroundPalette.NeutralIntensity;
        private float _targetRightIntensity = GameBackgroundPalette.NeutralIntensity;
        private float _targetLeftSpeed = GameBackgroundPalette.NeutralWaveSpeed;
        private float _targetRightSpeed = GameBackgroundPalette.NeutralWaveSpeed;

        private float _leftDamageElapsed = -1f;
        private float _rightDamageElapsed = -1f;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            var images = new Image[] { _view.Left, _view.Right };
            _driver.Setup(lifetime, images, LeftIntensityId, OnTick);
            _driver.SetPhaseSpeeds(_targetLeftSpeed, _targetRightSpeed);
            _driver.Material.SetFloat(UseExternalPhaseId, 1f);
            ApplyStaticState();
        }

        public void SetActiveTurn(GameBackgroundSide side)
        {
            switch (side)
            {
                case GameBackgroundSide.None:
                    _targetLeftIntensity = GameBackgroundPalette.NeutralIntensity;
                    _targetRightIntensity = GameBackgroundPalette.NeutralIntensity;
                    _targetLeftSpeed = GameBackgroundPalette.NeutralWaveSpeed;
                    _targetRightSpeed = GameBackgroundPalette.NeutralWaveSpeed;
                    break;
                case GameBackgroundSide.Opponent:
                    _targetLeftIntensity = GameBackgroundPalette.ActiveIntensity;
                    _targetRightIntensity = GameBackgroundPalette.InactiveIntensity;
                    _targetLeftSpeed = GameBackgroundPalette.ActiveWaveSpeed;
                    _targetRightSpeed = GameBackgroundPalette.InactiveWaveSpeed;
                    break;
                case GameBackgroundSide.Self:
                    _targetLeftIntensity = GameBackgroundPalette.InactiveIntensity;
                    _targetRightIntensity = GameBackgroundPalette.ActiveIntensity;
                    _targetLeftSpeed = GameBackgroundPalette.InactiveWaveSpeed;
                    _targetRightSpeed = GameBackgroundPalette.ActiveWaveSpeed;
                    break;
                default:
                    throw new ArgumentOutOfRangeException(nameof(side), side, "Unsupported background side");
            }
        }

        public void TriggerDamage(GameBackgroundSide side)
        {
            switch (side)
            {
                case GameBackgroundSide.Opponent:
                    _leftDamageElapsed = 0f;
                    break;
                case GameBackgroundSide.Self:
                    _rightDamageElapsed = 0f;
                    break;
                default:
                    throw new ArgumentOutOfRangeException(nameof(side), side, "Damage pulse requires Opponent or Self side");
            }
        }

        public void TriggerExplosion(GameBackgroundSide side, Vector2 screenUv, CellExplosionType type)
        {
            var clampedUv = new Vector2(Mathf.Clamp01(screenUv.x), Mathf.Clamp01(screenUv.y));
            var color = GameBackgroundPalette.ExplosionColor(type);

            _driver.TriggerPulse(new BackgroundPulse
            {
                OriginUv = clampedUv,
                Color = color,
                Radius = GameBackgroundPalette.ExplosionRadius,
                Duration = GameBackgroundPalette.ExplosionDuration
            });
        }

        private void OnTick(float delta)
        {
            var lerp = 1f - Mathf.Exp(-GameBackgroundPalette.TurnLerpSpeed * delta);
            _leftIntensity = Mathf.Lerp(_leftIntensity, _targetLeftIntensity, lerp);
            _rightIntensity = Mathf.Lerp(_rightIntensity, _targetRightIntensity, lerp);

            _driver.SetPhaseSpeeds(_targetLeftSpeed, _targetRightSpeed);

            var leftDamage = AdvanceDamage(ref _leftDamageElapsed, delta);
            var rightDamage = AdvanceDamage(ref _rightDamageElapsed, delta);

            var material = _driver.Material;
            material.SetFloat(LeftPhaseId, _driver.Phase);
            material.SetFloat(RightPhaseId, _driver.SecondaryPhase);
            material.SetFloat(LeftIntensityId, _leftIntensity);
            material.SetFloat(RightIntensityId, _rightIntensity);
            material.SetFloat(LeftDamagePulseId, leftDamage);
            material.SetFloat(RightDamagePulseId, rightDamage);

            var pulses = _driver.Pulses;

            for (var i = 0; i < pulses.Count; i++)
            {
                var pulse = pulses[i];
                material.SetVector(ExplosionIds[i], pulse.ToShaderVector());
                material.SetColor(ExplosionColorIds[i], pulse.Color);
            }
        }

        private void ApplyStaticState()
        {
            var material = _driver.Material;
            material.SetFloat(LeftIntensityId, _leftIntensity);
            material.SetFloat(RightIntensityId, _rightIntensity);
            material.SetFloat(LeftDamagePulseId, 0f);
            material.SetFloat(RightDamagePulseId, 0f);
        }

        private static float AdvanceDamage(ref float elapsed, float delta)
        {
            if (elapsed < 0f)
                return 0f;

            elapsed += delta;

            if (elapsed >= GameBackgroundPalette.DamageDuration)
            {
                elapsed = -1f;
                return 0f;
            }

            return Mathf.Clamp01(elapsed / GameBackgroundPalette.DamageDuration);
        }
    }
}
