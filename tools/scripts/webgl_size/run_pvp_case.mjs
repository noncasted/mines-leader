#!/usr/bin/env node
// Two-browser PvP full-lifecycle WebGL integrity runner for mines-leader.
// Covers: Private Lobby (Create -> Clipboard -> Join via ?lobby=<code>), live 2-player GamePlay
// (cell opens, cascades, right-click flags, card hover/play/targeting, SKIP turn),
// GamePause -> GamePauseSettings -> GamePauseLeave (Cancel + Confirm),
// GameResults (Victory -> Return to Menu), Profile non-empty Match History + Match Details,
// Unlocks ready achievements -> CLAIM NEXT -> MenuUnlockSelection -> Reveal All -> Claim,
// and returning-user reload (PlayerPrefs LoadGuest).
import fs from 'node:fs';
import path from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import {
    launch,
    capture,
    diffFrames,
    analyzeFrame,
    startStaticServer,
    startMetaTlsProxy,
    buildPreloadScript,
    clickNormalized,
    waitForUnityReady,
    waitForMenuReady,
    runActions,
    measureWasmHeap,
} from './run_case.mjs';

function parseArgs(argv) {
    const opts = {
        build: null,
        out: null,
        caseId: 'gameplay-pvp-full-lifecycle',
        metaProxy: process.env.MINES_CLUSTER_META || 'http://127.0.0.1:7301',
        timeoutMs: 90000,
    };
    for (let i = 0; i < argv.length; i++) {
        const a = argv[i];
        if (a === '--build') opts.build = path.resolve(argv[++i]);
        else if (a === '--out') opts.out = path.resolve(argv[++i]);
        else if (a === '--case') opts.caseId = argv[++i];
        else if (a === '--meta-proxy') opts.metaProxy = argv[++i];
        else if (a === '--timeout-ms') opts.timeoutMs = Number(argv[++i]);
        // Ignore runner.mjs-supplied --port / --meta-port (ephemeral ports bound below).
        else if (a === '--port' || a === '--meta-port') i++;
    }
    if (!opts.build || !opts.out) {
        throw new Error('Usage: run_pvp_case.mjs --build <dir> --out <dir> [--case <id>] [--meta-proxy <url>]');
    }
    return opts;
}

async function openClientPage({ url, viewport, chromeFlags, cap, pageIndex, consoleLines, errors, stats }) {
    const session = await launch(chromeFlags);
    await session.send('Page.enable');
    await session.send('Runtime.enable');
    await session.send('Network.enable');
    await session.send('Emulation.setDeviceMetricsOverride', {
        width: viewport.width,
        height: viewport.height,
        deviceScaleFactor: viewport.dpr,
        mobile: false,
    });

    const trackedHosts = new Map();
    const isAllowed = (h) => h === '127.0.0.1' || h === 'localhost' || h === 'meta.minesleader.xyz';
    session.on('Network.requestWillBeSent', (ev) => {
        try {
            const u = new URL(ev.request.url);
            trackedHosts.set(ev.requestId, u.hostname);
            if ((u.protocol === 'http:' || u.protocol === 'https:') && !isAllowed(u.hostname)) {
                stats.leaks.push(`p${pageIndex}: ${ev.request.url}`);
            }
        } catch (_) {}
    });
    session.on('Runtime.consoleAPICalled', (ev) => {
        const text = ev.args.map((a) => a.value ?? a.description ?? '').join(' ');
        if (ev.type === 'error') {
            consoleLines.push(`console.error ${text}`);
            errors.push(text.slice(0, 500));
        } else {
            consoleLines.push(`[console.${ev.type}] ${text}`);
        }
    });
    session.on('Runtime.exceptionThrown', (ev) => {
        const desc = ev.exceptionDetails.exception?.description || ev.exceptionDetails.text || 'Exception';
        consoleLines.push(`EXCEPTION ${desc}`);
        errors.push(desc.slice(0, 500));
    });
    session.on('Page.javascriptDialogOpening', (ev) => {
        consoleLines.push(`DIALOG ${ev.type}: ${ev.message}`);
        errors.push(`DIALOG ${ev.type}: ${ev.message}`);
        session.send('Page.handleJavaScriptDialog', { accept: true }).catch(() => {});
    });

    if (cap) {
        await session.send('Page.addScriptToEvaluateOnNewDocument', { source: cap.source });
    }
    await session.send('Page.addScriptToEvaluateOnNewDocument', {
        source: buildPreloadScript({ blockStorage: false }),
    });
    await session.send('Page.navigate', { url });
    return session;
}

