#!/usr/bin/env node
// Headless Chromium CDP integrity runner for mines-leader WebGL builds.
// Compatible with tools/framework/tools/scripts/webgl-cut/runner.mjs (train + validate)
// and also runnable directly against any unmanifested WebGL build (e.g. builds/baseline-7b1).
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import https from 'node:https';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { setTimeout as sleep } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../..');
const { launch } = await import(path.join(ROOT, 'tools/framework/tools/scripts/web-bench/stand/cdp.mjs'));
const { summarizeFrameTimes } = await import(path.join(ROOT, 'tools/framework/tools/scripts/web-bench/stand/metrics.mjs'));
const { capture } = await import(path.join(ROOT, 'tools/framework/tools/scripts/webgl-cut/capture.mjs'));
const { decodePng, diffFrames, analyzeFrame } = await import(path.join(ROOT, 'tools/framework/tools/scripts/webgl-cut/visual.mjs'));

function diffRegion(pngPathA, pngPathB, region) {
    if (!region) return diffFrames(pngPathA, pngPathB);
    const a = decodePng(fs.readFileSync(pngPathA));
    const b = decodePng(fs.readFileSync(pngPathB));
    if (a.width !== b.width || a.height !== b.height)
        return { resized: true, changedRatio: 1, meanAbsDiff: 255 };
    const [rx, ry, rw, rh] = region;
    const x0 = Math.max(0, Math.floor(rx * a.width));
    const y0 = Math.max(0, Math.floor(ry * a.height));
    const x1 = Math.min(a.width, Math.ceil((rx + rw) * a.width));
    const y1 = Math.min(a.height, Math.ceil((ry + rh) * a.height));
    let count = 0;
    let changed = 0;
    let totalDiff = 0;
    for (let y = y0; y < y1; y += 2) {
        for (let x = x0; x < x1; x += 2) {
            const i = (y * a.width + x) * 4;
            const d = (Math.abs(a.rgba[i] - b.rgba[i]) +
                       Math.abs(a.rgba[i + 1] - b.rgba[i + 1]) +
                       Math.abs(a.rgba[i + 2] - b.rgba[i + 2])) / 3;
            totalDiff += d;
            if (d > 8) changed++;
            count++;
        }
    }
    return {
        resized: false,
        changedRatio: +(changed / Math.max(1, count)).toFixed(4),
        meanAbsDiff: +(totalDiff / Math.max(1, count)).toFixed(2),
    };
}

const MIME_TYPES = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'application/javascript; charset=utf-8',
    '.wasm': 'application/wasm',
    '.data': 'application/octet-stream',
    '.json': 'application/json; charset=utf-8',
    '.css': 'text/css; charset=utf-8',
    '.png': 'image/png',
    '.ico': 'image/x-icon',
    '.bundle': 'application/octet-stream',
    '.gz': 'application/octet-stream',
};

const MOBILE_PRESETS = {
    ios: {
        userAgent:
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1',
        width: 390,
        height: 844,
        dpr: 2,
    },
    android: {
        userAgent:
            'Mozilla/5.0 (Linux; Android 13; 23053RN02Y) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.122 Mobile Safari/537.36',
        width: 412,
        height: 915,
        dpr: 2.75,
    },
};

function parseArgs(argv) {
    const opts = {
        build: null,
        out: null,
        caseId: 'boot-desktop',
        port: Number(process.env.SIZE_PORT || 0),
        metaPort: 0,
        timeoutMs: 90000,
        settleMs: 3500,
        mobile: null,
        blockStorage: false,
        failAudioDecode: false,
        noDecompressionStream: false,
        bundle503Once: null,
        corruptCache: false,
        noFloatFbo: false,
        glcheck: false,
        loseContext: false,
        lifecycleOps: false,
        interactiveEvents: false,
        metaProxy: null,
        waitMenuReady: false,
        clickSequence: null,
        actionsJson: null,
        query: '',
        noLeakCheck: false,
    };
    for (let i = 0; i < argv.length; i++) {
        const a = argv[i];
        if (a === '--build') opts.build = path.resolve(argv[++i]);
        else if (a === '--out') opts.out = path.resolve(argv[++i]);
        else if (a === '--case') opts.caseId = argv[++i];
        else if (a === '--port') opts.port = Number(argv[++i]);
        else if (a === '--meta-port') opts.metaPort = Number(argv[++i]);
        else if (a === '--timeout-ms') opts.timeoutMs = Number(argv[++i]);
        else if (a === '--settle-ms') opts.settleMs = Number(argv[++i]);
        else if (a === '--mobile') opts.mobile = argv[++i];
        else if (a === '--block-storage') opts.blockStorage = true;
        else if (a === '--fail-audio-decode') opts.failAudioDecode = true;
        else if (a === '--no-decompression-stream') opts.noDecompressionStream = true;
        else if (a === '--bundle-503-once') opts.bundle503Once = argv[++i];
        else if (a === '--corrupt-cache') opts.corruptCache = true;
        else if (a === '--no-float-fbo') opts.noFloatFbo = true;
        else if (a === '--glcheck') opts.glcheck = true;
        else if (a === '--lose-context') opts.loseContext = true;
        else if (a === '--lifecycle-ops') opts.lifecycleOps = true;
        else if (a === '--interactive-events') opts.interactiveEvents = true;
        else if (a === '--meta-proxy') opts.metaProxy = argv[++i];
        else if (a === '--wait-menu-ready') opts.waitMenuReady = true;
        else if (a === '--clicks') opts.clickSequence = argv[++i];
        else if (a === '--actions') opts.actionsJson = argv[++i];
        else if (a === '--query') opts.query = argv[++i];
        else throw new Error(`Unknown argument: ${a}`);
    }
    if (!opts.build || !opts.out)
        throw new Error('Usage: run_case.mjs --build <dir> --out <dir> [--case <id>] [fault/lifecycle flags]');
    return opts;
}

