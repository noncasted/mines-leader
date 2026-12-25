using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Boards.Effects;
using Internal;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace GamePlay.Tests;

public class BoardCellsMeshViewTests
{
    private sealed class MutableStateCell : IBoardCell
    {
        public MutableStateCell(Vector2Int boardPosition, ICellState initialState)
        {
            BoardPosition = boardPosition;
            _state.Set(initialState);
        }

        private readonly ViewableProperty<ICellState> _state = new(null);
        private readonly ViewableDelegate<CellExplosionType> _onExploded = new();
        private readonly CellEffectsState _effects = new();

        public Vector2Int BoardPosition { get; }
        public Vector2 WorldPosition => BoardPosition;
        public IViewableProperty<ICellState> State => _state;
        public IBoard Source => null;
        public ICellSelectionView Selection => throw new NotSupportedException();
        public ICellVisuals Visuals => throw new NotSupportedException();
        public ICellEffectsState Effects => _effects;
        public IViewableDelegate<CellExplosionType> OnExploded => _onExploded;
        public string PlayingAnimation => null;

        public void SetState(ICellState state)
        {
            _state.Set(state);
        }

        public ICellTakenState EnsureTaken() => throw new NotSupportedException();
        public ICellFreeState EnsureFree(bool animate = true) => throw new NotSupportedException();
        public UniTask Explode(CellExplosionType type) => throw new NotSupportedException();
    }

    private sealed class StubCellState : ICellState
    {
        public StubCellState(CellStatus status)
        {
            Status = status;
        }

        public CellStatus Status { get; }
    }

    private GameObject _root;
    private MeshFilter _meshFilter;
    private MeshRenderer _meshRenderer;
    private BoardCellsMeshView _view;
    private Texture2D _atlas;
    private Texture2D _otherTexture;
    private Sprite _takenSprite;
    private Sprite _freeSprite;
    private Sprite _otherSprite;
    private Lifetime _lifetime;

    [SetUp]
    public void SetUp()
    {
        _root = new GameObject("BoardCellsMeshViewTest");
        _meshFilter = _root.AddComponent<MeshFilter>();
        _meshRenderer = _root.AddComponent<MeshRenderer>();
        _view = _root.AddComponent<BoardCellsMeshView>();

        _atlas = new Texture2D(32, 16, TextureFormat.RGBA32, false);
        _otherTexture = new Texture2D(16, 16, TextureFormat.RGBA32, false);
        _takenSprite = Sprite.Create(_atlas, new Rect(0f, 0f, 16f, 16f), new Vector2(0.5f, 0.5f), 16f);
        _freeSprite = Sprite.Create(_atlas, new Rect(16f, 0f, 16f, 16f), new Vector2(0.5f, 0.5f), 16f);
        _otherSprite = Sprite.Create(_otherTexture, new Rect(0f, 0f, 16f, 16f), new Vector2(0.5f, 0.5f), 16f);

        AssignSerializedFields(_meshFilter, _meshRenderer, _takenSprite, _freeSprite);
        _lifetime = new Lifetime();
    }

    [TearDown]
    public void TearDown()
    {
        _lifetime?.Terminate();

        if (_root != null)
            Object.DestroyImmediate(_root);

        if (_takenSprite != null)
            Object.DestroyImmediate(_takenSprite);

        if (_freeSprite != null)
            Object.DestroyImmediate(_freeSprite);

        if (_otherSprite != null)
            Object.DestroyImmediate(_otherSprite);

        if (_atlas != null)
            Object.DestroyImmediate(_atlas);

        if (_otherTexture != null)
            Object.DestroyImmediate(_otherTexture);
    }

    [Test]
    public void Setup_PopulatesInitialQuadsBindsTextureAndDisarmsComponent()
    {
        var layout = new BoardConstructionData(new Vector2Int(2, 2), 1f);
        var cells = CreateCells(layout.Size, CellStatus.Taken);

        _view.Setup(_lifetime, layout, cells);

        Assert.IsFalse(_view.enabled);
        Assert.IsFalse(_view.IsDirty);
        Assert.AreEqual(4, _view.QuadCount);
        Assert.IsNotNull(_meshFilter.sharedMesh);
        Assert.AreEqual(16, _meshFilter.sharedMesh.vertexCount);

        var uvs = _meshFilter.sharedMesh.uv;
        Assert.AreEqual(new Vector2(0f, 0f), uvs[0]);
        Assert.AreEqual(new Vector2(0.5f, 1f), uvs[2]);

        var block = new MaterialPropertyBlock();
        _meshRenderer.GetPropertyBlock(block);
        Assert.AreSame(_atlas, block.GetTexture("_MainTex"));
    }

