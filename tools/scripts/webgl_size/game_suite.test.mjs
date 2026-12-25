import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import { ALL_GROUPS, buildPlan, detectPlatform, verifyCaseExtra } from './game_suite.mjs';

test('ALL_GROUPS and buildPlan cover mandatory boot, lifecycle, faults, and online groups', () => {
    for (const required of ['boot', 'lifecycle', 'faults', 'menus', 'tutorial', 'gameplay']) {
        assert.ok(ALL_GROUPS.includes(required), `missing group ${required}`);
    }
    const plan = buildPlan('web', 'validate', { build: '/tmp/build', root: '/tmp' });
    const ids = new Set(plan.map((c) => c.id));
    for (const mandatory of [
        'boot-desktop',
        'boot-mobile-ios',
        'boot-mobile-android',
        'lifecycle-fullscreen-paste-quit',
        'lifecycle-context-lost',
        'fault-storage-blocked',
        'fault-audio-decode-reject',
        'fault-bundle-503-corrupt-cache',
        'fault-no-decompression-stream',
        'fault-gl-no-float-ext',
        'fault-glcheck-error',
        'menu-unlocks',
        'menu-decks-and-preview',
        'menu-profile-and-settings',
        'menu-play-modes-and-lobby-ui',
        'tutorial-full-flow',
        'tutorial-early-exit-and-replay',
        'gameplay-pvp-full-lifecycle',
        'gameplay-vs-bot-match',
    ]) {
        assert.ok(ids.has(mandatory), `missing mandatory case ${mandatory}`);
    }
    const pvp = plan.find((c) => c.id === 'gameplay-pvp-full-lifecycle');
    assert.equal(pvp.browsers, 2);
    for (const menuCase of plan.filter((c) => c.group === 'menus')) {
        assert.equal(menuCase.serialGroup, undefined, `${menuCase.id} must run in parallel`);
    }
    const desktop = plan.find((c) => c.id === 'boot-desktop');
    assert.ok(typeof desktop.maxWasmMB === 'number' && desktop.maxWasmMB > 0);
    assert.ok(typeof desktop.maxWasmUsedMB === 'number' && desktop.maxWasmUsedMB > 0);
});

test('detectPlatform defaults to web for mines-leader index.html', () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'mines-platform-'));
    try {
        fs.writeFileSync(path.join(dir, 'index.html'), '<html><title>Mines Leader</title></html>');
        assert.equal(detectPlatform(dir), 'web');
    } finally {
        fs.rmSync(dir, { recursive: true, force: true });
    }
});

test('verifyCaseExtra catches missing bundles, network leaks, and GL_INVALID_FRAMEBUFFER_OPERATION', () => {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'mines-extra-'));
    try {
        const consolePath = path.join(dir, 'console.txt');
        fs.writeFileSync(consolePath, 'WebGL: GL_INVALID_FRAMEBUFFER_OPERATION\n');

        const bootFail = verifyCaseExtra(
            { id: 'boot-desktop', group: 'boot' },
            dir,
            { run: { unityReady: true, network: { bundleRequests: [], leaks: [] } }, consoles: [] }
        );
        assert.ok(bootFail.some((r) => r.includes('Zero StreamingAssets/Content bundle requests')));

        const leakFail = verifyCaseExtra(
            { id: 'boot-desktop', group: 'boot' },
            dir,
            {
                run: {
                    unityReady: true,
                    network: { bundleRequests: ['/StreamingAssets/Content/Menu.abc.bundle.gz'], leaks: ['HTTP 200 from meta.minesleader.xyz'] },
                },
                consoles: [],
            }
        );
        assert.ok(leakFail.some((r) => r.includes('Network leaks detected')));

        const fboFail = verifyCaseExtra(
            { id: 'fault-gl-no-float-ext', group: 'faults' },
            dir,
            { run: { unityReady: true, network: { bundleRequests: [], leaks: [] } }, consoles: [consolePath] }
        );
        assert.ok(fboFail.some((r) => r.includes('GL_INVALID_FRAMEBUFFER_OPERATION')));
    } finally {
        fs.rmSync(dir, { recursive: true, force: true });
    }
});