function ensureSelfSignedCert(host) {
    const base = process.env.DEVICE_LAB_HOME || path.join(os.homedir(), '.local/share/device-lab');
    const dir = path.join(base, 'certs', host);
    const cert = path.join(dir, 'cert.pem');
    const key = path.join(dir, 'key.pem');
    if (!fs.existsSync(cert) || !fs.existsSync(key)) {
        fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
        execFileSync(
            'openssl',
            [
                'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '3650',
                '-subj', `/CN=${host}`,
                '-addext', `subjectAltName=DNS:${host}`,
                '-keyout', key,
                '-out', cert,
            ],
            { stdio: 'ignore' }
        );
        fs.chmodSync(key, 0o600);
    }
    const pubDer = execFileSync('openssl', ['x509', '-in', cert, '-pubkey', '-noout']);
    const spkiDer = execFileSync('openssl', ['pkey', '-pubin', '-outform', 'DER'], { input: pubDer });
    const spkiHash = execFileSync('openssl', ['dgst', '-sha256', '-binary'], { input: spkiDer }).toString('base64');
    return { cert: fs.readFileSync(cert), key: fs.readFileSync(key), spkiHash };
}

function startStaticServer(buildDir, opts, stats) {
    const failedOnce = new Set();
    const server = http.createServer((req, res) => {
        const reqPath = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
        stats.requests.push(reqPath);
        if (reqPath.startsWith('/StreamingAssets/Content/')) {
            stats.bundleRequests.push(reqPath);
            if (opts.bundle503Once && reqPath.includes(opts.bundle503Once) && !failedOnce.has(reqPath)) {
                failedOnce.add(reqPath);
                stats.injected503.push(reqPath);
                res.writeHead(503, { 'Cache-Control': 'no-store' });
                res.end('Injected transient 503');
                return;
            }
        }
        const rel = reqPath === '/' ? 'index.html' : reqPath.replace(/^\/+/, '');
        const filePath = path.resolve(buildDir, rel);
        if (!filePath.startsWith(buildDir) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
            res.writeHead(404).end();
            return;
        }
        const stat = fs.statSync(filePath);
        const headers = {
            'Cache-Control': 'no-store',
            'Content-Length': String(stat.size),
        };
        let contentName = filePath;
        // Match client/deploy/nginx.conf exactly:
        // - *.br payloads get Content-Encoding: br
        // - /StreamingAssets/Content/*.bundle.gz go raw WITHOUT Content-Encoding (WebContentFetch unpacks them itself)
        if (contentName.endsWith('.br')) {
            headers['Content-Encoding'] = 'br';
            contentName = contentName.slice(0, -3);
        }
        headers['Content-Type'] = MIME_TYPES[path.extname(contentName)] || 'application/octet-stream';
        res.writeHead(200, headers);
        fs.createReadStream(filePath).pipe(res);
    });
    return new Promise((resolve, reject) => {
        server.on('error', reject);
        // Always bind an ephemeral port (0) to eliminate EADDRINUSE across parallel retries.
        server.listen(0, '127.0.0.1', () => resolve({ server, port: server.address().port }));
    });
}

// Local TLS reverse proxy: maps https://meta.minesleader.xyz and wss://meta.minesleader.xyz -> local Aspire MetaGateway.
function startMetaTlsProxy(targetUrl, port) {
    const upstream = new URL(targetUrl);
    const { cert, key, spkiHash } = ensureSelfSignedCert('meta.minesleader.xyz');
    const server = https.createServer({ cert, key }, (req, res) => {
        const proxyReq = http.request(
            {
                hostname: upstream.hostname,
                port: Number(upstream.port) || 80,
                path: req.url,
                method: req.method,
                headers: { ...req.headers, host: upstream.host },
            },
            (proxyRes) => {
                res.writeHead(proxyRes.statusCode || 502, proxyRes.headers);
                proxyRes.pipe(res);
            }
        );
        proxyReq.on('error', (err) => {
            if (!res.headersSent) res.writeHead(502);
            res.end(String(err));
        });
        req.pipe(proxyReq);
    });
    server.on('upgrade', (req, socket, head) => {
        const upstreamSocket = net.connect(Number(upstream.port) || 80, upstream.hostname, () => {
            let raw = `${req.method} ${req.url} HTTP/${req.httpVersion}\r\n`;
            for (let i = 0; i < req.rawHeaders.length; i += 2) {
                const k = req.rawHeaders[i];
                const v = k.toLowerCase() === 'host' ? upstream.host : req.rawHeaders[i + 1];
                raw += `${k}: ${v}\r\n`;
            }
            raw += '\r\n';
            upstreamSocket.write(raw);
            if (head && head.length) upstreamSocket.write(head);
            socket.pipe(upstreamSocket);
            upstreamSocket.pipe(socket);
        });
        upstreamSocket.on('error', () => socket.destroy());
        socket.on('error', () => upstreamSocket.destroy());
    });
    return new Promise((resolve, reject) => {
        server.on('error', reject);
        // Always bind an ephemeral port (0) to eliminate EADDRINUSE across parallel retries.
        server.listen(0, '127.0.0.1', () =>
            resolve({ server, port: server.address().port, spkiHash })
        );
    });
}

