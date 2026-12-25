using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Global.UI;
using Internal;
using Menu.Background;
using Menu.Campaign;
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
            ICampaign campaign,
            IMenuCampaignMap campaignMap,
            CampaignArtCatalog campaignArt,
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
            _campaign = campaign;
            _campaignMap = campaignMap;
            _campaignArt = campaignArt;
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

        private const string CampaignTitle = "Campaign";
        private const string TutorialTitle = "Tutorial";
        private const string TutorialDescription = "Learn the rules, cards\nand basics on a training\nboard";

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
        private readonly ICampaign _campaign;
        private readonly IMenuCampaignMap _campaignMap;
        private readonly CampaignArtCatalog _campaignArt;
        private readonly IMenuLobby _lobby;
        private readonly IMenuBackground _background;
        private readonly IUpdater _updater;

        private MenuPlayGameMode _campaignTile;
        private IReadOnlyLifetime _lifetime;
        private ILifetime _searchLifetime;
        private bool _isInSearch;
        private bool _isLeaving;
        private bool _isTutorialSelected;
        private bool _isCampaignSelected;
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

        public void OnMetaSetupCompleted(IReadOnlyLifetime lifetime)
        {
            _matchMakingConfigs.View(lifetime, options => BuildModes(lifetime, options));
            _campaign.CompletedCount.View(lifetime, _ => RefreshCampaignTile());
            if (_campaign.ShouldReopenOnMenuReturn)
            {
                _campaign.ConsumeMenuReturnFlag();
                _campaignMap.Open(lifetime).NoAwait();
            }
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
            _campaignTile = Object.Instantiate(MenuPrefabs.GameModeEntry, _modesRoot);
            _campaignTile.SetupCampaign(CampaignTitle, MenuPlayLayout.FormatCampaignDescription(_campaign), _campaignArt.GetPortrait("mentor") ?? _searchView.TutorialIcon);
            _campaignTile.ListenClick(lifetime, () => OnCampaignTileClicked(lifetime));
            _modes.Add(_campaignTile);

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
            MenuPlayLayout.Arrange(_modes);
            if (options.Available.Count > 0)
                Select(options.Available[0]);
            else
                SelectCampaign();
        }

        private void RefreshCampaignTile()
        {
            if (_campaignTile != null)
                _campaignTile.SetDescription(MenuPlayLayout.FormatCampaignDescription(_campaign));
        }

        private void OnCampaignTileClicked(IReadOnlyLifetime lifetime)
        {
            if (_isCampaignSelected && _isLeaving == false && _isInSearch == false)
            {
                _lobby.CancelLobby(showNotification: false);
                _campaignMap.Open(lifetime).NoAwait();
                return;
            }
            SelectCampaign();
        }

        private void Select(GameMatchType type)
        {
            _isTutorialSelected = _isCampaignSelected = false;
            _selectedType = type;
            SetSoloUi(false);
            foreach (var mode in _modes)
                mode.SetSelected(mode.IsTutorial == false && mode.IsCampaign == false && mode.Type == type);
        }

        private void SelectCampaign()
        {
            _isTutorialSelected = false;
            _isCampaignSelected = true;
            SetSoloUi(true);
            foreach (var mode in _modes)
                mode.SetSelected(mode.IsCampaign);
        }

        private void SelectTutorial()
        {
            _isTutorialSelected = true;
            _isCampaignSelected = false;
            SetSoloUi(true);
            foreach (var mode in _modes)
                mode.SetSelected(mode.IsTutorial);
        }

        private void SetSoloUi(bool isSolo)
        {
            _searchView.SetSearchLabel(isSolo ? "Play" : "Search");
            _lobby.SetCreateEnabled(isSolo == false);
            _createLobbyButton.gameObject.SetActive(isSolo == false);
            _joinLobbyButton.gameObject.SetActive(isSolo == false);
        }

        private void OnCreateLobbyClicked()
        {
            if (_isLeaving || _isTutorialSelected || _isCampaignSelected || _modes.Count == 0)
                return;
            StopSearch();
            _lobby.CreateLobby(_selectedType);
        }

        private void OnJoinLobbyClicked()
        {
            if (_isLeaving || _isTutorialSelected || _isCampaignSelected)
                return;
            StopSearch();
            _lobby.OpenJoinPanel();
        }

        private void OnSearchClicked(IReadOnlyLifetime lifetime)
        {
            if (_isLeaving || _isInSearch)
                return;
            if (_isCampaignSelected)
            {
                _lobby.CancelLobby(showNotification: false);
                _campaignMap.Open(lifetime).NoAwait();
                return;
            }
            if (_isTutorialSelected)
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
            var searchLifetime = lifetime.Child();
            _searchLifetime = searchLifetime;
            _searchView.ShowSearching();
            _background.SetSearching(true);
            _time = 0;
            _searchView.SetTimer("00:00");
            _updater.RunUpdateAction(searchLifetime, delta => {
                _time += delta;
                var span = TimeSpan.FromSeconds(_time);
                _searchView.SetTimer($"{span.Minutes:D2}:{span.Seconds:D2}");
            }).Forget();
            SharedMatchmaking.MatchResult sessionData;
            try
            {
                sessionData = await _matchmaking.SearchGame(searchLifetime, type);
            }
            catch (OperationCanceledException) when (searchLifetime.IsTerminated) { return; }
            catch (Exception) when (searchLifetime.IsTerminated == false)
            {
                _isInSearch = false;
                searchLifetime.Terminate();
                _searchView.ShowIdle();
                _background.SetSearching(false);
                throw;
            }
            if (searchLifetime.IsTerminated)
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
