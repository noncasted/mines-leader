using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Global.UI;
using Internal;
using Menu.Background;
using Menu.Common;
using Menu.Lobby;
using Meta;
using Shared;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Menu.Play
{
    public interface IMenuPlay : IUIState
    {
        IViewableDelegate<GameLoadData> GameRequested { get; }
    }

    public class MenuPlay : IMenuPlay, IScopeSetup, IMetaSetupCompleted, IUIStateAsyncEnterHandler
    {
        public MenuPlay(
            IMatchmaking matchmaking,
            IMatchMakingConfigs matchMakingConfigs,
            IGameModesRegistry gameModesRegistry,
            IMenuLobby lobby,
            IMenuBackground background,
            IUpdater updater,
            MenuPlayBindings bindings,
            MenuPlayLobbyBindings lobbyBindings)
        {
            _updater = updater;
            _matchmaking = matchmaking;
            _matchMakingConfigs = matchMakingConfigs;
            _gameModesRegistry = gameModesRegistry;
            _lobby = lobby;
            _background = background;

            _modesRoot = bindings.Modes.RectTransform;
            _searchView = bindings.SearchView.MenuPlaySearchView;
            _gameObject = bindings.GameObject;
            _createLobbyButton = lobbyBindings.CreateButton.Button;
            _joinLobbyButton = lobbyBindings.JoinButton.Button;

            _gameObject.SetActive(false);
            _searchView.ShowIdle();
        }

        private const string TutorialTitle = "Tutorial";
        private const string TutorialDescription = "Learn the rules, cards\nand basics on a training\nboard";
        private const string SearchLabel = "Search";
        private const string PlayLabel = "Play";

        private readonly RectTransform _modesRoot;
        private readonly MenuPlaySearchView _searchView;
        private readonly GameObject _gameObject;
        private readonly UnityEngine.UI.Button _createLobbyButton;
        private readonly UnityEngine.UI.Button _joinLobbyButton;

        private readonly ViewableDelegate<GameLoadData> _gameRequested = new();
        private readonly List<MenuPlayGameMode> _modes = new();

        private readonly IMatchmaking _matchmaking;
        private readonly IMatchMakingConfigs _matchMakingConfigs;
        private readonly IGameModesRegistry _gameModesRegistry;
        private readonly IMenuLobby _lobby;
        private readonly IMenuBackground _background;
        private readonly IUpdater _updater;

        private IReadOnlyLifetime _lifetime;
        private ILifetime _searchLifetime;
        private bool _isInSearch;
        private bool _isLeaving;
        private bool _isTutorialSelected;
        private GameMatchType _selectedType;
        private float _time;

        public IViewableDelegate<GameLoadData> GameRequested => _gameRequested;
        public IUIConstraints Constraints { get; } = UIConstraints.Game;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _lifetime = lifetime;

            _searchView.SearchButton.ListenClick(lifetime, () => OnSearchClicked(lifetime));
            _searchView.CancelButton.ListenClick(lifetime, StopSearch);
            _createLobbyButton.ListenClick(lifetime, OnCreateLobbyClicked);
            _joinLobbyButton.ListenClick(lifetime, OnJoinLobbyClicked);

            _lobby.GameRequested.Advise(lifetime, _ => {
                StopSearch();
                _isLeaving = true;
                _background.TriggerMatchFound();
            });
        }

        // Modes are built from the matchmaking config, and it arrives as a projection together with the meta.
        public void OnMetaSetupCompleted(IReadOnlyLifetime lifetime)
        {
            _matchMakingConfigs.View(lifetime, options => BuildModes(lifetime, options));
        }

        public UniTask OnEntered(IUIStateHandle handle)
        {
            handle.AttachGameObject(_gameObject);
            _lobby.SetOnPlayTab(true);
            handle.InnerLifetime.Listen(() => {
                StopSearch();
                _lobby.SetOnPlayTab(false);
            });
            return UniTask.CompletedTask;
        }

        private void BuildModes(IReadOnlyLifetime lifetime, MatchMakingOptions options)
        {
            while (_modesRoot.childCount > 0)
                Object.DestroyImmediate(_modesRoot.GetChild(0).gameObject);

            _modes.Clear();

            foreach (var type in options.Available)
            {
                if (_gameModesRegistry.Entries.TryGetValue(type, out var definition) == false)
                    throw new InvalidOperationException($"Game mode {type} is available on the backend but unknown to the client");

                var view = Object.Instantiate(MenuPrefabs.GameModeEntry, _modesRoot);
                view.Setup(definition);
                view.ListenClick(lifetime, () => Select(type));
                _modes.Add(view);
            }

            var tutorialView = Object.Instantiate(MenuPrefabs.GameModeEntry, _modesRoot);
            tutorialView.SetupTutorial(TutorialTitle, TutorialDescription, _searchView.TutorialIcon);
            tutorialView.ListenClick(lifetime, SelectTutorial);
            _modes.Add(tutorialView);

            LayoutModes();

            if (options.Available.Count > 0)
                Select(options.Available[0]);
            else
                SelectTutorial();
        }

        private void LayoutModes()
        {
            const float width = 277.5f;
            const float spacing = 40f;
            var count = _modes.Count;
            var total = count * width + Mathf.Max(count - 1, 0) * spacing;
            var startX = -total * 0.5f + width * 0.5f;

            for (var i = 0; i < count; i++)
            {
                var rect = (RectTransform)_modes[i].transform;
                rect.anchorMin = new Vector2(0.5f, 0.5f);
                rect.anchorMax = new Vector2(0.5f, 0.5f);
                rect.pivot = new Vector2(0.5f, 0.5f);
                rect.sizeDelta = new Vector2(width, 457.5f);
                rect.anchoredPosition = new Vector2(startX + i * (width + spacing), 40f);
            }
        }

        private void Select(GameMatchType type)
        {
            _isTutorialSelected = false;
            _selectedType = type;
            _searchView.SetSearchLabel(SearchLabel);
            _lobby.SetCreateEnabled(true);

            foreach (var mode in _modes)
                mode.SetSelected(mode.IsTutorial == false && mode.Type == type);
        }

        private void SelectTutorial()
        {
            _isTutorialSelected = true;
            _searchView.SetSearchLabel(PlayLabel);
            _lobby.SetCreateEnabled(false);

            foreach (var mode in _modes)
                mode.SetSelected(mode.IsTutorial == true);
        }

        private void OnCreateLobbyClicked()
        {
            if (_isLeaving == true || _isTutorialSelected == true || _modes.Count == 0)
                return;

            StopSearch();
            _lobby.CreateLobby(_selectedType);
        }

        private void OnJoinLobbyClicked()
        {
            if (_isLeaving == true)
                return;

            StopSearch();
            _lobby.OpenJoinPanel();
        }

        private void OnSearchClicked(IReadOnlyLifetime lifetime)
        {
            if (_isLeaving == true || _isInSearch == true)
                return;

            if (_isTutorialSelected == true)
            {
                _lobby.CancelLobby(showNotification: false);
                _isLeaving = true;
                _gameRequested.Invoke(new GameLoadData.Tutorial());
                return;
            }

            if (_modes.Count == 0)
                return;

            _lobby.CancelLobby(showNotification: false);
            Search(lifetime, _selectedType).Forget();
        }

        private void StopSearch()
        {
            if (_isInSearch == false)
                return;

            _isInSearch = false;
            _searchLifetime?.Terminate();
            _searchView.ShowIdle();
            _background.SetSearching(false);
            _matchmaking.CancelSearch(_lifetime);
        }

        private async UniTask Search(IReadOnlyLifetime lifetime, GameMatchType type)
        {
            _isInSearch = true;

            // Local: a stopped search may already be replaced by the next one when its wait ends.
            var searchLifetime = lifetime.Child();
            _searchLifetime = searchLifetime;
            _searchView.ShowSearching();
            _background.SetSearching(true);
            _time = 0;
            _searchView.SetTimer("00:00");

            _updater.RunUpdateAction(searchLifetime, delta => {
                _time += delta;
                var timeSpan = TimeSpan.FromSeconds(_time);
                _searchView.SetTimer($"{timeSpan.Minutes:D2}:{timeSpan.Seconds:D2}");
            })
                    .Forget();

            SharedMatchmaking.MatchResult sessionData;
            try
            {
                sessionData = await _matchmaking.SearchGame(searchLifetime, type);
            }
            // The search was stopped (StopSearch or the menu is unloaded).
            catch (OperationCanceledException) when (searchLifetime.IsTerminated == true)
            {
                return;
            }
            // The meta is down (IMetaConnection could not connect it again), the search command failed on the server
            // (NetworkRequestException) or the connection was lost during it: the search screen goes back to idle so
            // the next press tries again; the error stays loud.
            catch (Exception) when (searchLifetime.IsTerminated == false)
            {
                _isInSearch = false;
                searchLifetime.Terminate();
                _searchView.ShowIdle();
                _background.SetSearching(false);
                throw;
            }

            // Cancellation can race with a completed projection while the search command is still in flight.
            if (searchLifetime.IsTerminated == true)
                return;

            _isLeaving = true;
            _isInSearch = false;
            searchLifetime.Terminate();
            _searchView.ShowIdle();
            _background.TriggerMatchFound();
            _gameRequested.Invoke(new GameLoadData.Match(sessionData));
        }
    }
}