function buildPreloadScript(opts) {
    const parts = [];
    parts.push(`(() => {
        window.__testState = {
            unityReady: false,
            unityError: null,
            wasmMemories: [],
            wasmInstance: null,
            audio: { contexts: 0, decodeCalls: 0, decodeErrors: 0, nonSilent: 0 },
            glErrors: [],
            lastCopied: null,
            copiedHistory: [],
        };
        // Collect rAF frame-to-frame deltas in a fixed ring buffer (zero per-frame allocs).
        const FT_CAP = 4096;
        const ftBuf = new Float64Array(FT_CAP);
        let ftHead = 0;
        let ftCount = 0;
        let ftLast = -1;
        const origRaf = window.requestAnimationFrame ? window.requestAnimationFrame.bind(window) : null;
        if (origRaf) {
            window.requestAnimationFrame = function (cb) {
                return origRaf(function (t) {
                    const now = typeof t === 'number' ? t : performance.now();
                    if (window.__testState.unityReady || window.unityInstance) {
                        if (ftLast >= 0) {
                            const delta = now - ftLast;
                            if (delta > 0) {
                                ftBuf[ftHead] = delta;
                                ftHead = (ftHead + 1) % FT_CAP;
                                if (ftCount < FT_CAP) ftCount++;
                            }
                        }
                        ftLast = now;
                    }
                    return cb(t);
                });
            };
        }
        window.__testState.getFrameTimes = () => {
            const out = new Array(ftCount);
            const start = ftCount < FT_CAP ? 0 : ftHead;
            for (let i = 0; i < ftCount; i++) out[i] = ftBuf[(start + i) % FT_CAP];
            return out;
        };
        try {
            const origClip = navigator.clipboard;
            const origWrite = origClip && origClip.writeText ? origClip.writeText.bind(origClip) : null;
            Object.defineProperty(navigator, 'clipboard', {
                configurable: true,
                value: {
                    writeText: (text) => {
                        const s = String(text ?? '');
                        window.__testState.lastCopied = s;
                        window.__testState.copiedHistory.push(s);
                        return origWrite ? origWrite(s).catch(() => {}) : Promise.resolve();
                    },
                    readText: () => Promise.resolve(window.__testState.lastCopied || ''),
                },
            });
        } catch (_) {}
        for (const fn of ['instantiate', 'instantiateStreaming']) {
            const orig = WebAssembly[fn];
            if (!orig) continue;
            WebAssembly[fn] = function (...args) {
                return orig.apply(this, args).then((res) => {
                    const inst = res && (res.instance || res);
                    if (inst && inst.exports) {
                        window.__testState.wasmInstance = inst;
                        for (const val of Object.values(inst.exports)) {
                            if (val instanceof WebAssembly.Memory && !window.__testState.wasmMemories.includes(val))
                                window.__testState.wasmMemories.push(val);
                        }
                    }
                    return res;
                });
            };
        }
        const OrigMem = WebAssembly.Memory;
        window.WebAssembly.Memory = new Proxy(OrigMem, {
            construct(target, args, newTarget) {
                const mem = Reflect.construct(target, args, newTarget);
                window.__testState.wasmMemories.push(mem);
                return mem;
            },
        });

        function wrapCreateUnity() {
            const fn = window.createUnityInstance;
            if (typeof fn !== 'function' || fn.__wrappedByRunner) return;
            const wrapped = function (...args) {
                const p = fn.apply(this, args);
                return Promise.resolve(p).then((inst) => {
                    window.__unityInstance = inst;
                    window.__testState.unityReady = true;
                    return inst;
                }, (err) => {
                    window.__testState.unityError = String(err && err.message || err);
                    throw err;
                });
            };
            wrapped.__wrappedByRunner = true;
            window.createUnityInstance = wrapped;
        }
        // Capture-phase 'load' fires after loader.js defines createUnityInstance and before script.onload invokes it.
        window.addEventListener('load', wrapCreateUnity, true);
        document.addEventListener('load', wrapCreateUnity, true);

        window.addEventListener('unhandledrejection', (ev) => {
            const msg = ev && ev.reason ? (ev.reason.stack || ev.reason.message || String(ev.reason)) : 'unknown';
            console.log('UNHANDLEDREJECTION ' + msg);
        });

        // Observe Web Audio contexts and decoded buffers (for runner audio check).
        for (const name of ['AudioContext', 'webkitAudioContext']) {
            const Ctor = window[name];
            if (!Ctor) continue;
            const OrigDecode = Ctor.prototype.decodeAudioData;
            if (OrigDecode) {
                Ctor.prototype.decodeAudioData = function (buf, ok, errCb) {
                    window.__testState.audio.decodeCalls++;
                    const wrapOk = typeof ok === 'function' ? function (audioBuf) {
                        try {
                            if (audioBuf && audioBuf.numberOfChannels > 0) {
                                const ch = audioBuf.getChannelData(0);
                                let peak = 0;
                                const step = Math.max(1, Math.floor(ch.length / 2048));
                                for (let i = 0; i < ch.length; i += step) {
                                    const v = Math.abs(ch[i]);
                                    if (v > peak) peak = v;
                                }
                                if (peak > 1e-4) window.__testState.audio.nonSilent++;
                            }
                        } catch (_) {}
                        return ok(audioBuf);
                    } : ok;
                    const wrapErr = typeof errCb === 'function' ? function (e) {
                        window.__testState.audio.decodeErrors++;
                        return errCb(e);
                    } : errCb;
                    return OrigDecode.call(this, buf, wrapOk, wrapErr);
                };
            }
            window[name] = new Proxy(Ctor, {
                construct(target, args, newTarget) {
                    window.__testState.audio.contexts++;
                    return Reflect.construct(target, args, newTarget);
                },
            });
        }
    })();`);

    if (opts.blockStorage) {
        parts.push(`(() => {
            const deny = (api) => () => { throw new DOMException(api + ' access denied by privacy shield', 'SecurityError'); };
            for (const key of ['indexedDB', 'caches']) {
                try {
                    Object.defineProperty(window, key, { configurable: true, get: deny(key) });
                } catch (_) {}
            }
        })();`);
    }

    if (opts.failAudioDecode) {
        parts.push(`(() => {
            for (const name of ['AudioContext', 'webkitAudioContext']) {
                const Ctor = window[name];
                if (!Ctor || !Ctor.prototype) continue;
                Ctor.prototype.decodeAudioData = function (_buf, _ok, errCb) {
                    window.__testState.audio.decodeCalls++;
                    window.__testState.audio.decodeErrors++;
                    const err = new DOMException('Injected decodeAudioData failure', 'EncodingError');
                    if (typeof errCb === 'function') {
                        setTimeout(() => errCb(err), 0);
                    }
                    return Promise.reject(err);
                };
            }
        })();`);
    }

    if (opts.noDecompressionStream) {
        parts.push(`(() => {
            try { delete window.DecompressionStream; } catch (_) {}
            try { Object.defineProperty(window, 'DecompressionStream', { configurable: true, value: undefined }); } catch (_) {}
        })();`);
    }

    if (opts.noFloatFbo) {
        parts.push(`(() => {
            const blocked = new Set(['EXT_color_buffer_float', 'EXT_color_buffer_half_float']);
            for (const ctorName of ['WebGL2RenderingContext', 'WebGLRenderingContext']) {
                const Ctor = window[ctorName];
                if (!Ctor || !Ctor.prototype || !Ctor.prototype.getExtension) continue;
                const orig = Ctor.prototype.getExtension;
                Ctor.prototype.getExtension = function (name) {
                    if (blocked.has(name)) return null;
                    return orig.call(this, name);
                };
            }
        })();`);
    }

    if (opts.lifecycleOps) {
        parts.push(`(() => {
            // Headless Chromium rejects requestFullscreen() with 'TypeError: not granted' because there is no WM.
            // Stub the DOM promise so Unity's WASM SetFullscreen export and Emscripten fullscreenchange callbacks run cleanly.
            let fsEl = null;
            Object.defineProperty(document, 'fullscreenElement', { configurable: true, get: () => fsEl });
            Element.prototype.requestFullscreen = function () {
                fsEl = this;
                document.dispatchEvent(new Event('fullscreenchange'));
                return Promise.resolve();
            };
            Document.prototype.exitFullscreen = function () {
                fsEl = null;
                document.dispatchEvent(new Event('fullscreenchange'));
                return Promise.resolve();
            };
        })();`);
    }

    if (opts.loseContext) {
        parts.push(`(() => {
            const origGetContext = HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext = function (type, attrs) {
                const ctx = origGetContext.call(this, type, attrs);
                if (ctx && (type === 'webgl2' || type === 'webgl')) {
                    window.__testGlCtx = ctx;
                }
                return ctx;
            };
        })();`);
    }

    if (opts.glcheck) {
        parts.push(`(() => {
            const origGetContext = HTMLCanvasElement.prototype.getContext;
            HTMLCanvasElement.prototype.getContext = function (type, attrs) {
                const ctx = origGetContext.call(this, type, attrs);
                if (ctx && (type === 'webgl2' || type === 'webgl')) {
                    window.__testGlCtx = ctx;
                }
                return ctx;
            };
        })();`);
    }

    return parts.join('\n');
}

