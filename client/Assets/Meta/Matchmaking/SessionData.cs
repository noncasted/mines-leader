using System;

namespace Meta
{
    public class SessionData
    {
        public required string ServerUrl { get; init; }
        public required Guid SessionId { get; init; }

        // S4: the entry of this user into the session (SharedSessionAuth.Request.Ticket).
        public required string Ticket { get; init; }
    }
}