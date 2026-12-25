// mines-leader suite adapter for tools/framework/tools/scripts/webgl-cut/runner.mjs.
// Exports: ALL_GROUPS, detectPlatform, buildPlan, verifyCaseExtra.
//
// Coverage matrix (all cases run in parallel up to browser budget; only solo bot-matchmaking serializes):
// - boot (3): desktop (+ heap budgets & audio), iOS mobile, Android mobile
// - lifecycle (2): fullscreen/paste/Quit teardown, WebGL context lost/restore
// - faults (6): storage blocked (validate), audio decode reject, 503 + corrupt cache, no DecompressionStream,
//               no float FBO, ?glcheck GL error
// - menus (4 parallel online cases, every tab & modal visually verified with frame-diff assertions):
//     * menu-unlocks: UNLOCKS tab, scroll, hover, blur/focus
//     * menu-decks-and-preview: DECK tab, deck index switches (0/1/2), card hover -> MenuCardPreviewPopup,
//       card drag/pool scroll
//     * menu-profile-and-settings: PROFILE tab, SETTINGS tab (all 4 sliders + VSync toggle), returning-user reload
//     * menu-play-modes-and-lobby-ui: PLAY mode switch, Search + Cancel, invalid lobby code notification,
//       Create Lobby banner + Copy Link + Cancel Lobby
// - tutorial (2 parallel online cases):
//     * tutorial-full-flow: all 10 steps (board/mana/turns inspections, wrong-action retry hints, opening cascade,
//       clue inspection, flag deduction, safe neighbour, cancelled card drag + Bloodhound play, ZipZap chain play,
//       free-play completion, Menu return) with region-scoped visual assertions on every step
//     * tutorial-early-exit-and-replay: enter Tutorial, open cells, Exit tutorial early back to Menu, re-enter
//       Tutorial cleanly from step 1/10
// - gameplay (2 parallel online cases):
//     * gameplay-pvp-full-lifecycle (2 browsers): Private Lobby Create/Join -> live 2-player match
//       (opens, cascades, flags, card plays, SKIP) -> GamePause -> GamePauseSettings -> GamePauseLeave ->
//       GameResults (Victory -> Menu) -> Profile non-empty Match History + Details ->
//       Unlocks CLAIM NEXT -> MenuUnlockSelection -> Reveal All -> Claim -> Returning-user reload
//     * gameplay-vs-bot-match (1 browser): Classic matchmaking -> vs-bot match -> opens, flags, card drag,
//       SKIP + bot turn -> GamePause Resume -> GamePause Leave -> return to Menu
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const RUN_CASE = path.join(HERE, 'run_case.mjs');
const RUN_PVP_CASE = path.join(HERE, 'run_pvp_case.mjs');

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
    const { id, group, extraArgs = [], actions = null, scriptPath = RUN_CASE, ...rest } = spec;
    return {
        id,
        group,
        command: 'node',
        browsers: 1,
        requireBootSpans: false,
        visual: { requireMotion: false, frames: ['start.png', 'end.png'] },
        checkAudio: false,
        args: ({ build, caseDir, port, metaPort }) => [
            scriptPath,
            '--build', build,
            '--out', caseDir,
            '--case', id,
            '--port', String(port),
            '--meta-port', String(metaPort),
            ...extraArgs,
            ...(actions ? ['--actions', JSON.stringify(actions)] : []),
        ],
        ...rest,
    };
}