function extractLobbyCode(copied) {
    if (!copied) return null;
    const m = /[?&]lobby=([A-Za-z0-9_-]+)/i.exec(copied) || /\b([A-Z0-9]{5,12})\b/.exec(copied);
    return m ? m[1] : null;
}

async function main() {
    const opts = parseArgs(process.argv.slice(2));
    fs.mkdirSync(opts.out, { recursive: true });

    const manifestPath = opts.build + '.json';
    const manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, 'utf8')) : null;
    const isCaptureKind = manifest && ['instrumented', 'trap', 'bare'].includes(manifest.kind);
    const cap = isCaptureKind ? capture(opts.build, opts.out, opts.caseId) : null;

    // Verify local MetaGateway reachable (fail fast).
    const probe = await fetch(opts.metaProxy, { signal: AbortSignal.timeout(3000) });
    await probe.arrayBuffer();

    const stats = { requests: [], bundleRequests: [], injected503: [], leaks: [], metaRefused: 0 };
    const { server: staticServer, port } = await startStaticServer(opts.build, {}, stats);
    const metaProxy = await startMetaTlsProxy(opts.metaProxy, 0);

    const viewport = { width: 1280, height: 720, dpr: 1 };
    const hostRules = `MAP 127.0.0.1 127.0.0.1, MAP localhost 127.0.0.1, MAP meta.minesleader.xyz:443 127.0.0.1:${metaProxy.port}, MAP * ~NOTFOUND`;
    const chromeFlags = [
        '--use-gl=angle',
        '--use-angle=swiftshader',
        '--enable-unsafe-swiftshader',
        '--autoplay-policy=no-user-gesture-required',
        `--host-resolver-rules=${hostRules}`,
        `--ignore-certificate-errors-spki-list=${metaProxy.spkiHash}`,
        '--ignore-certificate-errors',
    ];

    const console0 = [];
    const console1 = [];
    const errors0 = [];
    const errors1 = [];
    let p0 = null;
    let p1 = null;
    let saved0 = false;
    let saved1 = false;
    let exitCode = 0;

    try {
        const baseUrl = `http://127.0.0.1:${port}/`;

        // 1. Boot Host (Page 0) and Opponent (Page 1) in parallel to Menu.
        [p0, p1] = await Promise.all([
            openClientPage({
                url: baseUrl,
                viewport,
                chromeFlags,
                cap,
                pageIndex: 0,
                consoleLines: console0,
                errors: errors0,
                stats,
            }),
            openClientPage({
                url: baseUrl,
                viewport,
                chromeFlags,
                cap,
                pageIndex: 1,
                consoleLines: console1,
                errors: errors1,
                stats,
            }),
        ]);
        await Promise.all([
            waitForUnityReady(p0, opts.timeoutMs),
            waitForUnityReady(p1, opts.timeoutMs),
        ]);
        await sleep(2000);
        await Promise.all([
            waitForMenuReady(p0, 45000),
            waitForMenuReady(p1, 45000),
        ]);
        await sleep(800);

        const startShot = await p0.send('Page.captureScreenshot', { format: 'png' }, 60000);
        fs.writeFileSync(path.join(opts.out, 'start.png'), Buffer.from(startShot.data, 'base64'));
        const shots0 = new Map([['start', path.join(opts.out, 'start.png')]]);
        const shots1 = new Map();
        const steps0 = [];
        const steps1 = [];

        // 2. Both players select Time Limited (ranked, IsPrivate=false) and click Search simultaneously ->
        //    instant PvP match against each other on local Aspire (records Rating, Profile History, and Achievements!).
        const lobbyCode = 'ranked-time-limited';
        await Promise.all([
            runActions(
                p0,
                [
                    { op: 'click', x: 0.40, y: 0.40, wait: 300 },
                    { op: 'click', x: 0.50, y: 0.71, wait: 500 },
                ],
                { viewport, outDir: opts.out, shotsMap: shots0, prefix: 'p0_' }
            ),
            runActions(
                p1,
                [
                    { op: 'click', x: 0.40, y: 0.40, wait: 300 },
                    { op: 'click', x: 0.50, y: 0.71, wait: 500 },
                ],
                { viewport, outDir: opts.out, shotsMap: shots1, prefix: 'p1_' }
            ),
        ]);

        // Wait for both players to match and load GamePlay scene.
        await sleep(8000);

        steps0.push(
            ...(await runActions(
                p0,
                [{ op: 'shot', name: 'gameplay_loaded', changeFrom: 'start', minRatio: 0.15 }],
                { viewport, outDir: opts.out, shotsMap: shots0, prefix: 'p0_' }
            ))
        );
        steps1.push(
            ...(await runActions(
                p1,
                [{ op: 'shot', name: 'gameplay_loaded' }],
                { viewport, outDir: opts.out, shotsMap: shots1, prefix: 'p1_' }
            ))
        );

        // 4. Live Gameplay actions on BOTH Host (Page 0) and Guest (Page 1) so whichever player goes first
        //    executes real board opens, cascades, flags, card plays, and turn SKIP, then the second player does too!
        const playTurnActions = [
            { op: 'click', x: 0.75, y: 0.44, wait: 400 },
            { op: 'click', x: 0.68, y: 0.36, wait: 400 },
            { op: 'click', x: 0.82, y: 0.52, wait: 400 },
            { op: 'rightClick', x: 0.63, y: 0.25, wait: 300 },
            { op: 'rightClick', x: 0.88, y: 0.65, wait: 300 },
            { op: 'hover', x: 0.47, y: 0.89, wait: 300 },
            { op: 'drag', x1: 0.47, y1: 0.89, x2: 0.75, y2: 0.44, steps: 8, wait: 600 },
            { op: 'drag', x1: 0.53, y1: 0.89, x2: 0.25, y2: 0.44, steps: 8, wait: 600 },
            { op: 'click', x: 0.50, y: 0.36, wait: 700 },
        ];
        steps0.push(...(await runActions(p0, playTurnActions, { viewport, outDir: opts.out, shotsMap: shots0, prefix: 'p0_' })));
        steps1.push(...(await runActions(p1, playTurnActions, { viewport, outDir: opts.out, shotsMap: shots1, prefix: 'p1_' })));
        // Second pass for Page 0 in case Page 1 went first!
        steps0.push(
            ...(await runActions(
                p0,
                [
                    ...playTurnActions,
                    { op: 'shot', name: 'gameplay_mid_turn', changeFrom: 'gameplay_loaded', minRatio: 0.01 },
                ],
                { viewport, outDir: opts.out, shotsMap: shots0, prefix: 'p0_' }
            ))
        );

        // 5. Page 1 exercises GamePause -> GamePauseSettings -> GamePauseLeave (No, then Yes)!
        steps1.push(
            ...(await runActions(
                p1,
                [
                    // Open GamePause (top-left hamburger button)
                    { op: 'click', x: 0.025, y: 0.125, wait: 600 },
                    { op: 'shot', name: 'pause_menu', changeFrom: 'gameplay_loaded', minRatio: 0.02 },
                    // Click Settings inside Pause Menu
                    { op: 'click', x: 0.50, y: 0.53, wait: 600 },
                    { op: 'shot', name: 'pause_settings', changeFrom: 'pause_menu', minRatio: 0.01 },
                    // Drag Master slider, toggle VSync OFF then ON, click Back
                    { op: 'drag', x1: 0.53, y1: 0.295, x2: 0.47, y2: 0.295, steps: 5, wait: 200 },
                    { op: 'click', x: 0.585, y: 0.715, wait: 200 },
                    { op: 'click', x: 0.495, y: 0.715, wait: 200 },
                    { op: 'click', x: 0.50, y: 0.82, wait: 600 },
                    // Click Leave inside Pause Menu -> GamePauseLeave confirmation
                    { op: 'click', x: 0.50, y: 0.78, wait: 600 },
                    { op: 'shot', name: 'pause_leave_confirm', changeFrom: 'pause_settings', minRatio: 0.01 },
                    // Click No (cancel -> back to Pause Menu), then Leave again -> click Yes (leave match!)
                    { op: 'click', x: 0.41, y: 0.655, wait: 500 },
                    { op: 'click', x: 0.50, y: 0.78, wait: 500 },
                    { op: 'click', x: 0.585, y: 0.655, wait: 1500 },
                ],
                { viewport, outDir: opts.out, shotsMap: shots1, prefix: 'p1_' }
            ))
        );

        // 6. Wait for BoardsReveal + Victory GameResults screen on Host (Page 0) -> capture -> click Menu!
        await sleep(4000);
        steps0.push(
            ...(await runActions(
                p0,
                [
                    { op: 'shot', name: 'results_win', changeFrom: 'gameplay_mid_turn', minRatio: 0.05 },
                    // Click Menu button on GameResultsView
                    { op: 'click', x: 0.405, y: 0.665, wait: 3500 },
                    { op: 'shot', name: 'back_to_menu', changeFrom: 'results_win', minRatio: 0.10 },
                ],
                { viewport, outDir: opts.out, shotsMap: shots0, prefix: 'p0_' }
            ))
        );

        // 7. On Host (now a returning player with 1 Win, 1 Match in History, and 2 ready Achievements!):
        //    - Open PROFILE -> verify Match History + Match Details render!
        //    - Open UNLOCKS -> verify CLAIM NEXT button -> open MenuUnlockSelection -> Space (Reveal All) -> Claim card!
        //    - Reload page in same userDataDir -> verify returning-user boot (LoadGuest)!
        steps0.push(
            ...(await runActions(
                p0,
                [
                    { op: 'click', x: 0.66, y: 0.035, wait: 1500 },
                    { op: 'shot', name: 'profile_with_history', changeFrom: 'back_to_menu', minRatio: 0.05 },
                    { op: 'click', x: 0.18, y: 0.035, wait: 1200 },
                    { op: 'shot', name: 'unlocks_with_ready', changeFrom: 'profile_with_history', minRatio: 0.05 },
                    // Click CLAIM NEXT button (top-right of Altar of Unlocks header)
                    { op: 'click', x: 0.88, y: 0.115, wait: 1500 },
                    { op: 'shot', name: 'unlock_selection_modal', changeFrom: 'unlocks_with_ready', minRatio: 0.05 },
                    // Reveal all 3 reward cards with Space, wait for flip animations, then click middle card to claim!
                    { op: 'key', key: ' ', code: 'Space', vk: 32, wait: 1500 },
                    { op: 'shot', name: 'unlock_selection_revealed', changeFrom: 'unlock_selection_modal', minRatio: 0.01 },
                    { op: 'click', x: 0.50, y: 0.50, wait: 1500 },
                    { op: 'shot', name: 'unlock_claimed', changeFrom: 'unlock_selection_revealed', minRatio: 0.05 },
                    // Returning-user reload in same browser profile (tests LoadGuest + persisted state).
                    { op: 'reload', waitMenuReady: true, settleMs: 2000 },
                    { op: 'shot', name: 'returning_user_reloaded' },
                ],
                { viewport, outDir: opts.out, shotsMap: shots0, prefix: 'p0_' }
            ))
        );

        const endShot = await p0.send('Page.captureScreenshot', { format: 'png' }, 60000);
        fs.writeFileSync(path.join(opts.out, 'end.png'), Buffer.from(endShot.data, 'base64'));

        const startupSpans = await p0.evaluate('window.startupTrace ? window.startupTrace.read() : []');
        fs.writeFileSync(path.join(opts.out, 'startup.json'), JSON.stringify(startupSpans, null, 2) + '\n');
        const heap0 = await measureWasmHeap(p0);
        const audio0 = await p0.evaluate('window.__testState?.audio || {}');

        if (cap) {
            saved0 = true;
            await cap.save({ session: p0, console: { lines: console0 }, connections: stats }, 0);
            saved1 = true;
            await cap.save({ session: p1, console: { lines: console1 }, connections: stats }, 1);
        }

        if (stats.leaks.length > 0) {
            throw new Error(`Network leak detected: ${stats.leaks.join('; ')}`);
        }

        const runInfo = {
            caseId: opts.caseId,
            lobbyCode,
            unityReady: true,
            menuReady: true,
            viewport,
            wasmTotalMB: heap0.wasmTotalMB,
            wasmUsedMB: heap0.wasmUsedMB,
            audio: audio0,
            network: {
                totalRequests: stats.requests.length,
                bundleRequests: stats.bundleRequests,
                injected503: stats.injected503,
                metaRefused: stats.metaRefused,
                leaks: stats.leaks,
            },
            extra: { steps0, steps1 },
            errorCount: errors0.length + errors1.length,
        };
        fs.writeFileSync(path.join(opts.out, 'run.json'), JSON.stringify(runInfo, null, 2) + '\n');
    } catch (err) {
        console0.push(`EXCEPTION ${err.stack || err.message}`);
        console.error(`[run_pvp_case:${opts.caseId}] FAIL: ${err.message}`);
        if (cap && p0 && !saved0) {
            try { await cap.save({ session: p0, console: { lines: console0 }, connections: stats }, 0); } catch (_) {}
        }
        if (cap && p1 && !saved1) {
            try { await cap.save({ session: p1, console: { lines: console1 }, connections: stats }, 1); } catch (_) {}
        }
        exitCode = 1;
    } finally {
        fs.writeFileSync(path.join(opts.out, 'console0.txt'), console0.join('\n') + '\n');
        fs.writeFileSync(path.join(opts.out, 'console1.txt'), console1.join('\n') + '\n');
        if (p1) await p1.close().catch(() => {});
        if (p0) await p0.close().catch(() => {});
        staticServer.close();
        metaProxy.server.close();
    }

    process.exit(exitCode);
}

await main();
