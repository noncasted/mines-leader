using UnityEngine;

namespace Global.Background
{
    public sealed class BackgroundPulseState
    {
        private Vector2 _originUv;
        private Color _color;
        private float _radius;
        private float _duration;
        private float _progress;
        private bool _isActive;

        public Vector2 OriginUv => _originUv;
        public Color Color => _color;
        public float Radius => _radius;
        public float Progress => _progress;
        public bool IsActive => _isActive;

        public void Start(in BackgroundPulse pulse)
        {
            _originUv = pulse.OriginUv;
            _color = pulse.Color;
            _radius = pulse.Radius;
            _duration = Mathf.Max(pulse.Duration, 0.01f);
            _progress = 0.001f;
            _isActive = true;
        }

        public void Tick(float delta)
        {
            if (_isActive == false)
                return;

            _progress += delta / _duration;

            if (_progress >= 1f)
            {
                _progress = 0f;
                _isActive = false;
            }
        }

        public void Reset()
        {
            _progress = 0f;
            _isActive = false;
        }

        public Vector4 ToShaderVector()
        {
            return _isActive == true
                ? new Vector4(_originUv.x, _originUv.y, _progress, _radius)
                : Vector4.zero;
        }
    }
}