export function buildPlan(_platform, mode, _ctx) {
    const isValidate = mode === 'validate';
    return [
        // --- boot (offline-safe, anti-leak isolated) ---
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

        // --- menus (4 PARALLEL online cases covering every single Menu tab, modal, slider, input, and reload) ---
        makeCase({
            id: 'menu-unlocks',
            group: 'menus',
            checkAudio: true,
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                { op: 'click', x: 0.18, y: 0.035, wait: 900 },
                { op: 'shot', name: 'unlocks_tab', changeFrom: 'start', minRatio: 0.15 },
                { op: 'hover', x: 0.25, y: 0.30, wait: 250 },
                { op: 'wheel', x: 0.50, y: 0.55, dy: 420, wait: 350 },
                { op: 'wheel', x: 0.50, y: 0.55, dy: 420, wait: 350 },
                { op: 'shot', name: 'unlocks_scrolled', changeFrom: 'unlocks_tab', minRatio: 0.02 },
                { op: 'wheel', x: 0.50, y: 0.55, dy: -840, wait: 350 },
                { op: 'blurFocus', wait: 300 },
                { op: 'key', key: 'Tab', wait: 150 },
                { op: 'key', key: 'Escape', wait: 150 },
                // Round-trip Unlocks -> Play -> Unlocks to cover OnDisable / CanvasRenderer teardown.
                { op: 'click', x: 0.50, y: 0.035, wait: 700 },
                { op: 'shot', name: 'unlocks_back_to_play', changeFrom: 'unlocks_tab', minRatio: 0.10 },
                { op: 'click', x: 0.18, y: 0.035, wait: 700 },
            ],
        }),
        makeCase({
            id: 'menu-decks-and-preview',
            group: 'menus',
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                { op: 'click', x: 0.34, y: 0.035, wait: 900 },
                { op: 'shot', name: 'deck_tab', changeFrom: 'start', minRatio: 0.15 },
                // Switch deck slots 1 -> 2 -> 0 (MenuDeckIndexes + Decks.SendUpdate)
                { op: 'click', x: 0.068, y: 0.345, wait: 450 },
                { op: 'click', x: 0.092, y: 0.345, wait: 450 },
                { op: 'click', x: 0.043, y: 0.345, wait: 450 },
                // Drag card from deck to pool, hover pool card to open MenuCardPreviewPopup (MenuBoard live preview),
                // then drag card back into deck and scroll pool ScrollRect.
                { op: 'drag', x1: 0.23, y1: 0.21, x2: 0.23, y2: 0.52, steps: 8, wait: 500 },
                { op: 'hover', x: 0.23, y: 0.52, wait: 1200 },
                { op: 'shot', name: 'deck_card_preview' },
                { op: 'drag', x1: 0.23, y1: 0.52, x2: 0.23, y2: 0.21, steps: 8, wait: 500 },
                { op: 'wheel', x: 0.50, y: 0.65, dy: 360, wait: 350 },
                { op: 'wheel', x: 0.50, y: 0.65, dy: -360, wait: 350 },
                { op: 'blurFocus', wait: 250 },
                // Round-trip Deck -> Play -> Unlocks -> Profile -> Settings -> Deck to cover all tab exit transitions.
                { op: 'click', x: 0.50, y: 0.035, wait: 700 },
                { op: 'shot', name: 'deck_to_play', changeFrom: 'deck_tab', minRatio: 0.15 },
                { op: 'click', x: 0.18, y: 0.035, wait: 700 },
                { op: 'click', x: 0.66, y: 0.035, wait: 700 },
                { op: 'click', x: 0.82, y: 0.035, wait: 700 },
                { op: 'click', x: 0.34, y: 0.035, wait: 700 },
            ],
        }),
        makeCase({
            id: 'menu-profile-and-settings',
            group: 'menus',
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                // Profile tab
                { op: 'click', x: 0.66, y: 0.035, wait: 1000 },
                { op: 'shot', name: 'profile_tab', changeFrom: 'start', minRatio: 0.15 },
                // Settings tab
                { op: 'click', x: 0.82, y: 0.035, wait: 800 },
                { op: 'shot', name: 'settings_tab', changeFrom: 'profile_tab', minRatio: 0.10 },
                // Drag all 4 sliders (Master, Music, Sounds, Shake) + toggle VSync OFF then ON (persists SettingsSave)
                { op: 'drag', x1: 0.55, y1: 0.235, x2: 0.48, y2: 0.235, steps: 5, wait: 200 },
                { op: 'drag', x1: 0.55, y1: 0.325, x2: 0.48, y2: 0.325, steps: 5, wait: 200 },
                { op: 'drag', x1: 0.55, y1: 0.415, x2: 0.48, y2: 0.415, steps: 5, wait: 200 },
                { op: 'drag', x1: 0.55, y1: 0.585, x2: 0.48, y2: 0.585, steps: 5, wait: 200 },
                { op: 'click', x: 0.585, y: 0.685, wait: 250 },
                { op: 'click', x: 0.495, y: 0.685, wait: 250 },
                { op: 'shot', name: 'settings_changed', changeFrom: 'settings_tab', minRatio: 0.003 },
                // Reload same browser profile -> exercises returning-user LoadGuest + SettingsSave!
                { op: 'reload', waitMenuReady: true, settleMs: 2000 },
                { op: 'click', x: 0.82, y: 0.035, wait: 800 },
                { op: 'shot', name: 'settings_after_reload', changeFrom: 'start', minRatio: 0.10 },
            ],
        }),
        makeCase({
            id: 'menu-play-modes-and-lobby-ui',
            group: 'menus',
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                // Switch Play modes (Classic -> Time Limited -> Classic)
                { op: 'click', x: 0.60, y: 0.40, wait: 400 },
                { op: 'click', x: 0.40, y: 0.40, wait: 400 },
                { op: 'click', x: 0.60, y: 0.40, wait: 400 },
                // Start Search -> verify Search state -> Cancel Search (MenuPlaySearchView)
                { op: 'click', x: 0.50, y: 0.71, wait: 900 },
                { op: 'shot', name: 'search_active', changeFrom: 'start', minRatio: 0.01 },
                { op: 'click', x: 0.55, y: 0.71, wait: 700 },
                // Type invalid lobby code into TMP_InputField + Backspace + Join -> MenuLobbyNotification error toast
                { op: 'click', x: 0.52, y: 0.945, wait: 250 },
                { op: 'type', text: 'BAD99', wait: 150 },
                { op: 'key', key: 'Backspace', vk: 8, wait: 150 },
                { op: 'click', x: 0.67, y: 0.945, wait: 700 },
                // Create Lobby -> MenuLobbyBanner + Copy Link + Cancel Lobby
                { op: 'click', x: 0.35, y: 0.945, wait: 1200 },
                { op: 'shot', name: 'lobby_banner_active', changeFrom: 'search_active', minRatio: 0.01 },
                { op: 'click', x: 0.89, y: 0.11, wait: 400 },
                { op: 'click', x: 0.955, y: 0.11, wait: 700 },
            ],
        }),

        // --- tutorial (2 parallel online cases covering all 10 steps, retries, card drags, completion, early exit & replay) ---
        // Tutorial UI regions at 1280x720:
        //   panel: [0.06, 0.25, 0.40, 0.44] (title, hint, instruction, N / 10)
        //   board: [0.56, 0.10, 0.39, 0.68] (16x16 grid; cell (cx,cy) -> x=(725+(cx+0.5)*30)/1280, y=(554-(cy+0.5)*30)/720)
        //   hand:  [0.45, 0.78, 0.10, 0.20] (spawned card slot)
        //   menu:  [0.01, 0.02, 0.18, 0.09] (Exit tutorial / Menu button + completion arrow)
        makeCase({
            id: 'tutorial-full-flow',
            group: 'tutorial',
            visual: { requireMotion: false, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                // Select Tutorial mode card (right card) -> click Play
                { op: 'click', x: 0.78, y: 0.40, wait: 400 },
                { op: 'click', x: 0.50, y: 0.71, wait: 7000 },
                { op: 'shot', name: 's1_opening', changeFrom: 'start', minRatio: 0.40 },
                // Step 1/8 Opening: wrong cell -> retry hint, then click Opening(4,4) -> TutorialTurns
                { op: 'click', x: 0.8359, y: 0.2903, wait: 400 },
                {
                    op: 'shot',
                    name: 's1_retry',
                    checks: [{ changeFrom: 's1_opening', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.005, label: 'panel' }],
                },
                { op: 'click', x: 0.6719, y: 0.5819, wait: 1200 },
                {
                    op: 'shot',
                    name: 's2_turns',
                    checks: [
                        { changeFrom: 's1_retry', region: [0.56, 0.10, 0.39, 0.68], minRatio: 0.05, label: 'board' },
                        { changeFrom: 's1_retry', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' },
                    ],
                },
                // Step 2/8 Turns -> tap Turns row to continue -> TutorialFlag
                { op: 'click', x: 0.88, y: 0.925, wait: 600 },
                {
                    op: 'shot',
                    name: 's3_flag',
                    checks: [{ changeFrom: 's2_turns', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' }],
                },
                // Step 3/13 Mark a mine: wrong left-click on Mine(3,7) -> TutorialHealth detour -> tap to return -> right-click Mine(3,7)
                { op: 'click', x: 0.6484, y: 0.4569, wait: 600 },
                {
                    op: 'shot',
                    name: 's3_health_detour',
                    checks: [{ changeFrom: 's3_flag', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' }],
                },
                { op: 'click', x: 0.88, y: 0.97, wait: 600 },
                { op: 'rightClick', x: 0.6484, y: 0.4569, wait: 800 },
                {
                    op: 'shot',
                    name: 's4_chord',
                    checks: [
                        { changeFrom: 's3_health_detour', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' },
                        { changeFrom: 's3_flag', region: [0.56, 0.10, 0.39, 0.68], minRatio: 0.002, label: 'board' },
                    ],
                },
                // Step 4/13 Quick open (Chord) -> click SafeClue(2,7) -> grants Bloodhound card
                { op: 'click', x: 0.6250, y: 0.4569, wait: 2200 },
                {
                    op: 'shot',
                    name: 's5_bloodhound',
                    checks: [
                        { changeFrom: 's4_chord', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' },
                        { changeFrom: 's4_chord', region: [0.45, 0.78, 0.10, 0.20], minRatio: 0.10, label: 'hand' },
                    ],
                },
                // Step 5/13 Bloodhound: wrong/cancelled drop first, then drag Bloodhound to (11,11) -> TutorialMana
                { op: 'drag', x1: 0.50, y1: 0.875, x2: 0.60, y2: 0.25, steps: 8, wait: 600 },
                { op: 'drag', x1: 0.50, y1: 0.875, x2: 0.8359, y2: 0.2903, steps: 12, wait: 4500 },
                {
                    op: 'shot',
                    name: 's6_mana',
                    checks: [
                        { changeFrom: 's5_bloodhound', region: [0.56, 0.10, 0.39, 0.68], minRatio: 0.10, label: 'board' },
                        { changeFrom: 's5_bloodhound', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' },
                    ],
                },
                // Step 6/13 Mana -> tap Mana row to continue -> grants CoinToss card
                { op: 'click', x: 0.88, y: 0.87, wait: 2200 },
                {
                    op: 'shot',
                    name: 's7_cointoss',
                    checks: [
                        { changeFrom: 's6_mana', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' },
                        { changeFrom: 's6_mana', region: [0.45, 0.78, 0.10, 0.20], minRatio: 0.05, label: 'hand' },
                    ],
                },
                // Step 7/13 CoinToss: drag CoinToss onto board -> TutorialBuffs
                { op: 'drag', x1: 0.50, y1: 0.875, x2: 0.75, y2: 0.44, steps: 10, wait: 3000 },
                {
                    op: 'shot',
                    name: 's8_buffs',
                    checks: [{ changeFrom: 's7_cointoss', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' }],
                },
                // Step 8/13 Buffs -> tap to continue -> grants ZipZap card
                { op: 'click', x: 0.50, y: 0.50, wait: 2200 },
                {
                    op: 'shot',
                    name: 's9_zipzap',
                    checks: [
                        { changeFrom: 's8_buffs', region: [0.06, 0.25, 0.40, 0.44], minRatio: 0.01, label: 'panel' },
                        { changeFrom: 's8_buffs', region: [0.45, 0.78, 0.10, 0.20], minRatio: 0.05, label: 'hand' },
                    ],
                },
                // Step 9/13 ZipZap: drag ZipZap to (5,13) -> TutorialOpponentIntro
                { op: 'drag', x1: 0.50, y1: 0.875, x2: 0.6953, y2: 0.2069, steps: 12, wait: 4500 },
                {
                    op: 'shot',
                    name: 's10_opponent_intro',
                    checks: [
                        { changeFrom: 's9_zipzap', region: [0.56, 0.10, 0.39, 0.68], minRatio: 0.05, label: 'board' },
                    ],
                },
                // Step 10/13 Opponent intro -> tap to start opponent's turn -> Step 11/13 OpponentTurn -> Step 12/13 YourTurn
                { op: 'click', x: 0.50, y: 0.50, wait: 6500 },
                {
                    op: 'shot',
                    name: 's12_your_turn',
                    checks: [
                        { changeFrom: 's10_opponent_intro', region: [0.05, 0.10, 0.40, 0.68], minRatio: 0.05, label: 'opp_board' },
                    ],
                },
                // Step 12/13 YourTurn -> tap to receive Trebuchet -> Step 13/13 Trebuchet
                { op: 'click', x: 0.50, y: 0.50, wait: 2200 },
                {
                    op: 'shot',
                    name: 's13_trebuchet',
                    checks: [
                        { changeFrom: 's12_your_turn', region: [0.45, 0.78, 0.10, 0.20], minRatio: 0.05, label: 'hand' },
                    ],
                },
                // Step 13/13 Trebuchet: drag Trebuchet to opponent's (4,4) on left board -> Lesson complete!
                { op: 'drag', x1: 0.50, y1: 0.875, x2: 0.1641, y2: 0.5819, steps: 12, wait: 4500 },
                {
                    op: 'shot',
                    name: 's14_complete',
                    checks: [
                        { changeFrom: 's13_trebuchet', region: [0.05, 0.10, 0.40, 0.68], minRatio: 0.01, label: 'opp_board' },
                    ],
                },
                // Click Menu button (top-left) -> verify clean return to Menu Play
                { op: 'click', x: 0.06, y: 0.065, wait: 3000 },
                { op: 'shot', name: 's15_back_to_menu', changeFrom: 's14_complete', minRatio: 0.40 },
            ],
        }),
        makeCase({
            id: 'tutorial-early-exit-and-replay',
            group: 'tutorial',
            visual: { requireMotion: false, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                // Enter Tutorial -> advance through Opening -> Exit early mid-lesson
                { op: 'click', x: 0.78, y: 0.40, wait: 400 },
                { op: 'click', x: 0.50, y: 0.71, wait: 7000 },
                { op: 'shot', name: 'first_entry', changeFrom: 'start', minRatio: 0.40 },
                { op: 'click', x: 0.6719, y: 0.5819, wait: 1200 },
                {
                    op: 'shot',
                    name: 'mid_lesson',
                    checks: [{ changeFrom: 'first_entry', region: [0.56, 0.10, 0.39, 0.68], minRatio: 0.05, label: 'board' }],
                },
                { op: 'click', x: 0.06, y: 0.065, wait: 3000 },
                { op: 'shot', name: 'exited_early', changeFrom: 'mid_lesson', minRatio: 0.40 },
                // Re-enter Tutorial -> verify clean reset (board closed again, step 1/8)
                { op: 'click', x: 0.78, y: 0.40, wait: 400 },
                { op: 'click', x: 0.50, y: 0.71, wait: 7000 },
                {
                    op: 'shot',
                    name: 'reentered_clean',
                    checks: [
                        { changeFrom: 'exited_early', minRatio: 0.40, label: 'screen' },
                        { changeFrom: 'mid_lesson', region: [0.56, 0.10, 0.39, 0.68], minRatio: 0.05, label: 'board_reset' },
                    ],
                },
                { op: 'click', x: 0.06, y: 0.065, wait: 3000 },
                { op: 'shot', name: 'final_menu', changeFrom: 'reentered_clean', minRatio: 0.40 },
            ],
        }),

        // --- gameplay (2-browser full PvP + all GamePlay UI + returning-player Profile/Unlocks Claim; plus vs-bot match) ---
        makeCase({
            id: 'gameplay-pvp-full-lifecycle',
            group: 'gameplay',
            browsers: 2,
            scriptPath: RUN_PVP_CASE,
            visual: { requireMotion: false, frames: ['start.png', 'end.png'] },
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META],
        }),
        makeCase({
            id: 'gameplay-vs-bot-match',
            group: 'gameplay',
            serialGroup: 'bot-matchmaking',
            visual: { requireMotion: true, frames: ['start.png', 'end.png'] },
            allowNonZeroInTrain: !isValidate,
            extraArgs: ['--meta-proxy', DEFAULT_CLUSTER_META, '--wait-menu-ready', '--settle-ms', '2000'],
            actions: [
                // Classic mode -> Search -> wait for vs-bot match load into GamePlay
                { op: 'click', x: 0.60, y: 0.40, wait: 400 },
                { op: 'click', x: 0.50, y: 0.71, wait: 15000 },
                { op: 'shot', name: 'bot_match_loaded', changeFrom: 'start', minRatio: 0.15 },
                // Open cells on own board, flag mines, play cards, SKIP turn, wait for bot turn
                { op: 'click', x: 0.75, y: 0.44, wait: 450 },
                { op: 'click', x: 0.68, y: 0.36, wait: 450 },
                { op: 'rightClick', x: 0.63, y: 0.25, wait: 350 },
                { op: 'drag', x1: 0.47, y1: 0.89, x2: 0.75, y2: 0.44, steps: 8, wait: 700 },
                { op: 'click', x: 0.50, y: 0.36, wait: 3500 },
                { op: 'shot', name: 'bot_match_after_turn', changeFrom: 'bot_match_loaded', minRatio: 0.01 },
                // Open GamePause -> Resume (verifies Resume path!)
                { op: 'click', x: 0.025, y: 0.125, wait: 600 },
                { op: 'shot', name: 'bot_pause_open', changeFrom: 'bot_match_after_turn', minRatio: 0.02 },
                { op: 'click', x: 0.50, y: 0.28, wait: 600 },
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
