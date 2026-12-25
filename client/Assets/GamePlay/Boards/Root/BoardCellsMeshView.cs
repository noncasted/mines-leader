using System;
using System.Collections.Generic;
using Internal;
using UnityEngine;

namespace GamePlay.Boards;

// Renders the base Taken/Free cell quads of a board in a single MeshRenderer.
// Stays disabled when idle and enables itself only when a cell state changes, coalescing all same-frame updates
// into one Flush() in LateUpdate() so boards cost zero per-frame polling (and work in MenuBoard without IUpdater).
[DisallowMultipleComponent]
public class BoardCellsMeshView : MonoBehaviour
{
    private static readonly int MainTexId = Shader.PropertyToID("_MainTex");

    [SerializeField] private MeshFilter _meshFilter;
    [SerializeField] private MeshRenderer _meshRenderer;
    [SerializeField] private Sprite _takenSprite;
    [SerializeField] private Sprite _freeSprite;

    private IBoardConstructionData _layout;
    private IReadOnlyList<IBoardCell> _cells;
    private BoardCellsQuadMesh _quadMesh;
    private Rect _takenUv;
    private Rect _freeUv;
    private bool _dirty;

    public bool IsDirty => _dirty;
    public int QuadCount => _quadMesh?.Count ?? 0;

    public void Setup(IReadOnlyLifetime lifetime, IBoardConstructionData layout, IReadOnlyList<IBoardCell> cells)
    {
        if (lifetime == null)
            throw new ArgumentNullException(nameof(lifetime));

        if (layout == null)
            throw new ArgumentNullException(nameof(layout));

        if (cells == null)
            throw new ArgumentNullException(nameof(cells));

        if (_meshFilter == null)
            throw new InvalidOperationException("BoardCellsMeshView: _meshFilter is not assigned.");

        if (_meshRenderer == null)
            throw new InvalidOperationException("BoardCellsMeshView: _meshRenderer is not assigned.");

        if (_takenSprite == null)
            throw new InvalidOperationException("BoardCellsMeshView: _takenSprite is not assigned.");

        if (_freeSprite == null)
            throw new InvalidOperationException("BoardCellsMeshView: _freeSprite is not assigned.");

        if (_takenSprite.texture != _freeSprite.texture)
            throw new InvalidOperationException("BoardCellsMeshView: _takenSprite and _freeSprite must share the same texture.");

        var propertyBlock = new MaterialPropertyBlock();
        _meshRenderer.GetPropertyBlock(propertyBlock);
        propertyBlock.SetTexture(MainTexId, _takenSprite.texture);
        _meshRenderer.SetPropertyBlock(propertyBlock);

        var mesh = new Mesh { name = "BoardCellsMesh" };
        _meshFilter.sharedMesh = mesh;
        _quadMesh = new BoardCellsQuadMesh(mesh);

        _layout = layout;
        _cells = cells;
        _takenUv = GetUvRect(_takenSprite);
        _freeUv = GetUvRect(_freeSprite);

        lifetime.Listen(() => {
            if (_meshFilter != null && _meshFilter.sharedMesh == mesh)
                _meshFilter.sharedMesh = null;

            if (mesh != null)
            {
                if (Application.isPlaying)
                    Destroy(mesh);
                else
                    DestroyImmediate(mesh);
            }

            _quadMesh = null;
            _cells = null;
            _layout = null;
            _dirty = false;

            if (this != null)
                enabled = false;
        });

        for (var i = 0; i < cells.Count; i++)
            cells[i].State.Advise(lifetime, _ => MarkDirty());

        Flush();
    }

    public void MarkDirty()
    {
        if (_quadMesh == null)
            throw new InvalidOperationException("BoardCellsMeshView: MarkDirty called outside an active Setup lifetime.");

        _dirty = true;
        enabled = true;
    }

    public void Flush()
    {
        if (_quadMesh == null)
            throw new InvalidOperationException("BoardCellsMeshView: Flush called outside an active Setup lifetime.");

        _dirty = false;
        enabled = false;

        var halfSize = _layout.CellSize * 0.5f;
        _quadMesh.Begin();

        for (var i = 0; i < _cells.Count; i++)
        {
            var cell = _cells[i];
            var state = cell.State.Value;

            if (state == null)
                continue;

            var uv = state.Status switch
            {
                CellStatus.Taken => _takenUv,
                CellStatus.Free => _freeUv,
                _ => throw new InvalidOperationException($"BoardCellsMeshView: unsupported cell status {state.Status}.")
            };

            _quadMesh.Add(_layout.GetLocalPosition(cell.BoardPosition), halfSize, uv);
        }

        _quadMesh.End();
    }

    private void Awake()
    {
        if (_dirty == false)
            enabled = false;
    }

    private void LateUpdate()
    {
        if (_dirty)
            Flush();
        else
            enabled = false;
    }

    private static Rect GetUvRect(Sprite sprite)
    {
        var texture = sprite.texture;
        var rect = sprite.textureRect;
        var invWidth = 1f / texture.width;
        var invHeight = 1f / texture.height;

        return new Rect(
            rect.x * invWidth,
            rect.y * invHeight,
            rect.width * invWidth,
            rect.height * invHeight);
    }
}
