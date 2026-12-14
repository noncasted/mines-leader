# Deploy architecture

## Overview

Two parallel deployment models that **do not share a runtime**:

| | Dev (`aspire run`) | Prod (Coolify Docker Compose) |
|---|---|---|
| Entry point | `backend/Orchestration/Aspire/Program.cs` | `backend/Tools/deploy/docker-compose.yaml` |
| Orchestrator | Aspire AppHost + dcp | Docker Compose + Coolify Traefik |
| Postgres | Aspire-managed container | External Coolify-managed resource |
| PgBouncer | Aspire `AddContainer` sidecar | First-class compose service |
| Telemetry | AppHost-spawned dashboard | VictoriaLogs + VictoriaTraces (the `observability` stack of the host, shared by its games) |
| Resources tab | Native AppHost resource service | Not available |
| TLS / routing | `localhost:<port>` | Coolify Traefik + Let's Encrypt |
|| Migrations | `PostResourcesSetup.Run` via `--migrate` mode | `migrator` init-container (`Aspire.AppHost --migrate`) |

Production **never** boots `Aspire/Program.cs`. AppHost is dev-only. Anything in that file guarded by `IsDevelopment()` or env vars like `COOLIFY_URL` / `DB_CONNECTION_STRING` was dead in prod and has already been pruned.

Swap direction of truth depending on what you are touching:
- changing how something runs in prod → edit `docker-compose.yaml` or `Dockerfile`
- changing how `aspire run` feels → edit `Program.cs` / `DbUpstreamFactory` / `PgBouncerFactory`

## Why the split exists

`aspire run` is a fantastic dev experience — hot reload, integrated dashboard, dcp that orchestrates containers and dotnet processes side-by-side. In production it is wrong tool:

