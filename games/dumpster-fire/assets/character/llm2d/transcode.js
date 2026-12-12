// FlipStage worker (classic worker), in one of two roles.
//
// Transcoder (the default): KTX2 (XUASTC LDR 4x4) -> ASTC 4x4 / BC7 / RGBA32, with Basis Universal's transcoder
// (Apache-2.0), bundled with the game: no request leaves the game's own files.
//
// Pack store (`init` with role 'store'): downloads the character's packs straight into the page's private disk store
// (the Origin Private File System) and keeps them open there; for each frame the page wants, it reads the frame's
// bytes with a synchronous file read (about 0.04 ms) into a buffer the page lent it and passes them straight to the
// transcoder the page chose, over a channel between the two workers. The packs never sit in memory, the page's thread
// does no more than before, and no transcoder holds a file (any of them can stop when the device needs fewer).
let Module = null;
const TF = { astc: 10, bc7: 6, rgba: 13 }; // basist::transcoder_texture_format (cTFASTC_4x4, cTFBC7_RGBA, cTFRGBA32)

// ---- transcoder ----

// jobs run one per task (a channel, not setTimeout: nested timeouts are held back 4 ms each)
const queue = [];
const tick = new MessageChannel();
tick.port1.onmessage = () => {
  const m = queue.shift();
  if (m) transcode(m);
  if (queue.length) tick.port2.postMessage(0);
};
function enqueue(m) {
  queue.push(m);
  if (queue.length === 1) tick.port2.postMessage(0);
}

function transcode(m) {
  // the KTX2 is the first `len` bytes of `bytes` (a reused buffer). `out`: a buffer to transcode into when it is big
  // enough (reused: no allocation per frame). Both go back to the page with the answer (`back`, `data`).
  const t0 = performance.now();
  const back = m.bytes || null;
  let out = m.out || null;
  let file = null;
  try {
    file = new Module.KTX2File(new Uint8Array(m.bytes, 0, m.len || m.bytes.byteLength));
    if (!file.isValid()) throw new Error('invalid ktx2');
    const w = file.getWidth(), h = file.getHeight();
    if (!file.startTranscoding()) throw new Error('startTranscoding failed');
    const tf = TF[m.format];
    const size = file.getImageTranscodedSizeInBytes(0, 0, 0, tf);
    const dst = out && out.byteLength >= size ? new Uint8Array(out, 0, size) : new Uint8Array(size);
    if (dst.buffer === out) out = null;
    if (!file.transcodeImage(dst, 0, 0, 0, tf, 0, -1, -1)) throw new Error('transcode failed');
    // test pages only: act like a CPU `slowdown` times slower (the worker stays busy, as on a slow phone)
    if (m.slowdown > 1) { const until = performance.now() + (performance.now() - t0) * (m.slowdown - 1); while (performance.now() < until); }
    const give = [dst.buffer, back, out].filter(Boolean);
    self.postMessage({ t: 'done', id: m.id, w, h, format: m.format, data: dst.buffer, size, ms: performance.now() - t0, back, spare: out }, give);
  } catch (err) {
    self.postMessage({ t: 'error', id: m.id, error: String(err), back, spare: out }, [back, out].filter(Boolean));
  } finally {
    if (file) { file.close(); file.delete(); }
  }
}

// ---- pack store ----

/** pack key -> { handle, name, at (bytes written so far), done, failed, waiting (reads past `at`) } (open files in the
 * disk store); transcoder id -> its channel */
const files = new Map();
const links = new Map();
let dir = null;

