// mines-leader suite adapter for tools/framework/tools/scripts/webgl-cut/runner.mjs.
// Exports: ALL_GROUPS, detectPlatform, buildPlan, verifyCaseExtra.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RUN_CASE = path.join(HERE, 'run_case.mjs');

export const ALL_GROUPS = ['boot', 'lifecycle', 'faults', 'menus', 'tutorial', 'gameplay'];

const DEFAULT_CLUSTER_META = process.env.MINES_CLUSTER_META || 'http://127.0.0.1:7301';

// Cold-boot WASM heap guardrails (measured on Unity 7000.0.0b1 packed build: total=166.06 MB, used=65.78 MB).
const MAX_WASM_TOTAL_MB = 180;
const MAX_WASM_USED_MB = 100;

export function detectPlatform(buildDir) {
    const htmlPath = path.join(buildDir, 'index.html');
    if (fs.existsSync(htmlPath)) {
        const html = fs.readFileSync(htmlPath, 'utf8');
        if (html.includes('content="crazygames"')) return 'crazygames';
        if (html.includes('telegram-web-app.js')) return 'telegram';
    }
    return 'web';
}

function makeCase(spec) {
    const { id, group, extraArgs = [], ...rest } = spec;
    return {
        id,
        group,
        command: 'node',
        browsers: 1,
        // mines-leader's index.html emits 'Unity loader' / 'Unity instance' spans (checked in verifyCaseExtra)
        // rather than the custom 'Unity: framework to preRun' spans expected by runner.mjs's built-in check.
        requireBootSpans: false,
        visual: { requireMotion: false, frames: ['start.png', 'end.png'] },
        checkAudio: false,
        args: ({ build, caseDir, port, metaPort }) => [
            RUN_CASE,
            '--build', build,
            '--out', caseDir,
            '--case', id,
            '--port', String(port),
            '--meta-port', String(metaPort),
            ...extraArgs,
        ],
        ...rest,
    };
}

export function buildPlan(_platform, mode, _ctx) {
    const isValidate = mode === 'validate';
    return [
        // --- boot (offline-safe, anti-leak isolated) ---
        // Offline runs refuse wss://meta.minesleader.xyz by design; JsWebSocketCallbacks logs OnError to console.error
        // and the pixel-art loading cover stays up until MetaLoop authorizes, so visual frame checks run on online cases.
        makeCase({
            id: 'boot-desktop',
            group: 'boot',
            allowConsoleError: true,
            visual: false,
            checkAudio: true,
            maxWasmMB: MAX_WASM_TOTAL_MB,
            maxWasmUsedMB: MAX_WASM_USED_MB,
            extraArgs: ['--settle-ms', '4000'],
        }),
        makeCase({
            id: 'boot-mobile-ios',
            group: 'boot',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--mobile', 'ios', '--settle-ms', '3500'],
        }),
        makeCase({
            id: 'boot-mobile-android',
            group: 'boot',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--mobile', 'android', '--settle-ms', '3500'],
        }),

        // --- lifecycle (exports, fullscreen, Ctrl+V paste, Quit teardown, context loss) ---
        makeCase({
            id: 'lifecycle-fullscreen-paste-quit',
            group: 'lifecycle',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--lifecycle-ops', '--settle-ms', '3000'],
        }),
        makeCase({
            id: 'lifecycle-context-lost',
            group: 'lifecycle',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--lose-context', '--settle-ms', '3000'],
        }),

        // --- faults (WEBGL_CRASH_CATALOG.md §7 mandatory fault-injection matrix) ---
        // fault-storage-blocked verifies harden.py's loader.js guard, which is applied after training on cut rounds.
        ...(isValidate
            ? [
                makeCase({
                    id: 'fault-storage-blocked',
                    group: 'faults',
                    allowConsoleError: true,
                    visual: false,
                    extraArgs: ['--block-storage', '--settle-ms', '3500'],
                }),
            ]
            : []),
        makeCase({
            id: 'fault-audio-decode-reject',
            group: 'faults',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--fail-audio-decode', '--settle-ms', '3500'],
        }),
        makeCase({
            id: 'fault-bundle-503-corrupt-cache',
            group: 'faults',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--corrupt-cache', '--bundle-503-once', 'Menu.', '--settle-ms', '5000'],
        }),
        makeCase({
            id: 'fault-no-decompression-stream',
            group: 'faults',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--no-decompression-stream', '--settle-ms', '4500'],
        }),
        makeCase({
            id: 'fault-gl-no-float-ext',
            group: 'faults',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--no-float-fbo', '--settle-ms', '3500'],
        }),
        makeCase({
            id: 'fault-glcheck-error',
            group: 'faults',
            allowConsoleError: true,
            visual: false,
            extraArgs: ['--glcheck', '--settle-ms', '3500'],
        }),

        // --- menus (requires local Aspire MetaGateway at MINES_CLUSTER_META / 127.0.0.1:7301) ---
        makeCase({
            id: 'menus-navigation-and-audio',
            group: 'menus',
            serialGroup: 'cluster-menu',
            checkAudio: true,
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            extraArgs: [
                '--meta-proxy', DEFAULT_CLUSTER_META,
                '--wait-menu-ready',
                '--settle-ms', '2500',
                // Click through top navigation bar tabs (Unlocks, Profile, Settings, Deck),
                // then fire blur/focus, wheel scroll, drag, keyboard nav, and TMP_InputField typing.
                '--clicks', '0.24,0.035,900;0.63,0.035,900;0.76,0.035,900;0.37,0.035,1000',
                '--interactive-events',
            ],
        }),

        // --- tutorial (loads GamePlay + GamePlayViews + GamePlay.scenes lazy bundles) ---
        makeCase({
            id: 'tutorial-load-and-board',
            group: 'tutorial',
            serialGroup: 'cluster-tutorial',
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            extraArgs: [
                '--meta-proxy', DEFAULT_CLUSTER_META,
                '--wait-menu-ready',
                '--settle-ms', '2500',
                // Click Tutorial button, wait for Tutorial scene load, then interact with board cells.
                '--clicks', '0.50,0.825,3500;0.50,0.50,900;0.45,0.45,900',
            ],
        }),

        // --- gameplay (lobby + matchmaking UI path against local cluster) ---
        makeCase({
            id: 'gameplay-matchmaking-and-lobby',
            group: 'gameplay',
            serialGroup: 'matchmaking',
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            allowNonZeroInTrain: !isValidate,
            extraArgs: [
                '--meta-proxy', DEFAULT_CLUSTER_META,
                '--wait-menu-ready',
                '--settle-ms', '2500',
                // Select Classic mode, start matchmaking search, wait for vs-bot match load into GamePlay, then click board cells.
                '--clicks', '0.58,0.40,600;0.50,0.71,16000;0.50,0.50,1200;0.45,0.45,1000',
            ],
        }),
    ];
}