    [Test]
    public void StateChanges_CoalesceDirtyFlagUntilFlush()
    {
        var layout = new BoardConstructionData(new Vector2Int(2, 1), 1f);
        var cells = CreateCells(layout.Size, CellStatus.Taken);

        _view.Setup(_lifetime, layout, cells);

        cells[0].SetState(new StubCellState(CellStatus.Free));
        cells[1].SetState(new StubCellState(CellStatus.Free));

        Assert.IsTrue(_view.IsDirty);
        Assert.IsTrue(_view.enabled);

        // Mesh still holds the previous Taken UVs until Flush runs.
        Assert.AreEqual(new Vector2(0f, 0f), _meshFilter.sharedMesh.uv[0]);

        _view.Flush();

        Assert.IsFalse(_view.IsDirty);
        Assert.IsFalse(_view.enabled);
        Assert.AreEqual(2, _view.QuadCount);

        var uvs = _meshFilter.sharedMesh.uv;
        Assert.AreEqual(new Vector2(0.5f, 0f), uvs[0]);
        Assert.AreEqual(new Vector2(1f, 1f), uvs[2]);
        Assert.AreEqual(new Vector2(0.5f, 0f), uvs[4]);
        Assert.AreEqual(new Vector2(1f, 1f), uvs[6]);
    }

    [Test]
    public void NullCellState_SkipsQuadAndRestoresWhenStateReturns()
    {
        var layout = new BoardConstructionData(new Vector2Int(2, 1), 1f);
        var cells = CreateCells(layout.Size, CellStatus.Taken);

        _view.Setup(_lifetime, layout, cells);
        Assert.AreEqual(2, _view.QuadCount);

        cells[0].SetState(null);
        cells[1].SetState(null);
        _view.Flush();

        Assert.AreEqual(0, _view.QuadCount);
        Assert.AreEqual(0, _meshFilter.sharedMesh.vertexCount);

        cells[1].SetState(new StubCellState(CellStatus.Free));
        _view.Flush();

        Assert.AreEqual(1, _view.QuadCount);
        Assert.AreEqual(4, _meshFilter.sharedMesh.vertexCount);
        Assert.AreEqual(new Vector2(0.5f, 0f), _meshFilter.sharedMesh.uv[0]);
    }

    [Test]
    public void Setup_MismatchedSpriteTextures_Throws()
    {
        AssignSerializedFields(_meshFilter, _meshRenderer, _takenSprite, _otherSprite);
        var layout = new BoardConstructionData(new Vector2Int(1, 1), 1f);
        var cells = CreateCells(layout.Size, CellStatus.Taken);

        Assert.Throws<InvalidOperationException>(() => _view.Setup(_lifetime, layout, cells));
    }

    [Test]
    public void Setup_MissingSerializedFieldsOrArguments_Throws()
    {
        var layout = new BoardConstructionData(new Vector2Int(1, 1), 1f);
        var cells = CreateCells(layout.Size, CellStatus.Taken);

        Assert.Throws<ArgumentNullException>(() => _view.Setup(null, layout, cells));
        Assert.Throws<ArgumentNullException>(() => _view.Setup(_lifetime, null, cells));
        Assert.Throws<ArgumentNullException>(() => _view.Setup(_lifetime, layout, null));

        AssignSerializedFields(_meshFilter, _meshRenderer, null, _freeSprite);
        Assert.Throws<InvalidOperationException>(() => _view.Setup(_lifetime, layout, cells));

        AssignSerializedFields(null, _meshRenderer, _takenSprite, _freeSprite);
        Assert.Throws<InvalidOperationException>(() => _view.Setup(_lifetime, layout, cells));
    }

    [Test]
    public void LifetimeTermination_DestroysMeshAndDetachesSubscriptions()
    {
        var layout = new BoardConstructionData(new Vector2Int(1, 1), 1f);
        var cells = CreateCells(layout.Size, CellStatus.Taken);

        _view.Setup(_lifetime, layout, cells);
        var mesh = _meshFilter.sharedMesh;
        Assert.IsNotNull(mesh);

        _lifetime.Terminate();

        Assert.IsNull(_meshFilter.sharedMesh);
        Assert.IsTrue(mesh == null);
        Assert.IsFalse(_view.enabled);

        cells[0].SetState(new StubCellState(CellStatus.Free));
        Assert.IsFalse(_view.IsDirty);
        Assert.IsFalse(_view.enabled);

        Assert.Throws<InvalidOperationException>(() => _view.MarkDirty());
        Assert.Throws<InvalidOperationException>(() => _view.Flush());
    }

    [Test]
    public void MarkDirtyAndFlush_BeforeSetup_Throw()
    {
        Assert.Throws<InvalidOperationException>(() => _view.MarkDirty());
        Assert.Throws<InvalidOperationException>(() => _view.Flush());
    }

    private void AssignSerializedFields(
        MeshFilter meshFilter,
        MeshRenderer meshRenderer,
        Sprite takenSprite,
        Sprite freeSprite)
    {
        var serialized = new SerializedObject(_view);
        serialized.FindProperty("_meshFilter").objectReferenceValue = meshFilter;
        serialized.FindProperty("_meshRenderer").objectReferenceValue = meshRenderer;
        serialized.FindProperty("_takenSprite").objectReferenceValue = takenSprite;
        serialized.FindProperty("_freeSprite").objectReferenceValue = freeSprite;
        serialized.ApplyModifiedPropertiesWithoutUndo();
    }

    private static List<MutableStateCell> CreateCells(Vector2Int size, CellStatus status)
    {
        var cells = new List<MutableStateCell>(size.x * size.y);

        for (var x = 0; x < size.x; x++)
        {
            for (var y = 0; y < size.y; y++)
                cells.Add(new MutableStateCell(new Vector2Int(x, y), new StubCellState(status)));
        }

        return cells;
    }
}
