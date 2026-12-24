using System.Collections.Concurrent;
using FluentAssertions;
using Infrastructure;
using Internal;
using Meta.Matches;
using Meta.Users;
using MetaGateway.Lobbies;
using MetaGateway.Matchmaking;
using MetaGateway.UserFlow;
using MetaGateway.UserFlow.Connection;
using Microsoft.Extensions.Logging;
using NSubstitute;
using Shared;
using Xunit;

namespace Tests.Meta;

public class PrivateLobbiesTests
{
    private readonly IMatchFactory _matchFactory;
    private readonly IConnectedUsers _users;
    private readonly IMessaging _messaging;
    private readonly IUserNameLookup _userNames;
    private readonly ILogger<PrivateLobbies> _logger;
    private readonly ConcurrentQueue<(string Channel, PrivateLobbyMatchStartedUpdate Update)> _sent = new();
    private readonly PrivateLobbies _sut;

    public PrivateLobbiesTests()
    {
        _matchFactory = Substitute.For<IMatchFactory>();
        _users = Substitute.For<IConnectedUsers>();
        _messaging = Substitute.For<IMessaging>();
        _userNames = Substitute.For<IUserNameLookup>();
        _logger = Substitute.For<ILogger<PrivateLobbies>>();

        _users.IsConnected(Arg.Any<Guid>()).Returns(true);
        _userNames.GetNames(Arg.Any<Guid>(), Arg.Any<Guid>()).Returns(("HostPlayer", "GuestPlayer"));

        var channel = Substitute.For<IRuntimeChannelClient>();
        channel.Publish(Arg.Any<IRuntimeChannelId>(), Arg.Any<object>()).Returns(call => {
            _sent.Enqueue((call.Arg<IRuntimeChannelId>().ToRaw(), (PrivateLobbyMatchStartedUpdate)call.Arg<object>()));
            return Task.CompletedTask;
        });
        _messaging.RuntimeChannel.Returns(channel);

        _sut = new PrivateLobbies(_matchFactory, _users, _messaging, _userNames, _logger);
    }

    [Fact]
    public async Task Create_ReturnsValidCodeAndSelectedType()
    {
        var host = Guid.NewGuid();

        var created = await _sut.Create(host, GameMatchType.TimeLimited);

        LobbyCode.IsValid(created.Code).Should().BeTrue();
        created.Type.Should().Be(GameMatchType.TimeLimited);
    }

    [Fact]
    public async Task Join_StartsUnrankedMatch_ReturnsMatchToGuest_AndNotifiesHost()
    {
        var host = Guid.NewGuid();
        var guest = Guid.NewGuid();
        var match = CreatedMatch(GameMatchType.LastManStanding, host, guest);
        _matchFactory.Create(Arg.Any<IReadOnlyList<Guid>>(), GameMatchType.LastManStanding, false).Returns(match);

        var created = await _sut.Create(host, GameMatchType.LastManStanding);
        var joined = await _sut.Join(guest, $"  {created.Code.ToLowerInvariant()} ");

        joined.Status.Should().Be(SharedPrivateLobby.JoinStatus.Ok);
        joined.OpponentName.Should().Be("HostPlayer");
        joined.Match.Should().NotBeNull();
        joined.Match.SessionId.Should().Be(match.SessionId);
        joined.Match.ServerUrl.Should().Be(match.ServerUrl);
        joined.Match.Type.Should().Be(GameMatchType.LastManStanding);
        joined.Match.Ticket.Should().Be($"ticket-{guest}");

        await _matchFactory.Received(1).Create(
            Arg.Is<IReadOnlyList<Guid>>(list => list.Count == 2 && list[0] == host && list[1] == guest),
            GameMatchType.LastManStanding,
            false);

        _sent.Should().ContainSingle();
        var (channel, update) = _sent.Single();
        channel.Should().Be(new UserProjectionChannelId(host).ToRaw());
        update.Code.Should().Be(created.Code);
        update.OpponentName.Should().Be("GuestPlayer");
        update.SessionId.Should().Be(match.SessionId);
        update.Ticket.Should().Be($"ticket-{host}");
    }

    [Fact]
    public async Task Join_ThirdPlayer_IsRejectedWithFull()
    {
        var host = Guid.NewGuid();
        var second = Guid.NewGuid();
        var third = Guid.NewGuid();
        var match = CreatedMatch(GameMatchType.LastManStanding, host, second);
        _matchFactory.Create(Arg.Any<IReadOnlyList<Guid>>(), GameMatchType.LastManStanding, false).Returns(match);

        var created = await _sut.Create(host, GameMatchType.LastManStanding);
        var secondResult = await _sut.Join(second, created.Code);
        var thirdResult = await _sut.Join(third, created.Code);

        secondResult.Status.Should().Be(SharedPrivateLobby.JoinStatus.Ok);
        thirdResult.Status.Should().Be(SharedPrivateLobby.JoinStatus.Full);
        thirdResult.Match.Should().BeNull();
        await _matchFactory.Received(1).Create(Arg.Any<IReadOnlyList<Guid>>(), Arg.Any<GameMatchType>(), false);
    }

