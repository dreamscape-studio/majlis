// Web screenshot gate helper for .github/workflows/device-layers.yml.
// Usage: node web_screenshot.mjs <url> <png-path> <dom-path>
//
// Why CDP instead of `chrome --screenshot --virtual-time-budget`:
// measured 2026-12-31 (runs 52967422604 + 52971543621) the virtual
// clock races ahead while CanvasKit's wasm compiles in real time, so
// the screenshot is a blank 5,290-byte grey frame and the dumped DOM
// has <flutter-view> but no scene/canvas yet. Here we wait in real
// time until the Flutter scene host/canvas exists, let frames draw,
// then capture. Console errors and page exceptions are printed, and
// a scene that never appears fails the job (no silent blank pass).
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';

const [url, pngPath, domPath] = process.argv.slice(2);
if (!url || !pngPath || !domPath) {
  console.error('usage: node web_screenshot.mjs <url> <png> <dom>');
  process.exit(2);
}

const PORT = 9222;
const chrome = spawn('google-chrome', [
  '--headless=new',
  '--no-sandbox',
  '--disable-dev-shm-usage',
  // CanvasKit needs WebGL: swiftshader, NOT --disable-gpu.
  '--use-angle=swiftshader',
  '--enable-unsafe-swiftshader',
  // Headless compositor must actually produce frames or Flutter's
  // rAF-driven first frame never happens (measured: WebGL +
  // canvaskit.wasm load fine, scene never appears, no error).
  '--run-all-compositor-stages-before-draw',
  '--disable-frame-rate-limit',
  '--disable-gpu-vsync',
  `--remote-debugging-port=${PORT}`,
  '--window-size=1280,900',
  'about:blank',
], { stdio: ['ignore', 'ignore', 'pipe'] });
chrome.stderr.on('data', (d) => process.stderr.write(d));

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function pageWsUrl() {
  for (let i = 0; i < 60; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const targets = await res.json();
      const page = targets.find((t) => t.type === 'page');
      if (page?.webSocketDebuggerUrl) return page.webSocketDebuggerUrl;
    } catch { /* chrome not up yet */ }
    await sleep(500);
  }
  throw new Error('chrome devtools endpoint never came up');
}

let nextId = 1;
const pending = new Map();
function send(ws, method, params = {}) {
  const id = nextId++;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
}

async function evaluate(ws, expression) {
  const { result, exceptionDetails } = await send(ws, 'Runtime.evaluate', {
    expression,
    returnByValue: true,
    awaitPromise: true,
  });
  if (exceptionDetails) {
    throw new Error(`evaluate failed: ${JSON.stringify(exceptionDetails).slice(0, 500)}`);
  }
  return result.value;
}