1. `aspire run` internally invokes `dotnet run` per service. Services end up running in **Debug** regardless of `--configuration Release` (Aspire bug #13659). We measured ~870 MB of Debug assemblies vs ~470 MiB in Release.
2. AppHost + dcp + dashboard + 6× `dotnet run` launchers = ~1.6 GB of pure orchestration overhead, on top of the app itself.
3. To run dockerd inside a deploy container you need `--privileged` (the old DinD model). Privileged containers are a big no.
4. `aspire publish` generates a compose scaffold but it is really just a starting point — no Dockerfiles, hardcoded dev values, embedded Postgres, no Traefik labels. It is useful once to see how the tool imagines the mapping, then you write your own compose by hand. We kept the compose-environment registration for a while and later dropped it because it is not needed when prod does not actually call `aspire publish`.

## File layout

```
backend/
  Orchestration/
    Aspire/
      Program.cs              # dev composition + prod migrations (--migrate mode)
      Startup/
        DbUpstreamFactory.cs  # dev-only: spins up postgres container
        PgBouncerFactory.cs   # dev-only: writes pgbouncer.ini / databases.ini; image tag pinned (same as compose)
        ProcessCleanup.cs     # dev convenience
        Migrations/
          PostResourcesSetup.cs   # orchestrates the migration steps
          StatesSetup.cs          # creates state_* tables from DeployStates.Select (no benchmark tables unless Benchmarks:Enabled)
          SideEffectsSetup.cs
          AuditLogSetup.cs
          BenchmarkSetup.cs
          StatesCleanup.cs / StatesDrop.cs
          OrleansClusteringSetup.cs      # bootstraps Orleans AdoNet schema (see below)
          Sql/
            PostgreSQL-Main.sql            # OrleansQuery table (dotnet/orleans v10.1.0)
            PostgreSQL-Clustering.sql      # membership tables + 8 stored queries
            PostgreSQL-Supplemental.sql    # our addition: CleanupDefunctSiloEntriesKey (missing upstream)
    Silo/                     # the library of a role: <Role>Host.Build(WebApplicationOptions)
    Coordinator/
    MetaGateway/
    GameGateway/
    ConsoleGateway/           # also the Blazor UI (Razor class library, StaticWebAssetBasePath "/")
    Services/
      Silo/                   # the exe of a role: Program.cs -> <Role>Host.Build(args), appsettings, Properties
      Coordinator/            # ...and the cluster configs config.*.json (the content root of the host)
      MetaGateway/
      GameGateway/
      ConsoleGateway/         # also the card icons Content (a copy per console exe)
    Monolith/                 # every role in one process (MonolithRunner), hosts/<Tag> content roots
    Roles.props               # ASP.NET Core + the Web SDK implicit usings of the role libraries
    Dockerfile                # shared multi-stage image for prod services (+ target `monolith`)
    Dockerfile.prebuilt       # runtime-only image for local compose smoke tests
    Extensions/
      ServiceDefaultsExtensions.cs   # OTel + health endpoints
      ProjectsSetupExtensions.cs     # per-service DI composition
      OrleansReadyHealthCheck.cs     # /ready reports Orleans silo started
      CoordinatorReadyHealthCheck.cs # /ready additionally requires DeployId
      OrleansSetupExtensions.cs      # dev uses localhost clustering, prod uses AdoNet
    deploy/
      docker-compose.yaml      # Coolify-targeted prod compose (services mode)
      docker-compose.monolith.yaml # the same application in monolith mode (one `backend` container)
      docker-compose.local.yaml # overlay for local smoke tests using prebuilt binaries
      .env.example              # env template (tracked)
      .env.local                # local creds (gitignored)
      COOLIFY.md                # Coolify-specific runbook

tools/scripts/
  publish-local.sh            # dotnet publish into ./publish/<Service>/ for local overlay
```

## Dockerfile layering (production)

One Dockerfile serves six containers: `silo`, `coordinator`, `meta`, `game`, `console`, `migrator`; with `target: monolith`
it serves the single `backend` container instead (its own `publish-monolith` and `monolith` stages). The image a container ends up as is selected through the `ASSEMBLY_NAME` build-arg passed from compose.

```dockerfile
# syntax=docker/dockerfile:1.7-labs      # labs flag — enables COPY --parents

FROM sdk AS restore                       # narrow cache key:
COPY --parents backend/backend.slnx       #   slnx + csproj + Directory.*.props only.
              **/Directory.*.props        #   Source edits do not touch this layer.
              **/*.csproj
RUN dotnet restore <each .csproj>

FROM restore AS publish-all               # single build stage for all six services.
COPY . .                                  # Source goes in here. Layer invalidated on any edit.
RUN for pair in "Silo.csproj:Silo" ...; do
      dotnet publish <csproj> -o /app/out/<name> --no-restore
    done                                  # msbuild incremental reuses compiled shared refs.

FROM aspnet AS runtime                    # slim runtime stage per service.
ARG ASSEMBLY_NAME                          # Selected at compose time.
RUN apt-get install curl                   # needed by docker healthcheck CMD-SHELL curl ...
COPY --from=publish-all /app/out/${ASSEMBLY_NAME}/ .
ENTRYPOINT ["sh", "-c", "exec dotnet ${ASSEMBLY_NAME}.dll"]
```

Why this shape beats the naive “one build stage per service”:

- `restore` layer depends only on project-graph metadata → NuGet restore happens **once per package change**, not per code edit.
- `publish-all` compiles every service in a single RUN → msbuild reuses `Shared/*/bin/` across services. The old model launched six parallel docker builds and each recompiled shared projects from scratch, burning ~120s even though the CPU budget existed only once.
- Final runtime stages are just `COPY --from=publish-all` → BuildKit trivially parallelizes them.

## Build-time caches

1. **BuildKit layer cache** on the Coolify VPS is preserved across deploys. First layer that changes cascades downstream; anything above stays `CACHED`. Source edits typically invalidate only `publish-all` — shaves 60-90s vs a cold build.
2. **NuGet restore cache** lives inside the `restore` stage as a layer. Edits to package versions or `.csproj` re-run restore; code edits do not.
3. `.dockerignore` excludes `backend/Tools/Tests/`, `client/`, docs, `bin/`, `obj/`, `publish/` etc. The build context sent to BuildKit is ~15 MB per service.

## docker-compose.yaml structure

### Anchors

```yaml
x-service-build: &service-build      # shared build spec: context = repo root, one Dockerfile.
x-service-env:   &service-env        # ASPNETCORE_*, OTLP endpoint to the observability stack, metrics off, pgbouncer conn-string.
x-service-healthcheck: &service-healthcheck   # curl -fsS /ready, interval 2s, retries 60, start_period 10s.
```

### Networks

```yaml
networks:
  mines-leader-production:
    external: true                    # Coolify Destination — our application only
  observability:
    external: true                    # the logs and traces stack of the host, shared by its games
```

The app, pgbouncer, managed Postgres, and `coolify-proxy` all live in a **single dedicated Coolify Destination** (`mines-leader-production`). Every service explicitly lists it; the five .NET services that export telemetry also join `observability`, with the Destination keeping a higher `gw_priority` so a short name (`silo`, `pgbouncer`, `coordinator`) resolves to this stack first:

```yaml
services:
  pgbouncer:
    networks: [mines-leader-production]
  silo:
    networks:
      mines-leader-production:
        gw_priority: 100
      observability: {}
  ...
```

Because neighbour apps live on the default `coolify` Destination and **not** here, short service aliases (`silo`, `coordinator`, `meta`, `pgbouncer`) stay unambiguous — no foreign container with the same name can ever shadow us in DNS.

and every public-facing service pins Traefik's Docker provider:

```yaml
  meta:
    labels:
      - "traefik.docker.network=mines-leader-production"
```

Without this label Traefik's Docker provider picks a backend IP **arbitrarily** from all networks a container is in, which at best fluctuates per redeploy and at worst hangs the HTTPS handler. The full failure mode + why Coolify cannot substitute `${VAR}` into label values is documented under "Gateway service intermittently returns Gateway Timeout after redeploy" in `DEPLOY_TROUBLESHOOTING.md`.

Getting to this shape took several iterations. Historical context and the reasoning behind the current layout lives in the same troubleshooting entry — read it before touching the networks block.

### Service graph

```
pgbouncer  (edoburu/pgbouncer:v1.26.0-p0, sidecar; tag pinned, same in PgBouncerFactory)
  │ healthcheck: pg_isready -h 127.0.0.1 -p 6432
  ▼
migrator   (ASSEMBLY_NAME=Aspire.AppHost --migrate, restart: "no")
  │ waits for pgbouncer healthy, runs PostResourcesSetup.Run, exits 0
  ▼
silo       (ASSEMBLY_NAME=Silo)
  │ waits for migrator completed, healthcheck ← OrleansReadyHealthCheck
  ▼
coordinator (ASSEMBLY_NAME=Coordinator)
  │ healthcheck ← OrleansReadyHealthCheck AND CoordinatorReadyHealthCheck (DeployId != empty)
  ▼
meta / game / console (three parallel leaves)

observability stack of the host (network `observability`, tools/framework/.agents/docs/OBSERVABILITY.md)
  - every .NET service exports OTLP/HTTP to `otlp:4318`; metrics are off (`Telemetry__ExportMetrics: "false"`)
  - logs and traces are read with the skill `backend-logs`, not from a browser page
```

Dependencies use `depends_on.condition: service_healthy` — matches the old AppHost `WaitFor(...)` semantics without needing AppHost.

### Ports / exposure

All services declare `expose:` (internal) — no `ports:` mapped to host. TLS / routing is Coolify Traefik's job.

| Service | Internal port(s) | Why exposed |
|---|---|---|
| pgbouncer | 6432 | consumed by migrator + services |
| silo | 8080 | /alive /ready /health for compose healthcheck |
| coordinator | 8080 | same |
| meta / game / console | 8080 | same, plus user traffic via Traefik |

Every public container exposes one port, so a Domain entry needs no `:port`.

For services with one port (8080) the Coolify magic variable `SERVICE_FQDN_<NAME>_<PORT>: /` in compose + a matching Domain entry in the UI together generate the right Traefik labels.

### Env vars passed in by Coolify

```
DB_HOST DB_PORT DB_NAME DB_USER DB_PASSWORD    # consumed by pgbouncer + connection-string interpolation
CONSOLE_TOKEN                                  # blazor admin login + Bearer token for meta /api/monitor/*, game /api/sessions/*
SESSION_TICKET_SECRET                          # HMAC key of the game session tickets (base64, >= 32 bytes), same for meta / game
CORS_ALLOWED_ORIGINS                           # optional, default https://minesleader.xyz,https://play.minesleader.xyz,https://html-classic.itch.zone: Cors__AllowedOrigins of meta / game
GAME_SERVER_URL                                # public URL announced to the Unity client
```

`CONSOLE_TOKEN` (`ConsoleAccess`, `Orchestration/Extensions/ConsoleAccess.cs`): empty or `local-dev-token` turns console auth and the internal endpoint check off, which is allowed only in Development; console, meta and game fail at startup with such a value in any other environment. Locally the dev token comes from `Aspire/appsettings.json`, so `curl http://localhost:7302/api/sessions` works without a header; in prod it needs `-H "Authorization: Bearer $CONSOLE_TOKEN"`.

`Cors:AllowedOrigins` (`AllowedOrigins`, `Common/Extensions/CorsExtensions.cs`) is checked by CORS and by the WebSocket handshake of meta / game (`UseAllowedOrigins`); a handshake without `Origin` (Unity editor, native) passes. Development adds any loopback origin; outside Development an empty list fails startup. A new domain for the client must be added to `CORS_ALLOWED_ORIGINS` before players use it.

`SESSION_TICKET_SECRET` (`SessionTicketsSetup`, `Orchestration/Extensions/SessionTicketsSetup.cs`): the key of the signed tickets of the game sessions (S4), `openssl rand -base64 48`. Meta signs a ticket for every participant of a match / lobby result, game signs the rematch tickets and verifies all of them, so both need the same value. Empty in Development = a fixed development key (Aspire passes it explicitly); outside Development an empty, short, non-base64 or development key fails startup. Rotating it only fails the tickets issued in the last minute (a player in the middle of entering a match).

All `${NAME:?}` variables in the compose (`DB_*`, `CONSOLE_TOKEN`, `SESSION_TICKET_SECRET`, `GAME_SERVER_URL`) are required: compose fails instead of falling back to an empty or dev value.

### Guest secret (S3) and session tickets (S4)

Before S3 a guest was the bare user id in the query of the meta socket (`?userId=`): whoever knew a Guid entered that account. Now the credentials are the first frame of the meta socket (`SharedBackendSocketAuth.Request`): `GuestId + GuestSecret`, the server keeps SHA-256 of the secret (`UserAuthState.GuestSecretHash`, event `GuestSecretIssued` in the `user_auth` stream). The game gateway takes the user and the session only from a ticket the meta (or the game server, for a rematch) signed (`SharedSessionAuth.Request { Ticket }`) and only with a live place of that user in the session.

There is no migration window (decision of 2026-10-21): users created before S3 have no secret and can never be entered again.
- A cached old client is refused by the protocol hash (4001) before anything is read, reloads to the new build.
- The new client finds no guest record (`Auth.Guest.<Local|Production>:<scope>`) and gets a new guest: an empty profile (name, rating, decks, history start anew). The old `userId` / `Auth.UserId:<scope>` keys are left in the storage, untouched (a rollback finds its user).
- A request with the id of a user without a secret is refused (`InvalidCredentials`, close 4003) whatever the secret: the old accounts stay in the database, unreachable.
- No database migration: the new field of the auth snapshot is empty for old users.

Deploy: set `SESSION_TICKET_SECRET` in Coolify (Secret), back up the database, redeploy the backend and right after it the WebGL client (`deploy-webgl.sh`). Check: meta log `[User] [Auth] Guest secret issued to <id>` on the first entry of a browser, a reload enters the same user, a match starts (`[Game] User connected` with the session id), `Connection rejected` only for attempts.

Everything else is literal or derived inside compose (`x-service-env`). Secrets must be tagged Secret in Coolify UI so they do not get shipped to container logs.

### Persistent volumes

One named volume carries the ASP.NET Core DataProtection keyring across redeploys:

| Volume | Mount | Why |
|---|---|---|
| `console-keys` | `console:/root/.aspnet/DataProtection-Keys` | Blazor antiforgery + auth cookies become undecryptable without it, all admin buttons silently fail (`AntiforgeryValidationException`). |

Both services also set `user: root` because the runtime image drops privileges by default and the `/root/...` directory is root-owned, so the volume mount would be read-only otherwise.

If you add another Blazor-rendered service with cookie state (auth, antiforgery, ProtectedBrowserStorage), give it the same treatment: named volume + `user: root`. See `DEPLOY_TROUBLESHOOTING.md` "Console: AntiforgeryValidationException" for the full failure mode.

### Blazor framework JS in publish output

`ConsoleGateway.csproj` carries an explicit `<PackageReference Include="Microsoft.AspNetCore.App.Internal.Assets" />` (version pinned in `backend/Directory.Packages.props`). The package contains `wwwroot/_framework/blazor.web.js`, `dotnet.js`, etc.

The `mcr.microsoft.com/dotnet/sdk` image does **not** auto-restore this private package via the implicit framework reference — `MapStaticAssets` ends up with a manifest pointing at files that were never copied, the browser 404s on `_framework/blazor.web.js`, and the Blazor circuit fails to bootstrap. Local builds happen to work because the package is already in the global NuGet cache from earlier projects.

When you bump the .NET SDK image tag, also bump this package version in `Directory.Packages.props` to match `Microsoft.AspNetCore.App.Ref/<ver>` shipped with the image. Verify after build:
```bash
docker run --rm <image> ls /app/wwwroot/_framework/
# expect: blazor.server.js  blazor.web.js  blazor.server.js.{br,gz}  blazor.web.js.{br,gz}
```

### Profiles (or lack of)

No service is optional: the deploy since 0.18.0 has no dashboard and no profiling toggle, everything in the compose runs.

If you ever want to make a service optional:
1. Add `profiles: [some-name]` to the service block.
2. In Coolify set env `COMPOSE_PROFILES=some-name` (Coolify respects it) — or add `--profile some-name` to the build/up command override.

## docker-compose.local.yaml overlay

Used with `backend/Tools/deploy/docker-compose.local.yaml` together with the base compose for local smoke tests:

```bash
./tools/scripts/publish-local.sh     # dotnet publish all services → publish/<Service>/
docker compose \
  --env-file backend/Tools/deploy/.env.local \
  -f backend/Tools/deploy/docker-compose.yaml \
  -f backend/Tools/deploy/docker-compose.local.yaml \
  up --build -d
```

The overlay:

- Swaps `Dockerfile` → `Dockerfile.prebuilt` (runtime-only; copies pre-published binaries from host). Docker build finishes in seconds.
- Renames the prod external network to a local bridge (`mines-leader-local`) because the Coolify Destination does not exist outside the Coolify host.
- Adds host-port maps on `meta:7100`, `game:7101`, `console:7102` so you can open them in a browser from the host.
- Both networks stay external: create them once with `docker network create mines-leader-local && docker network create observability`. The observability stack itself is optional locally; without it the services start and only their logs and traces are missing.

## Monolith mode

`backend/Tools/deploy/docker-compose.monolith.yaml` runs every role in ONE container `backend`
(`Orchestration/Monolith` -> `MonolithRunner` of the framework, `tools/framework/.agents/docs/BACKEND_CLUSTER.md` § Monolith).
It is the other Compose Location of the same Coolify application; pgbouncer and migrator stay separate.

- One port per role: `Monolith:Hosts:<Tag>:Port` — meta 8081, game 8082, console 8083, silo 8084, coordinator 8085. No
  shared `/ready`: the healthcheck curls all five.
- Content roots: `hosts/<Tag>` next to the binaries, filled by `Monolith.csproj` from `Services/<Role>` (the
  `appsettings*.json` of the role and the coordinator `config.*.json`); a missing file throws.
- Routing: the Domains of `backend` in Coolify stay empty; the compose carries the Traefik routers for meta, game and
  console (`mines-leader-production`, let's encrypt).
- Telemetry: one process-wide provider (`SERVICE_NAME=mines-leader`), logs per role; metrics off as in the services
  compose.
- The console sets a fixed DataProtection application name (`mines-leader-console`) and both composes mount the same
  `console-keys` volume, so the cookies survive a switch between the modes.
- `DOTNET_gcServer=0`, `stop_grace_period: 30s` (the runner stops every host and exits 0).
- The registry (`tools/framework/deploy/registry.json`) has `mode: monolith` and `compose.services` / `compose.monolith`.

## Coolify application configuration

See `backend/Tools/deploy/COOLIFY.md` for the full runbook. One-liner summary:

- Build Pack: `Docker Compose`
- Base Directory: `/backend/Tools/deploy`
- Docker Compose Location: `/docker-compose.yaml`
- Custom Docker Options: empty (no `--privileged`)
- Domains: per-service in UI (one port each, no `:port` needed)
- Env vars: the set above, secrets marked
- Resource Postgres: same Project/Environment as the App, Coolify-managed

## Health endpoints

`ServiceDefaultsExtensions.MapDefaultEndpoints` exposes three routes on every service, available in every environment (not just Development):

- `/health` — summary of all checks
- `/alive` — tag `live`, Kestrel heartbeat
- `/ready` — tag `ready`, includes Orleans startup checks

Checks registered:

- `OrleansReadyHealthCheck` (all services) — pass when `IServiceLoopObserver.IsOrleansStarted`
- `CoordinatorReadyHealthCheck` (coordinator only) — pass when `IDeployContext.DeployId != Guid.Empty`

Console has an auth middleware that redirects everything except `/login` and `/_/css/*` to the login screen. Explicit allowlist was added for `/health`, `/alive`, `/ready` — without it Docker healthcheck saw 302 redirects and marked the container unhealthy.

## Resources tab: historical, the dashboard is gone (0.18.0)

The standalone Aspire dashboard left the deploy in the framework release 0.18.0 (it kept its telemetry in memory without a
limit; the project now exports into the observability stack of the host). This section is kept for the reasons below only.

Aspire's standalone dashboard only shows telemetry (Structured logs / Traces / Metrics) by default — the Resources tab stays empty unless `DASHBOARD__RESOURCESERVICECLIENT__URL` points at a gRPC server implementing the Aspire resource service contract.

We used to ship one: a `resource-service` container built straight from `https://github.com/noncasted/Aspire.ResourceServer.Standalone` (fork of the MIT-licensed `kiapanahi/...`) pinned by commit SHA, mounting `/var/run/docker.sock:ro`.

It is gone. Reasons:

- The remote git build context made **every** deploy depend on GitHub being reachable and willing to serve an anonymous fetch from the VPS IP. When GitHub answered 401 (rate limit / abuse heuristics) BuildKit died with `could not read Username for 'https://github.com'` and the whole compose build — app services included — failed. That took prod deploys down for a cosmetic tab.
- The tab is cosmetic: `docker ps` / `docker logs` on the VPS and Coolify's own UI cover the same ground, and the telemetry surfaces we actually use ride OTLP.
- Keeping the fork alive cost real maintenance (see the resource-service entries in DEPLOY_TROUBLESHOOTING.md: net10 `CS0718`, `NU1902`, log lookup by service label, image tag drift).

If the Resources tab is ever wanted back, do **not** reintroduce a remote git build context — build the fork once, push the image to a registry, and reference it by tag from compose.

## Memory footprint (apples to apples)

| | AppHost DinD era | Coolify Compose (idle) | Coolify Compose (silo benchmarks running) |
|---|---|---|---|
| 5 game services | 870 MB Debug | 576 MiB Release | 940 MiB Release |
| └── of which silo | — | 113 MiB | **531 MiB** ← benchmark-driven grain caches |
| Aspire host + dashboard + dcp + 6× dotnet run | ~1.6 GB | — | — |
| aspire-dashboard (removed in 0.18.0) | — | 156 MiB | 197 MiB |
| observability stack (otlp + victorialogs + victoriatraces, shared by the host) | — | ~32 MiB | ~32 MiB |
| pgbouncer | 3 MB | 1.7 MiB | 1.9 MiB |
| migrator (runs then exits) | N/A | 0 MiB | 0 MiB |
| **Total project footprint** | ~2.47 GB | **~734 MiB** | ~1.14 GiB |

Measured on the production VPS via `docker stats --no-stream` filtering by `zufqewcez1k024uw3hnzspzp` prefix.

The "benchmarks running" column is taken with the silo bench harness actively driving grains; expect silo to fall back to ~120 MiB and total to ~750 MiB once benchmarks stop. If silo stays above ~200 MiB at idle, that is a real leak worth investigating, not a benchmark artefact.

Coolify itself adds ~660 MiB (orchestrator + db + redis + proxy + sentinel + realtime) on top of any project. Sized for the 11 GiB VPS, it leaves ~9 GiB for application workloads.

## Deploy pipeline timing

| Stage | Warm | Cold |
|---|---|---|
| git clone | 5-10s | 5-10s |
| app build (restore + publish-all + 6 runtime stages) | ~30-60s | ~2m |
| Stop old + start new containers | ~10s | ~10s |
| Healthchecks (interval 2s) until all healthy | ~10-15s | ~15-20s |
| **Total** | **~1m-1m30s** | **~2m30s-3m** |

Floors are diminishing-returns territory; below ~1 min you would have to cut the apt-get curl install by baking curl into a shared base image, or switch the healthcheck to a dotnet-only probe. Not worth doing unless deploys become multi-per-hour.