export function verifyCaseExtra(item, caseDir, { run, consoles }) {
    const reasons = [];
    if (!run) {
        reasons.push('Missing run.json telemetry output');
        return reasons;
    }
    if (!run.unityReady) {
        reasons.push('Unity instance did not become ready');
    }
    if (run.network?.leaks?.length > 0) {
        reasons.push(`Network leaks detected: ${run.network.leaks.join(', ')}`);
    }
    const startupPath = path.join(caseDir, 'startup.json');
    if (fs.existsSync(startupPath)) {
        const spans = JSON.parse(fs.readFileSync(startupPath, 'utf8'));
        const names = new Set(spans.map((s) => s.name));
        for (const reqSpan of ['Unity loader', 'Unity instance']) {
            const found = spans.find((s) => s.name === reqSpan);
            if (!found || !(found.end >= found.start)) {
                reasons.push(`Missing or unclosed startup span '${reqSpan}'`);
            }
        }
        if (names.has('Unity instance failed')) {
            reasons.push('startupTrace recorded Unity instance failed');
        }
    }
    // Verify startup content bundles were actually requested during boot (proves ContentLoader ran).
    const bundles = run.network?.bundleRequests || [];
    if (item.group === 'boot' && bundles.length === 0) {
        reasons.push('Zero StreamingAssets/Content bundle requests observed during boot');
    }
    if (item.id === 'fault-bundle-503-corrupt-cache') {
        const injected = run.network?.injected503 || [];
        if (injected.length === 0) {
            reasons.push('Transient 503 fault was never triggered on a Menu bundle');
        }
    }
    if (item.id === 'fault-gl-no-float-ext') {
        for (const cf of consoles || []) {
            const text = fs.readFileSync(cf, 'utf8');
            if (/GL_INVALID_FRAMEBUFFER_OPERATION/i.test(text)) {
                reasons.push(`GL_INVALID_FRAMEBUFFER_OPERATION in ${path.basename(cf)}`);
            }
        }
    }
    if (item.id === 'lifecycle-fullscreen-paste-quit' && run.extra?.lifecycle?.ok !== true) {
        reasons.push(`Lifecycle operations failed: ${JSON.stringify(run.extra?.lifecycle)}`);
    }
    if (item.id === 'lifecycle-context-lost' && run.extra?.loseContext?.ok !== true) {
        reasons.push(`Context-lost test failed: ${JSON.stringify(run.extra?.loseContext)}`);
    }
    return reasons;
}
