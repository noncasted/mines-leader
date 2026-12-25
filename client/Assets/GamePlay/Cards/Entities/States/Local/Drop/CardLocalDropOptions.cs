using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardLocalDropOptions : EnvAsset, ICardDropOptions
    {
        [SerializeField] private float _time = 0.62f;
        [SerializeField] private float _anticipationEnd = 0.12f;
        [SerializeField] private float _arcEnd = 0.56f;
        [SerializeField] private float _slamEnd = 0.68f;
        [SerializeField] private float _settleEnd = 0.86f;
        [SerializeField] private float _anticipationOffset = 0.42f;
        [SerializeField] private float _anticipationAngle = -7f;
        [SerializeField] private float _liftHeight = 1.15f;
        [SerializeField] private float _arcSideOffset = 1.6f;
        [SerializeField] private float _peakScale = 1.3f;
        [SerializeField] private float _bankAngle = 10f;
        [SerializeField] private Vector2 _landAngleRange = new(-3f, -1f);
        [SerializeField] private Vector2 _squashScale = new(1.14f, 0.90f);
        [SerializeField] private Vector2 _restShadowOffset = new(0.17f, -0.25f);
        [SerializeField] private Vector2 _peakShadowOffset = new(0.92f, -1.60f);
        [SerializeField] private float _shakeTime = 0.09f;
        [SerializeField] private float _shakeIntensity = 0.11f;
        [SerializeField] private Color _impactFlashColor = new(235f / 255f, 237f / 255f, 233f / 255f, 1f);
        [SerializeField] private CardSlamDustView _slamDustPrefab;

        public float Time => _time;
        public float AnticipationEnd => _anticipationEnd;
        public float ArcEnd => _arcEnd;
        public float SlamEnd => _slamEnd;
        public float SettleEnd => _settleEnd;
        public float AnticipationOffset => _anticipationOffset;
        public float AnticipationAngle => _anticipationAngle;
        public float LiftHeight => _liftHeight;
        public float ArcSideOffset => _arcSideOffset;
        public float PeakScale => _peakScale;
        public float BankAngle => _bankAngle;
        public Vector2 LandAngleRange => _landAngleRange;
        public Vector2 SquashScale => _squashScale;
        public Vector2 RestShadowOffset => _restShadowOffset;
        public Vector2 PeakShadowOffset => _peakShadowOffset;
        public float ShakeTime => _shakeTime;
        public float ShakeIntensity => _shakeIntensity;
        public Color ImpactFlashColor => _impactFlashColor;
        public CardSlamDustView SlamDustPrefab => _slamDustPrefab;
    }
}