async function store(m) {
  // download `url` into the disk store as `name` (streamed: never whole in memory) and keep it open for reading.
  // The page hears back as soon as the file is open and the download has started: a frame can be read as soon as its
  // bytes are written (the first frame need not wait for the whole pack). Anything that fails before then answers
  // `ok: false`: the page keeps that pack in memory instead (the browser's HTTP cache has whatever this download took).
  // A failure after it fails the reads still waiting, and every later one, with `read:` (the page then fetches the pack
  // into memory).
  let handle = null;
  let f = null;
  try {
    if (!(self.navigator && navigator.storage && navigator.storage.getDirectory)) throw new Error('no store');
    dir ??= await navigator.storage.getDirectory();
    // files earlier sessions left (a crash, a closed tab): removed unless another tab still has them open
    if (m.sweep) {
      const old = [];
      for await (const [n] of dir.entries()) if (n.startsWith(m.sweep) && !n.startsWith(m.prefix)) old.push(n);
      for (const n of old) await dir.removeEntry(n).catch(() => undefined);
    }
    const fh = await dir.getFileHandle(m.name, { create: true });
    if (!fh.createSyncAccessHandle) throw new Error('no sync access');
    handle = await fh.createSyncAccessHandle();
    handle.truncate(0);
    const r = await fetch(m.url);
    if (!r.ok) throw new Error(`${r.status}`);
    f = { handle, name: m.name, at: 0, done: false, failed: null, waiting: [] };
    files.set(m.key, f);
    self.postMessage({ t: 'stored', id: m.id, ok: true, size: Number(r.headers.get('content-length')) || 0 });
    // into one reused buffer where the stream allows it (a pack's worth of chunks left to the garbage collector
    // would stay in this worker's memory: it allocates nothing afterwards)
    let byob = null;
    try { byob = r.body.getReader({ mode: 'byob' }); } catch { byob = null; }
    const rd = byob ?? r.body.getReader();
    let buf = new ArrayBuffer(262144);
    for (;;) {
      const { done, value } = byob ? await byob.read(new Uint8Array(buf)) : await rd.read();
      if (done) break;
      f.at += handle.write(value, { at: f.at });
      if (byob) buf = value.buffer;
      if (f.waiting.length) drain(f);
    }
    handle.flush();
    f.done = true;
    drain(f);
    // the size the page counts as downloaded, when the server sent no length
    self.postMessage({ t: 'held', key: m.key, size: f.at });
  } catch (err) {
    if (f) {
      // mid-download: the reads waiting, and every later one, fail; the page fetches this pack into memory
      f.failed = String(err);
      drain(f);
      if (files.get(m.key) === f) {
        files.delete(m.key);
        try { handle.close(); } catch { /* closed by 'close' */ }
        await dir.removeEntry(m.name).catch(() => undefined);
      }
      return;
    }
    if (handle) {
      handle.close();
      await dir.removeEntry(m.name).catch(() => undefined);
    }
    self.postMessage({ t: 'stored', id: m.id, ok: false, error: String(err) });
  }
}

/** the waiting reads whose bytes are now written (all of them once the pack is done or failed) */
function drain(f) {
  const later = [];
  for (const m of f.waiting) (f.done || f.failed || m.off + m.len <= f.at ? read : (x) => later.push(x))(m, f);
  f.waiting = later;
}

/** a frame's bytes read into the lent buffer and sent on to transcoder `to` with the rest of the job; a frame not yet
 * written waits for its bytes */
function forward(m) {
  const f = files.get(m.key);
  if (f && !f.done && !f.failed && m.off + m.len > f.at) f.waiting.push(m);
  else read(m, f);
}

function read(m, f) {
  const port = links.get(m.to);
  try {
    if (!f) throw new Error('pack not held');
    if (f.failed) throw new Error(f.failed);
    if (!port) throw new Error('no such transcoder');
    const n = f.handle.read(new Uint8Array(m.bytes, 0, m.len), { at: m.off });
    if (n !== m.len) throw new Error(`${n} of ${m.len} bytes`);
    port.postMessage({ t: 'job', id: m.id, bytes: m.bytes, len: m.len, out: m.out, format: m.format, slowdown: m.slowdown }, [m.bytes, m.out].filter(Boolean));
  } catch (err) {
    self.postMessage({ t: 'error', id: m.id, error: 'read: ' + String(err), back: m.bytes, spare: m.out }, [m.bytes, m.out].filter(Boolean));
  }
}

// ---- messages ----

self.onmessage = async (e) => {
  const m = e.data;
  switch (m.t) {
    case 'init':
      if (m.role !== 'store') {
        try {
          importScripts(m.base + 'basis_transcoder.js');
          // eslint-disable-next-line no-undef
          Module = await BASIS({ locateFile: (f) => m.base + f });
          Module.initializeBasis();
        } catch (err) {
          // told to the page, so create() rejects (and the game keeps its fallback) instead of waiting forever
          self.postMessage({ t: 'init-error', error: String((err && err.message) || err) + ' (base ' + m.base + ')' });
          return;
        }
      }
      self.postMessage({ t: 'ready' });
      return;
    case 'job':
      return enqueue(m);
    case 'from-store':
      // the store's channel: frames arrive on it already read
      m.port.onmessage = (ev) => enqueue(ev.data);
      return;
    case 'mem':
      // QA: the transcoder's WebAssembly memory (it only grows)
      self.postMessage({ t: 'mem', id: m.id, bytes: Module && Module.HEAP8 ? Module.HEAP8.length : 0 });
      return;
    // ---- store ----
    case 'store':
      return store(m);
    case 'link':
      links.set(m.to, m.port);
      return;
    case 'unlink':
      links.get(m.to)?.close();
      links.delete(m.to);
      return;
    case 'fwd':
      return forward(m);
    case 'close':
      // the character is gone: close and remove its files
      for (const [k, f] of files) {
        // a download still running stops at its next write
        f.failed = 'closed';
        drain(f);
        files.delete(k);
        f.handle.close();
        if (dir) await dir.removeEntry(f.name).catch(() => undefined);
      }
      return;
  }
};