async function seedCorruptCache(session, baseUrl, buildDir) {
    const contentDir = path.join(buildDir, 'StreamingAssets/Content');
    if (!fs.existsSync(contentDir)) return [];
    const bundles = fs.readdirSync(contentDir).filter((f) => f.endsWith('.bundle.gz') || f.endsWith('.bundle'));
    const urls = bundles.slice(0, 3).map((b) => `${baseUrl}/StreamingAssets/Content/${b}`);
    if (!urls.length) return [];
    await session.evaluate(`(async () => {
        const cacheNames = ['framework-content-v1', 'content-cache', 'mines-leader-content'];
        const urls = ${JSON.stringify(urls)};
        for (const cname of cacheNames) {
            const cache = await caches.open(cname);
            for (const u of urls) {
                await cache.put(u, new Response(new Uint8Array([0xde, 0xad, 0xbe, 0xef, 0x00, 0x01]), { status: 200 }));
            }
        }
        return urls.length;
    })()`);
    return urls;
}

async function clickNormalized(session, nx, ny, viewport, button = 'left') {
    const x = Math.round(nx * viewport.width);
    const y = Math.round(ny * viewport.height);
    await session.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
    await sleep(40);
    await session.send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button, clickCount: 1 });
    await sleep(60);
    await session.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button, clickCount: 1 });
}

async function hoverNormalized(session, nx, ny, viewport) {
    const x = Math.round(nx * viewport.width);
    const y = Math.round(ny * viewport.height);
    await session.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
}

async function dragNormalized(session, x1, y1, x2, y2, viewport, steps = 8) {
    const sx = Math.round(x1 * viewport.width);
    const sy = Math.round(y1 * viewport.height);
    const ex = Math.round(x2 * viewport.width);
    const ey = Math.round(y2 * viewport.height);
    await session.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: sx, y: sy });
    await sleep(40);
    await session.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: sx, y: sy, button: 'left', clickCount: 1 });
    await sleep(50);
    for (let i = 1; i <= steps; i++) {
        const t = i / steps;
        await session.send('Input.dispatchMouseEvent', {
            type: 'mouseMoved',
            x: Math.round(sx + (ex - sx) * t),
            y: Math.round(sy + (ey - sy) * t),
            button: 'left',
            buttons: 1,
        });
        await sleep(30);
    }
    await session.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: ex, y: ey, button: 'left', clickCount: 1 });
}

async function waitForUnityReady(session, timeoutMs) {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
        const st = await session.evaluate(`(() => {
            const spans = window.startupTrace ? window.startupTrace.read() : [];
            const instDone = spans.some((s) => s.name === 'Unity instance' && s.end >= 0);
            const instFail = spans.some((s) => s.name === 'Unity instance failed');
            return {
                ready: Boolean(window.__testState?.unityReady || instDone),
                err: window.__testState?.unityError || (instFail ? 'Unity instance failed' : null),
            };
        })()`);
        if (st.err) throw new Error(`Unity instance failed: ${st.err}`);
        if (st.ready) return true;
        await sleep(250);
    }
    throw new Error(`Timed out after ${timeoutMs}ms waiting for Unity instance`);
}