    [Fact]
    public async Task Join_ConcurrentGuests_OnlyOneSucceedsAndOthersGetFull()
    {
        var host = Guid.NewGuid();
        var guests = Enumerable.Range(0, 10).Select(_ => Guid.NewGuid()).ToList();

        _matchFactory.Create(Arg.Any<IReadOnlyList<Guid>>(), GameMatchType.TimeLimited, false)
                     .Returns(async call => {
                         await Task.Delay(20);
                         var participants = call.Arg<IReadOnlyList<Guid>>();
                         return CreatedMatch(GameMatchType.TimeLimited, participants.ToArray());
                     });

        var created = await _sut.Create(host, GameMatchType.TimeLimited);
        var results = await Task.WhenAll(guests.Select(g => _sut.Join(g, created.Code)));

        results.Count(r => r.Status == SharedPrivateLobby.JoinStatus.Ok).Should().Be(1);
        results.Count(r => r.Status == SharedPrivateLobby.JoinStatus.Full).Should().Be(guests.Count - 1);
        await _matchFactory.Received(1).Create(Arg.Any<IReadOnlyList<Guid>>(), GameMatchType.TimeLimited, false);
    }

    [Fact]
    public async Task Join_HostOwnLobby_ReturnsOwnLobby()
    {
        var host = Guid.NewGuid();
        var created = await _sut.Create(host, GameMatchType.LastManStanding);

        var result = await _sut.Join(host, created.Code);

        result.Status.Should().Be(SharedPrivateLobby.JoinStatus.OwnLobby);
    }

    [Fact]
    public async Task Join_CancelledOrUnknownOrInvalidCode_ReturnsNotFound()
    {
        var host = Guid.NewGuid();
        var guest = Guid.NewGuid();
        var created = await _sut.Create(host, GameMatchType.LastManStanding);
        await _sut.Cancel(host);

        (await _sut.Join(guest, created.Code)).Status.Should().Be(SharedPrivateLobby.JoinStatus.NotFound);
        (await _sut.Join(guest, "ABCDEF")).Status.Should().Be(SharedPrivateLobby.JoinStatus.NotFound);
        (await _sut.Join(guest, "bad!")).Status.Should().Be(SharedPrivateLobby.JoinStatus.NotFound);
    }

    [Fact]
    public async Task Join_HostDisconnected_ReturnsNotFound()
    {
        var host = Guid.NewGuid();
        var guest = Guid.NewGuid();
        var created = await _sut.Create(host, GameMatchType.LastManStanding);

        _users.IsConnected(host).Returns(false);

        var result = await _sut.Join(guest, created.Code);

        result.Status.Should().Be(SharedPrivateLobby.JoinStatus.NotFound);
    }

    [Fact]
    public async Task Create_ReplacesPreviousWaitingLobbyOfSameHost()
    {
        var host = Guid.NewGuid();
        var guest = Guid.NewGuid();

        var first = await _sut.Create(host, GameMatchType.LastManStanding);
        var second = await _sut.Create(host, GameMatchType.TimeLimited);

        first.Code.Should().NotBe(second.Code);
        (await _sut.Join(guest, first.Code)).Status.Should().Be(SharedPrivateLobby.JoinStatus.NotFound);
    }

    [Fact]
    public async Task Join_MatchCreationFails_ReturnsFailedAndRemovesCode()
    {
        var host = Guid.NewGuid();
        var guest = Guid.NewGuid();
        _matchFactory.Create(Arg.Any<IReadOnlyList<Guid>>(), Arg.Any<GameMatchType>(), false)
                     .Returns(Task.FromException<CreatedMatch>(new InvalidOperationException("no server")));

        var created = await _sut.Create(host, GameMatchType.LastManStanding);
        var first = await _sut.Join(guest, created.Code);
        var second = await _sut.Join(Guid.NewGuid(), created.Code);

        first.Status.Should().Be(SharedPrivateLobby.JoinStatus.Failed);
        second.Status.Should().Be(SharedPrivateLobby.JoinStatus.NotFound);
    }

    [Fact]
    public async Task Commands_CreateCancelsMatchmakingSearch_AndSearchCancelsPrivateLobby()
    {
        var matchmaking = Substitute.For<IMatchmaking>();
        var lobbies = Substitute.For<IPrivateLobbies>();
        var userId = Guid.NewGuid();
        var session = UserSession(userId);

        lobbies.Create(userId, GameMatchType.TimeLimited).Returns(new SharedPrivateLobby.CreateResponse
        {
            Code = "ABCDEF",
            Type = GameMatchType.TimeLimited
        });

        var createCmd = new PrivateLobbyCommands.Create(lobbies, matchmaking);
        await ((MetaGateway.UserFlow.Commands.IUserCommand)createCmd).Execute(
            session,
            new SharedPrivateLobby.CreateRequest { Type = GameMatchType.TimeLimited });

        await matchmaking.Received(1).CancelMatchSearch(userId);
        await lobbies.Received(1).Create(userId, GameMatchType.TimeLimited);

        var searchCmd = new MatchmakingCommands.SearchMatch(matchmaking, lobbies);
        var requestId = Guid.NewGuid();
        await ((MetaGateway.UserFlow.Commands.IUserCommand)searchCmd).Execute(
            session,
            new SharedMatchmaking.SearchMatch { Type = GameMatchType.LastManStanding, RequestId = requestId });

        await lobbies.Received(1).Cancel(userId);
        await matchmaking.Received(1).SearchMatch(userId, GameMatchType.LastManStanding, requestId);
    }

    private static CreatedMatch CreatedMatch(GameMatchType type, params Guid[] participants)
    {
        return new CreatedMatch
        {
            SessionId = Guid.NewGuid(),
            ServerUrl = "ws://game",
            Type = type,
            Tickets = participants.ToDictionary(id => id, id => $"ticket-{id}")
        };
    }

    private static IUserSession UserSession(Guid userId)
    {
        var session = Substitute.For<IUserSession>();
        session.UserId.Returns(userId);
        session.Lifetime.Returns(new Lifetime());
        return session;
    }
}