try {
  const ws = new WebSocket(await pageWsUrl());
  await new Promise((resolve, reject) => {
    ws.onopen = resolve;
    ws.onerror = reject;
  });
  let pageError = null;
  ws.onmessage = (event) => {
    const msg = JSON.parse(event.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(JSON.stringify(msg.error)));
      else resolve(msg.result);
    } else if (msg.method === 'Runtime.consoleAPICalled') {
      const text = msg.params.args.map((a) => a.value ?? a.description ?? '').join(' ');
      console.error(`[console.${msg.params.type}] ${text}`);
    } else if (msg.method === 'Runtime.exceptionThrown') {
      pageError = JSON.stringify(msg.params.exceptionDetails).slice(0, 500);
      console.error(`[page exception] ${pageError}`);
    } else if (msg.method === 'Network.loadingFailed') {
      console.error(`[network failed] ${msg.params.errorText} ${msg.params.type ?? ''}`);
    } else if (msg.method === 'Network.responseReceived') {
      const r = msg.params.response;
      if (r.status >= 400) console.error(`[network ${r.status}] ${r.url}`);
    } else if (msg.method === 'Log.entryAdded') {
      console.error(`[log.${msg.params.entry.level}] ${msg.params.entry.text}`);
    }
  };

  await send(ws, 'Page.enable');
  await send(ws, 'Runtime.enable');
  await send(ws, 'Log.enable');
  await send(ws, 'Network.enable');
  await send(ws, 'Emulation.setDeviceMetricsOverride', {
    width: 1280, height: 900, deviceScaleFactor: 1, mobile: false,
  });
  const gl = await evaluate(ws, `(() => {
    const c = document.createElement('canvas');
    const ctx = c.getContext('webgl2') || c.getContext('webgl');
    if (!ctx) return 'NO WEBGL CONTEXT';
    const ext = ctx.getExtension('WEBGL_debug_renderer_info');
    return ext ? String(ctx.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : 'webgl ok (renderer hidden)';
  })()`);
  console.error(`[webgl probe] ${gl}`);
  await send(ws, 'Page.bringToFront');
  await send(ws, 'Emulation.setFocusEmulationEnabled', { enabled: true });
  await send(ws, 'Page.navigate', { url });
  await sleep(3000);
  const frameProbe = await evaluate(ws, `Promise.race([
    new Promise((r) => requestAnimationFrame(() => r('raf-ok'))),
    new Promise((r) => setTimeout(() => r('raf-timeout'), 3000)),
  ]).then((raf) => raf + ' visibility=' + document.visibilityState)`);
  console.error(`[frame probe] ${frameProbe}`);

  // Real-time wait for the Flutter scene (CanvasKit wasm compile +
  // first frame). 90s ceiling; a blank app fails here, loudly.
  let scene = false;
  for (let i = 0; i < 180 && !scene && !pageError; i++) {
    await sleep(500);
    if (i > 0 && i % 20 === 0) {
      const resources = await evaluate(ws,
        `performance.getEntriesByType('resource').map((r) => r.name.split('/').pop() + ':' + Math.round(r.duration) + 'ms').join(' ')`);
      console.error(`[resources @${i / 2}s] ${resources}`);
    }
    // Deep query incl. shadow roots: newer Flutter web may host
    // the scene/canvas inside shadow DOM, invisible to a plain
    // document.querySelector (build runs, no error, rAF ok, yet
    // no light-DOM canvas in runs 52976567650..52982335242).
    scene = await evaluate(ws, `(() => {
      if (!document.querySelector('flutter-view')) return false;
      const deep = (root, sel) => {
        if (root.querySelector && root.querySelector(sel)) return true;
        for (const el of root.querySelectorAll ? root.querySelectorAll('*') : []) {
          if (el.shadowRoot && deep(el.shadowRoot, sel)) return true;
        }
        return false;
      };
      return deep(document, 'canvas') || deep(document, 'flt-scene-host');
    })()`);
  }
  if (!scene) {
    // Capture anyway: the PNG artifact is the evidence of what
    // actually rendered, then fail loudly.
    const dom = await evaluate(ws, 'document.documentElement.outerHTML');
    writeFileSync(domPath, `<!DOCTYPE html>\n${dom}`);
    try {
      const { data } = await send(ws, 'Page.captureScreenshot', {
        format: 'png', fromSurface: true,
      });
      writeFileSync(pngPath, Buffer.from(data, 'base64'));
      console.error(`timeout screenshot written: ${pngPath}`);
    } catch (e) {
      console.error(`timeout screenshot failed: ${e.message}`);
    }
    throw new Error(`flutter scene/canvas never appeared${pageError ? `; page exception: ${pageError}` : ' within 90s'} (see DOM/PNG artifacts + console above)`);
  }
  console.error('flutter scene present; waiting for frames to draw');
  await evaluate(ws, `new Promise((r) =>
    requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 2500))))`);

  const dom = await evaluate(ws, 'document.documentElement.outerHTML');
  writeFileSync(domPath, `<!DOCTYPE html>\n${dom}`);

  const { data } = await send(ws, 'Page.captureScreenshot', {
    format: 'png', fromSurface: true,
  });
  writeFileSync(pngPath, Buffer.from(data, 'base64'));
  console.error(`screenshot written: ${pngPath}`);
  ws.close();
} finally {
  chrome.kill('SIGKILL');
}
