using System;
using System.Collections;
using System.Reflection;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using Internal;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEngine.TestTools;
using Object = UnityEngine.Object;

namespace GamePlay.Tests;

public class GameRandomTests
{
    private Lifetime _lifetime;
    private GameRandom _random;
    private SpriteRenderer _renderer;
    private UpdaterProxy _clock;

    [UnitySetUp]
    public IEnumerator SetUp()
    {
        yield return LoadPrefab().ToCoroutine();
    }

    private async UniTask LoadPrefab()
    {
        _lifetime = new Lifetime();
        var loader = await ContentEntryPoint.RegisterMain(_lifetime, new ContentOptions("Main"));

        // EditMode has no root scope. Bind the real catalogue as AddContent does, for this test only.
        var bind = typeof(CatalogContent).GetMethod("Bind", BindingFlags.Static | BindingFlags.NonPublic);
        await (UniTask)bind.Invoke(null, new object[] { _lifetime, loader, loader.RootAssets<ContentRoot>() });
        _lifetime.Listen(Sprites.GameField.Release);
        await Sprites.GameField.Retain();

        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/GamePlay/Assets/Prefabs/Random.prefab");
        _random = Object.Instantiate(prefab).GetComponent<GameRandom>();
        _lifetime.Listen(() => Object.DestroyImmediate(_random.gameObject));
        _clock = new UpdaterProxy(null);
        _random.Construct(_clock);
        _random.ResetViews();
        using var serialized = new SerializedObject(_random);
        _renderer = (SpriteRenderer)serialized.FindProperty("_renderer").objectReferenceValue;
    }

    [TearDown]
    public void TearDown()
    {
        _lifetime.Terminate();
    }

    [TestCase(true)]
    [TestCase(false)]
    public void Coin_BothSidesInSequence_HoldsConfirmedFace(bool owned)
    {
        var heads = _random.PlayCoinFlip(_lifetime, true, owned);
        _clock.OnUpdate(1.25f);
        CheckResult(heads, owned, "Coin_Flip", 15);

        var tails = _random.PlayCoinFlip(_lifetime, false, owned);
        _clock.OnUpdate(1.25f);
        CheckResult(tails, owned, "Coin_Flip", 16);
    }

    [TestCase(true)]
    [TestCase(false)]
    public void Die_EveryResult_BouncesAndHoldsConfirmedFace(bool owned)
    {
        for (var result = 1; result <= 7; result++)
        {
            var roll = _random.PlayDiceRoll(_lifetime, result, owned);
            _clock.OnUpdate(0.91f);
            var landing = _random.GetLandingPosition(owned);
            Assert.That((Vector2)_renderer.transform.position, Is.EqualTo(landing));
            var face = _renderer.sprite;

            _clock.OnUpdate(0.15f);
            Assert.That(_renderer.transform.position.y, Is.GreaterThan(landing.y));
            Assert.That(_renderer.sprite, Is.SameAs(face));

            _clock.OnUpdate(0.17f);
            Assert.That(_renderer.sprite, Is.SameAs(face));
            CheckResult(roll, owned, "Dice_Roll", 13 + result);
        }
    }

    [TestCase(false)]
    [TestCase(true)]
    public void CallerEnds_DuringFlightOrHold_ClearsAndRestarts(bool duringHold)
    {
        var caller = _lifetime.Child();
        var roll = _random.PlayDiceRoll(caller, 7, true);
        _clock.OnUpdate(0.2f);

        if (duringHold)
        {
            _clock.OnUpdate(0.75f);
            _clock.OnUpdate(0.35f);
            _clock.OnUpdate(0.1f);
            Assert.That(_renderer.sprite.name, Is.EqualTo("Frame_20"));
        }

        Assert.That(_renderer.gameObject.activeSelf, Is.True);
        caller.Terminate();
        CheckCanceled(roll);

        var next = _random.PlayCoinFlip(_lifetime, false, false);
        _clock.OnUpdate(1.25f);
        CheckResult(next, false, "Coin_Flip", 16);
    }

    [Test]
    public void ObjectLifetimeEnds_DuringHold_CancelsThrow()
    {
        var coin = _random.PlayCoinFlip(_lifetime, true, true);
        _clock.OnUpdate(1.25f);
        ((ILifetime)_random.GetObjectLifetime()).Terminate();
        CheckCanceled(coin);
    }

    [Test]
    public void ResetDuringHold_ClearsBeforeNextThrow()
    {
        var coin = _random.PlayCoinFlip(_lifetime, true, false);
        _clock.OnUpdate(1.25f);
        _random.ResetViews();
        CheckCanceled(coin);

        var next = _random.PlayDiceRoll(_lifetime, 1, true);
        _clock.OnUpdate(0.95f);
        _clock.OnUpdate(0.35f);
        CheckResult(next, true, "Dice_Roll", 14);
    }

    private void CheckResult(UniTask<Vector2> task, bool owned, string art, int frame)
    {
        var landing = _random.GetLandingPosition(owned);
        Assert.That(owned ? landing.x : -landing.x, Is.GreaterThan(0f));
        Assert.That(_renderer.gameObject.activeInHierarchy, Is.True);
        Assert.That(_renderer.flipX, Is.False);
        Assert.That(_renderer.flipY, Is.False);
        Assert.That(_renderer.sprite.name, Does.EndWith($"Frame_{frame}"));
        Assert.That(AssetDatabase.GetAssetPath(_renderer.sprite), Is.EqualTo($"Assets/Art/Game/Field/Game_Action_{art}.aseprite"));
        Assert.That((Vector2)_renderer.transform.position, Is.EqualTo(landing));

        var face = _renderer.sprite;
        _clock.OnUpdate(0.4f);
        Assert.That(task.Status, Is.EqualTo(UniTaskStatus.Pending));
        Assert.That(_renderer.sprite, Is.SameAs(face));
        Assert.That(_renderer.gameObject.activeSelf, Is.True);
        Assert.That((Vector2)_renderer.transform.position, Is.EqualTo(landing));

        _clock.OnUpdate(0.3f);
        _clock.OnUpdate(0.02f);
        Assert.That(task.Status, Is.EqualTo(UniTaskStatus.Succeeded));
        Assert.That(task.GetAwaiter().GetResult(), Is.EqualTo(landing));
        CheckHidden();
    }

    private void CheckCanceled(UniTask<Vector2> task)
    {
        Assert.That(task.Status, Is.EqualTo(UniTaskStatus.Canceled));
        Assert.Catch<OperationCanceledException>(() => task.GetAwaiter().GetResult());
        CheckHidden();
    }

    private void CheckHidden()
    {
        Assert.That(_renderer.gameObject.activeSelf, Is.False);
        Assert.That(_renderer.sprite, Is.Null);
    }
}
