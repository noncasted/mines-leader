using System.Collections.Generic;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Boards
{
    [DisallowMultipleComponent]
    [RequireComponent(typeof(BoardConstructor))]
    public class Board : MonoBehaviour, IBoard, IScopeSetup, IEntityComponent
    {
        [SerializeField] private BoardCellsMeshView _cellsMesh;

        private readonly Dictionary<Vector2Int, IBoardCell> _cellsDictionary = new();
        private readonly ViewableProperty<BoardState> _state = new(new BoardState());
        private readonly ViewableProperty<bool> _isGenerated = new(false);
        private readonly ViewableDelegate<BoardCellExplosion> _cellExploded = new();

        private BoardConstructor _constructor;
        private CellView[] _cells;
        private IUpdater _updater;
        private IBoardActions _actions;
        private bool _isMine;

        private BoardConstructor Constructor
        {
            get
            {
                if (_constructor == null)
                    _constructor = GetComponent<BoardConstructor>();

                return _constructor;
            }
        }

        public IBoardConstructionData ConstructionDataData => Constructor.ConstructionData;
        public IViewableProperty<BoardState> State => _state;
        public IReadOnlyDictionary<Vector2Int, IBoardCell> Cells => _cellsDictionary;
        public bool IsMine => _isMine;
        public IViewableProperty<bool> IsGenerated => _isGenerated;
        public IViewableDelegate<BoardCellExplosion> CellExploded => _cellExploded;

        [Inject]
        internal void Construct(
            IUpdater updater,
            IBoardActions actions)
        {
            _updater = updater;
            _actions = actions;
        }

        public void Register(IEntityBuilder builder)
        {
            builder.RegisterComponent(this)
                   .As<IBoard>()
                   .As<IScopeSetup>();
        }

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _cells = Constructor.Build();

            _cellsDictionary.Clear();

            foreach (var cell in _cells)
            {
                _cellsDictionary.Add(cell.BoardPosition, cell);
                cell.OnSetup(lifetime);
                cell.OnExploded.Advise(lifetime, type => _cellExploded.Invoke(new BoardCellExplosion
                {
                    Position = cell.BoardPosition,
                    WorldPosition = cell.WorldPosition,
                    Type = type
                }));
            }

            _cellsMesh.Setup(lifetime, Constructor.ConstructionData, _cells);
        }

        // The cells are children of the board: BoardConstructor lays them out in its local space.
        public Vector2 WorldToLocal(Vector2 world)
        {
            return transform.InverseTransformPoint(world);
        }

        public void Setup(bool isMine)
        {
            _isMine = isMine;
            _isGenerated.Set(false);

            foreach (var cell in _cells)
                cell.Setup(_updater, _actions);
        }

        public void OnGenerated()
        {
            _isGenerated.Set(true);
        }

        public void UpdateState(int mines, int flags)
        {
            _state.Set(new BoardState { Mines = mines, Flags = flags });
        }
    }
}