async function waitForMenuReady(session, timeoutMs = 45000) {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
        const shown = await session.evaluate('Boolean(window.loadingScreen && window.loadingScreen.isShown())');
        const coverHidden = await session.evaluate(
            '(() => { const el = document.querySelector("#loading-cover"); return !el || getComputedStyle(el).display === "none" || parseFloat(getComputedStyle(el).opacity) < 0.05; })()'
        );
        if (!shown && coverHidden) return true;
        await sleep(300);
    }
    throw new Error('Timed out waiting for loading screen to hide (Menu ready)');
}

async function runActions(session, actions, { viewport, outDir, timeoutMs = 90000, shotsMap = null, prefix = '' }) {
    const shots = shotsMap || new Map();
    const stepLog = [];
    for (const act of actions) {
        const op = act.op;
        if (op === 'click') {
            await clickNormalized(session, act.x, act.y, viewport, 'left');
        } else if (op === 'rightClick') {
            await clickNormalized(session, act.x, act.y, viewport, 'right');
        } else if (op === 'hover') {
            await hoverNormalized(session, act.x, act.y, viewport);
        } else if (op === 'drag') {
            await dragNormalized(session, act.x1, act.y1, act.x2, act.y2, viewport, act.steps || 8);
        } else if (op === 'wheel') {
            await session.send('Input.dispatchMouseEvent', {
                type: 'mouseWheel',
                x: Math.round((act.x ?? 0.5) * viewport.width),
                y: Math.round((act.y ?? 0.5) * viewport.height),
                deltaX: act.dx || 0,
                deltaY: act.dy ?? 240,
            });
        } else if (op === 'type') {
            await session.send('Input.insertText', { text: String(act.text || '') });
        } else if (op === 'key') {
            const payload = { type: 'keyDown', key: act.key };
            if (act.code) payload.code = act.code;
            if (act.vk) payload.windowsVirtualKeyCode = act.vk;
            await session.send('Input.dispatchKeyEvent', payload);
            await sleep(40);
            await session.send('Input.dispatchKeyEvent', { ...payload, type: 'keyUp' });
        } else if (op === 'blurFocus') {
            await session.evaluate(`(() => {
                window.dispatchEvent(new Event('blur'));
                window.dispatchEvent(new Event('focus'));
                document.dispatchEvent(new Event('visibilitychange'));
            })()`);
        } else if (op === 'reload') {
            await session.send('Page.reload', { ignoreCache: false });
            await waitForUnityReady(session, timeoutMs);
            await sleep(act.settleMs || 2000);
            if (act.waitMenuReady !== false) {
                await waitForMenuReady(session, 45000);
                await sleep(800);
            }
        } else if (op === 'shot') {
            const fname = `step_${prefix}${act.name}.png`;
            const fpath = path.join(outDir, fname);
            const blankDeadline = Date.now() + (act.blankWaitMs ?? 12000);
            let info;
            while (true) {
                const png = await session.send('Page.captureScreenshot', { format: 'png' }, 60000);
                fs.writeFileSync(fpath, Buffer.from(png.data, 'base64'));
                info = analyzeFrame(fpath);
                if (!info.isBlank || act.allowBlank === true || Date.now() >= blankDeadline) break;
                await sleep(500);
            }
            const rec = { name: act.name, file: fname, blank: info.isBlank, stdLuma: info.stdLuma };
            if (info.isBlank && act.allowBlank !== true) {
                throw new Error(`Step screenshot '${act.name}' is blank/flat (std=${info.stdLuma}, buckets=${info.uniqueBuckets})`);
            }
            const checks = Array.isArray(act.checks)
                ? act.checks
                : act.changeFrom
                    ? [{ changeFrom: act.changeFrom, region: act.region || null, minRatio: act.minRatio ?? 0.01, label: act.regionLabel || null }]
                    : [];
            if (checks.length > 0) {
                rec.checks = [];
                for (const chk of checks) {
                    const refPath = shots.get(chk.changeFrom) || path.join(outDir, chk.changeFrom);
                    if (!fs.existsSync(refPath)) {
                        throw new Error(`Missing reference screenshot '${chk.changeFrom}' for step '${act.name}'`);
                    }
                    const diff = diffRegion(refPath, fpath, chk.region || null);
                    const minRatio = chk.minRatio ?? 0.01;
                    const entry = {
                        changeFrom: chk.changeFrom,
                        label: chk.label || undefined,
                        region: chk.region || undefined,
                        changedRatio: diff.changedRatio,
                        meanAbsDiff: diff.meanAbsDiff,
                    };
                    rec.checks.push(entry);
                    if (checks.length === 1 && !chk.region) {
                        rec.changeFrom = chk.changeFrom;
                        rec.changedRatio = diff.changedRatio;
                        rec.meanAbsDiff = diff.meanAbsDiff;
                    }
                    const minDiff = chk.region ? 0.4 : 1.5;
                    if (diff.changedRatio < minRatio && diff.meanAbsDiff < minDiff) {
                        const area = chk.label ? ` [${chk.label}]` : chk.region ? ` [${chk.region.join(',')}]` : '';
                        throw new Error(
                            `Step '${act.name}'${area} did not visually change from '${chk.changeFrom}' (changedRatio=${diff.changedRatio} < ${minRatio}, meanAbsDiff=${diff.meanAbsDiff})`
                        );
                    }
                }
            }
            shots.set(act.name, fpath);
            stepLog.push(rec);
        } else if (op === 'wait') {
            // Pure wait handled below
        } else {
            throw new Error(`Unknown action op: ${op}`);
        }
        if (act.wait) await sleep(act.wait);
    }
    return stepLog;
}

