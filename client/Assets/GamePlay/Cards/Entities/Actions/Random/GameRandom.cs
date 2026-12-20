using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards;

public interface IGameRandom
{
    void ResetViews();

    // Cards without a throw use the same point for their effect.
    Vector2 GetLandingPosition(bool isOwned);

    UniTask<Vector2> PlayCoinFlip(IReadOnlyLifetime lifetime, bool isHeads, bool isOwned);
    UniTask<Vector2> PlayDiceRoll(IReadOnlyLifetime lifetime, int result, bool isOwned);
}

[DisallowMultipleComponent]
public class GameRandom : MonoBehaviour, IGameRandom, ISceneService
{
    private const float ResultHold = 0.6f;

    [SerializeField] private Path _ownPath;
    [SerializeField] private Path _opponentPath;
    [SerializeField] private SpriteRenderer _renderer;

    private ILifetime _throwLifetime = new TerminatedLifetime();
    private IUpdater _updater;

    [Inject]
    public void Construct(IUpdater updater)
    {
        _updater = updater;
    }

    public void Create(IScopeBuilder builder)
    {
        builder.RegisterComponent(this)
               .As<IGameRandom>();

        ResetViews();
    }

    public void ResetViews()
    {
        _throwLifetime.Terminate();
        Hide();
    }

    public Vector2 GetLandingPosition(bool isOwned)
    {
        return GetPath(isOwned).To.position;
    }

    public UniTask<Vector2> PlayCoinFlip(IReadOnlyLifetime lifetime, bool isHeads, bool isOwned)
    {
        const int spinFrames = 15;
        var animation = Sprites.GameField.GameActionCoinFlip;
        var side = animation.Sprites[isHeads ? spinFrames : spinFrames + 1];

        return Play(lifetime, GetPath(isOwned), side, Flip);

        UniTask Flip(IReadOnlyLifetime flight, Path path)
        {
            return Fly(flight, path, animation, spinFrames, animation.Time, path.MaxHeight);
        }
    }

    public UniTask<Vector2> PlayDiceRoll(IReadOnlyLifetime lifetime, int result, bool isOwned)
    {
        const int tumbleFrames = 14;

        if (result is < 1 or > 7)
            throw new ArgumentOutOfRangeException(nameof(result), result, "No die result sprite");

        var animation = Sprites.GameField.GameActionDiceRoll;
        // Six pip faces followed by the standalone number for Chaos Scout.
        var face = animation.Sprites[tumbleFrames + result - 1];

        return Play(lifetime, GetPath(isOwned), face, Roll);

        async UniTask Roll(IReadOnlyLifetime flight, Path path)
        {
            await Fly(flight, path, animation, tumbleFrames, animation.Time * 0.75f, path.MaxHeight * 0.55f);

            var landing = path.To.position;
            Land(landing, face);
            await _updater.Progression(flight, animation.Time * 0.25f, progress => {
                var bounce = 4f * progress * (1f - progress);
                _renderer.transform.position = landing + Vector3.up * (path.MaxHeight * 0.08f * bounce);
            });
        }
    }

    private Path GetPath(bool isOwned)
    {
        return isOwned ? _ownPath : _opponentPath;
    }

    private async UniTask<Vector2> Play(
        IReadOnlyLifetime lifetime,
        Path path,
        Sprite outcome,
        Func<IReadOnlyLifetime, Path, UniTask> motion)
    {
        if (lifetime.IsTerminated)
            throw new OperationCanceledException();

        _throwLifetime.Terminate();
        var current = lifetime.Intersect(this.GetObjectLifetime());
        _throwLifetime = current;

        try
        {
            await motion(current, path);
            var landing = path.To.position;
            Land(landing, outcome);
            await _updater.RunDelay(current, ResultHold);
            return landing;
        }
        finally
        {
            current.Terminate();

            if (_throwLifetime == current)
                Hide();
        }
    }

    private UniTask Fly(
        IReadOnlyLifetime lifetime,
        Path path,
        ISpriteAnimationData animation,
        int frameCount,
        float duration,
        float height)
    {
        var start = path.From.position;
        var end = path.To.position;
        _renderer.flipX = end.x < start.x;
        Draw(0f);
        _renderer.gameObject.SetActive(true);

        return _updater.Progression(lifetime, duration, Draw);

        void Draw(float progress)
        {
            const int turns = 2;
            var frame = Mathf.FloorToInt(progress * frameCount * turns) % frameCount;
            _renderer.sprite = animation.Sprites[frame];
            var position = Vector3.Lerp(start, end, path.MoveCurve.Evaluate(progress));
            position.y += path.HeightCurve.Evaluate(progress) * height;
            _renderer.transform.position = position;
        }
    }

    private void Land(Vector3 position, Sprite outcome)
    {
        _renderer.transform.position = position;
        _renderer.flipX = false;
        _renderer.sprite = outcome;
    }

    private void Hide()
    {
        _renderer.gameObject.SetActive(false);
        _renderer.sprite = null;
        _renderer.flipX = false;
    }

    [Button]
    private void DebugDice()
    {
        PlayDiceRoll(this.GetObjectLifetime(), 3, true).NoAwait();
    }

    [Button]
    private void DebugCoin()
    {
        PlayCoinFlip(this.GetObjectLifetime(), true, false).NoAwait();
    }

    [Serializable]
    public class Path
    {
        [SerializeField] private Transform _from;
        [SerializeField] private Transform _to;
        [SerializeField][CurveRange] private AnimationCurve _moveCurve;
        [SerializeField][CurveRange] private AnimationCurve _heightCurve;
        [SerializeField] private float _maxHeight;

        public Transform From => _from;
        public Transform To => _to;
        public AnimationCurve MoveCurve => _moveCurve;
        public AnimationCurve HeightCurve => _heightCurve;
        public float MaxHeight => _maxHeight;
    }
}