async function measureWasmHeap(session) {
    return await session.evaluate(`(() => {
        const mems = window.__testState?.wasmMemories || [];
        let maxBytes = 0;
        let usedBytes = 0;
        for (const m of mems) {
            const buf = m.buffer;
            if (!buf || buf.byteLength <= maxBytes) continue;
            maxBytes = buf.byteLength;
            // Count non-zero 4 KiB pages for a deterministic upper bound on touched WASM heap.
            const u32 = new Uint32Array(buf);
            const pageWords = 1024;
            let touchedPages = 0;
            for (let p = 0; p < u32.length; p += pageWords) {
                const end = Math.min(u32.length, p + pageWords);
                for (let i = p; i < end; i++) {
                    if (u32[i] !== 0) { touchedPages++; break; }
                }
            }
            usedBytes = touchedPages * 4096;
        }
        return {
            wasmTotalMB: +(maxBytes / 1048576).toFixed(2),
            wasmUsedMB: +(usedBytes / 1048576).toFixed(2),
            memoryCount: mems.length,
        };
    })()`);
}

async function main() {
    const opts = parseArgs(process.argv.slice(2));
    fs.mkdirSync(opts.out, { recursive: true });

    const manifestPath = opts.build + '.json';
    const manifest = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, 'utf8')) : null;
    const isCaptureKind = manifest && ['instrumented', 'trap', 'bare'].includes(manifest.kind);
    const cap = isCaptureKind ? capture(opts.build, opts.out, opts.caseId) : null;

    if (opts.metaProxy) {
        // Verify local Aspire MetaGateway is actually reachable before running an online case (fail fast).
        try {
            const probe = await fetch(opts.metaProxy, { signal: AbortSignal.timeout(3000) });
            await probe.arrayBuffer();
        } catch (err) {
            throw new Error(`Local MetaGateway is not reachable at ${opts.metaProxy}: ${err.message}`);
        }
    }

    const stats = { requests: [], bundleRequests: [], injected503: [], leaks: [], metaRefused: 0 };
    const { server: staticServer, port } = await startStaticServer(opts.build, opts, stats);
    const metaProxy = opts.metaProxy ? await startMetaTlsProxy(opts.metaProxy, opts.metaPort) : null;

    const hostRules = metaProxy
        ? `MAP 127.0.0.1 127.0.0.1, MAP localhost 127.0.0.1, MAP meta.minesleader.xyz:443 127.0.0.1:${metaProxy.port}, MAP * ~NOTFOUND`
        : `MAP 127.0.0.1 127.0.0.1, MAP localhost 127.0.0.1, MAP meta.minesleader.xyz 127.0.0.1:1, MAP * ~NOTFOUND`;

    const mobilePreset = opts.mobile ? MOBILE_PRESETS[opts.mobile] : null;
    if (opts.mobile && !mobilePreset) throw new Error(`Unknown mobile preset: ${opts.mobile}`);
    const viewport = mobilePreset
        ? { width: mobilePreset.width, height: mobilePreset.height, dpr: mobilePreset.dpr }
        : { width: 1280, height: 720, dpr: 1 };

    const chromeFlags = [
        '--use-gl=angle',
        '--use-angle=gl',
        '--ignore-gpu-blocklist',
        `--window-size=${viewport.width},${viewport.height}`,
        `--host-resolver-rules=${hostRules}`,
    ];
    if (metaProxy) {
        chromeFlags.push(`--ignore-certificate-errors-spki-list=${metaProxy.spkiHash}`);
    }

    const consoleLines = [];
    const errors = [];
    let session = null;
    const startedAt = Date.now();
    let exitCode = 0;
    let captureSaved = false;

    try {
        session = await launch(chromeFlags);
        await session.send('Page.enable');
        await session.send('Runtime.enable');
        await session.send('Network.enable');

        await session.send('Emulation.setDeviceMetricsOverride', {
            width: viewport.width,
            height: viewport.height,
            deviceScaleFactor: viewport.dpr,
            mobile: Boolean(mobilePreset),
        });
        if (mobilePreset) {
            await session.send('Emulation.setUserAgentOverride', {
                userAgent: mobilePreset.userAgent,
                platform: opts.mobile === 'ios' ? 'iPhone' : 'Linux armv8l',
            });
            await session.send('Emulation.setTouchEmulationEnabled', {
                enabled: true,
                maxTouchPoints: 5,
            });
        }

        const trackedHosts = new Map();
        const isAllowedHost = (hostname) => {
            if (hostname === '127.0.0.1' || hostname === 'localhost') return true;
            if (metaProxy && hostname === 'meta.minesleader.xyz') return true;
            return false;
        };

        session.on('Network.requestWillBeSent', (ev) => {
            try {
                const u = new URL(ev.request.url);
                if (u.protocol === 'http:' || u.protocol === 'https:') {
                    trackedHosts.set(ev.requestId, u.hostname);
                }
            } catch (_) {}
        });
        session.on('Network.responseReceived', (ev) => {
            const host = trackedHosts.get(ev.requestId);
            if (host && !isAllowedHost(host)) {
                stats.leaks.push(`HTTP ${ev.response.status} from ${host}: ${ev.response.url}`);
            }
        });
        session.on('Network.webSocketHandshakeResponseReceived', (ev) => {
            try {
                const url = ev.response?.headersText || '';
                if (!metaProxy && url) {
                    // Any external WS handshake while offline is a leak.
                    const host = trackedHosts.get(ev.requestId);
                    if (host && !isAllowedHost(host)) stats.leaks.push(`WS handshake from ${host}`);
                }
            } catch (_) {}
        });
        session.on('Network.loadingFailed', (ev) => {
            const host = trackedHosts.get(ev.requestId);
            if (host === 'meta.minesleader.xyz' && !metaProxy && String(ev.errorText).includes('ERR_CONNECTION_REFUSED')) {
                stats.metaRefused++;
            }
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

        const baseUrl = `http://127.0.0.1:${port}`;
        if (opts.corruptCache && !opts.blockStorage) {
            await session.send('Page.navigate', { url: `${baseUrl}/TemplateData/favicon.ico` });
            await sleep(250);
            await seedCorruptCache(session, baseUrl, opts.build);
        }

        if (cap) {
            await session.send('Page.addScriptToEvaluateOnNewDocument', { source: cap.source });
        }
        await session.send('Page.addScriptToEvaluateOnNewDocument', { source: buildPreloadScript(opts) });

        const qsParts = [];
        if (opts.glcheck) qsParts.push('glcheck=1');
        if (opts.query) qsParts.push(opts.query.replace(/^\?/, ''));
        const targetUrl = `${baseUrl}/${qsParts.length ? '?' + qsParts.join('&') : ''}`;

        await session.send('Page.navigate', { url: targetUrl });

        // Wait for Unity instance creation + startup spans.
        const deadline = Date.now() + opts.timeoutMs;
        let unityReady = false;
        let unityError = null;
        while (Date.now() < deadline) {
            const st = await session.evaluate(`(() => {
                const spans = window.startupTrace ? window.startupTrace.read() : [];
                const instDone = spans.some((s) => s.name === 'Unity instance' && s.end >= 0);
                const instFail = spans.some((s) => s.name === 'Unity instance failed');
                return {
                    ready: Boolean(window.__testState?.unityReady || instDone),
                    err: window.__testState?.unityError || (instFail ? 'Unity instance failed' : null),
                };
            })()`);
            if (st.err) {
                unityError = st.err;
                break;
            }
            if (st.ready) {
                unityReady = true;
                break;
            }
            await sleep(250);
        }
        if (unityError) throw new Error(`Unity instance failed: ${unityError}`);
        if (!unityReady) throw new Error(`Timed out after ${opts.timeoutMs}ms waiting for Unity instance`);

        const bootMs = Date.now() - startedAt;

        // Wait for startup bundles / scene initialization to settle.
        await sleep(opts.settleMs);

        // If online menu check requested, wait until loadingScreen hides (MenuLoop.Process finished meta wait).
        let menuReady = false;
        if (opts.waitMenuReady) {
            const menuDeadline = Date.now() + 45000;
            while (Date.now() < menuDeadline) {
                const shown = await session.evaluate('Boolean(window.loadingScreen && window.loadingScreen.isShown())');
                const coverHidden = await session.evaluate(
                    '(() => { const el = document.querySelector("#loading-cover"); return !el || getComputedStyle(el).display === "none" || parseFloat(getComputedStyle(el).opacity) < 0.05; })()'
                );
                if (!shown && coverHidden) {
                    menuReady = true;
                    break;
                }
                await sleep(300);
            }
            if (!menuReady) throw new Error('Timed out waiting for loading screen to hide (Menu ready)');
            await sleep(1000);
        }

        // Capture start.png
        const startShot = await session.send('Page.captureScreenshot', { format: 'png' }, 60000);
        fs.writeFileSync(path.join(opts.out, 'start.png'), Buffer.from(startShot.data, 'base64'));

        const extraResults = {};

        // Optional rich action sequence (--actions '<json>') with visual transition assertions.
        if (opts.actionsJson) {
            const actions = JSON.parse(opts.actionsJson);
            const shotsMap = new Map([['start', path.join(opts.out, 'start.png')]]);
            extraResults.steps = await runActions(session, actions, {
                viewport,
                outDir: opts.out,
                timeoutMs: opts.timeoutMs,
                shotsMap,
            });
        }

        // Optional click sequence for online menu / tutorial flows (format: "x,y,waitMs;x,y,waitMs").
        if (opts.clickSequence) {
            const steps = opts.clickSequence.split(';').filter(Boolean);
            for (const step of steps) {
                const [nx, ny, waitMs] = step.split(',').map(Number);
                await clickNormalized(session, nx, ny, viewport);
                await sleep(waitMs || 700);
            }
        }

        // Interactive browser/UGUI stress: window blur/focus (Selectable::OnApplicationFocus),
        // mouse wheel (ScrollRect::OnScroll), drag (ExecuteEvents), keyboard navigation, and text input.
        if (opts.interactiveEvents) {
            await session.evaluate(`(() => {
                window.dispatchEvent(new Event('blur'));
                window.dispatchEvent(new Event('focus'));
                document.dispatchEvent(new Event('visibilitychange'));
            })()`);
            await sleep(250);
            const cx = Math.round(viewport.width * 0.5);
            const cy = Math.round(viewport.height * 0.55);
            await session.send('Input.dispatchMouseEvent', {
                type: 'mouseWheel',
                x: cx,
                y: cy,
                deltaX: 0,
                deltaY: 240,
            });
            await sleep(200);
            await session.send('Input.dispatchMouseEvent', {
                type: 'mousePressed',
                x: cx,
                y: cy,
                button: 'left',
                clickCount: 1,
            });
            await session.send('Input.dispatchMouseEvent', {
                type: 'mouseMoved',
                x: cx + 40,
                y: cy - 30,
                button: 'left',
                buttons: 1,
            });
            await session.send('Input.dispatchMouseEvent', {
                type: 'mouseReleased',
                x: cx + 40,
                y: cy - 30,
                button: 'left',
                clickCount: 1,
            });
            await sleep(200);
            for (const key of ['Tab', 'ArrowDown', 'Enter', 'Escape']) {
                await session.send('Input.dispatchKeyEvent', { type: 'keyDown', key });
                await session.send('Input.dispatchKeyEvent', { type: 'keyUp', key });
                await sleep(80);
            }
            // Click Play tab -> Lobby code TMP_InputField -> type text + Backspace.
            await clickNormalized(session, 0.50, 0.035, viewport);
            await sleep(500);
            await clickNormalized(session, 0.50, 0.945, viewport);
            await sleep(250);
            await session.send('Input.insertText', { text: 'ABC123' });
            await sleep(150);
            await session.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Backspace', windowsVirtualKeyCode: 8 });
            await session.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Backspace', windowsVirtualKeyCode: 8 });
            await sleep(200);
            // Return to Deck tab so end.png clearly differs from start.png.
            await clickNormalized(session, 0.37, 0.035, viewport);
            await sleep(600);
            extraResults.interactive = { ok: true };
        }

        // Fault: synthetic GL error parse check (?glcheck).
        if (opts.glcheck) {
            extraResults.glcheck = await session.evaluate(`(() => {
                const gl = window.__testGlCtx;
                if (!gl) return { ok: false, reason: 'no gl context' };
                // Trigger an actual GL_INVALID_OPERATION (0x0502) and read getError.
                try { gl.useProgram(null); gl.uniform1i(null, 1); } catch (_) {}
                const err = gl.getError();
                return { ok: true, glError: err };
            })()`);
            await sleep(800);
        }

        // Fault: WebGL context lost + restore.
        if (opts.loseContext) {
            extraResults.loseContext = await session.evaluate(`(async () => {
                const gl = window.__testGlCtx;
                const ext = gl && gl.getExtension('WEBGL_lose_context');
                if (!ext) return { ok: false, reason: 'no WEBGL_lose_context' };
                ext.loseContext();
                await new Promise((r) => setTimeout(r, 800));
                ext.restoreContext();
                await new Promise((r) => setTimeout(r, 800));
                return { ok: true, isLost: gl.isContextLost() };
            })()`);
        }

        // Capture startup spans before potential Quit().
        const startupSpans = await session.evaluate('window.startupTrace ? window.startupTrace.read() : []');
        fs.writeFileSync(path.join(opts.out, 'startup.json'), JSON.stringify(startupSpans, null, 2) + '\n');

        // Measure WASM heap and rAF frame times before teardown.
        const heap = await measureWasmHeap(session);
        const rawFrameTimes = await session.evaluate('window.__testState?.getFrameTimes ? window.__testState.getFrameTimes() : []');
        const frameTimes = summarizeFrameTimes(rawFrameTimes);
        const audio = await session.evaluate('window.__testState?.audio || {}');

        // Capture end.png before Quit() (Quit destroys the canvas).
        await sleep(500);
        const endShot = await session.send('Page.captureScreenshot', { format: 'png' }, 60000);
        fs.writeFileSync(path.join(opts.out, 'end.png'), Buffer.from(endShot.data, 'base64'));

        // Lifecycle ops: SetFullscreen(1/0) with userGesture, synthetic paste (Ctrl+V), and clean Quit().
        if (opts.lifecycleOps) {
            const evalRes = await session.send('Runtime.evaluate', {
                expression: `(async () => {
                    const inst = window.__unityInstance;
                    if (!inst) return { ok: false, reason: 'no unityInstance' };
                    try { inst.SetFullscreen(1); } catch (_) {}
                    await new Promise((r) => setTimeout(r, 200));
                    try { inst.SetFullscreen(0); } catch (_) {}
                    await new Promise((r) => setTimeout(r, 200));
                    try {
                        const dt = new DataTransfer();
                        dt.setData('text/plain', 'TEST-LOBBY-CODE');
                        const ev = new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true });
                        window.dispatchEvent(ev);
                        document.dispatchEvent(ev);
                    } catch (_) {}
                    await new Promise((r) => setTimeout(r, 250));
                    return { ok: true };
                })()`,
                returnByValue: true,
                awaitPromise: true,
                userGesture: true,
            }, 30000);
            extraResults.lifecycle = evalRes.result?.value || { ok: false, reason: evalRes.exceptionDetails?.text || 'eval failed' };
        }

        // Run Quit() BEFORE cap.save so both __write_profile (train) and __cold_id (validate) capture teardown paths.
        if (opts.lifecycleOps) {
            try {
                await session.evaluate(
                    'window.__unityInstance && typeof window.__unityInstance.Quit === "function" ? window.__unityInstance.Quit() : null',
                    10000
                );
                await sleep(400);
            } catch (quitErr) {
                consoleLines.push(`EXCEPTION Quit failed: ${quitErr.message}`);
            }
        }

        const pageHandle = { session, console: { lines: consoleLines }, connections: stats };
        if (cap) {
            captureSaved = true;
            await cap.save(pageHandle, 0);
        }

        if (stats.leaks.length > 0) {
            throw new Error(`Network leak detected: ${stats.leaks.join('; ')}`);
        }

        const runInfo = {
            caseId: opts.caseId,
            url: targetUrl,
            bootMs,
            unityReady,
            menuReady,
            viewport,
            mobile: opts.mobile,
            wasmTotalMB: heap.wasmTotalMB,
            wasmUsedMB: heap.wasmUsedMB,
            frameP95Ms: frameTimes.p95,
            frameTimes,
            audio,
            network: {
                totalRequests: stats.requests.length,
                bundleRequests: stats.bundleRequests,
                injected503: stats.injected503,
                metaRefused: stats.metaRefused,
                leaks: stats.leaks,
            },
            extra: extraResults,
            errorCount: errors.length,
        };
        fs.writeFileSync(path.join(opts.out, 'run.json'), JSON.stringify(runInfo, null, 2) + '\n');
    } catch (err) {
        consoleLines.push(`EXCEPTION ${err.stack || err.message}`);
        console.error(`[run_case:${opts.caseId}] FAIL: ${err.message}`);
        if (cap && !captureSaved && session) {
            try {
                await cap.save({ session, console: { lines: consoleLines }, connections: stats }, 0);
            } catch (_) {}
        }
        exitCode = 1;
    } finally {
        fs.writeFileSync(path.join(opts.out, 'console.txt'), consoleLines.join('\n') + '\n');
        if (session) {
            await session.close().catch(() => {});
        }
        staticServer.close();
        if (metaProxy) metaProxy.server.close();
    }

    process.exit(exitCode);
}

export {
    ROOT,
    launch,
    capture,
    diffFrames,
    analyzeFrame,
    startStaticServer,
    startMetaTlsProxy,
    buildPreloadScript,
    clickNormalized,
    hoverNormalized,
    dragNormalized,
    waitForUnityReady,
    waitForMenuReady,
    runActions,
    measureWasmHeap,
};

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
    await main();
}
