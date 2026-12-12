// Copied from LLM2D runtime/flipstage/staged.ts at 9f66df9 by tools/flipstage/install.py. Do not edit here:
// change it in LLM2D and run the installer again.
// Loading by need, for any slot game (the user, 2026-12-11: "load what's needed now first and then you start playing, and
// more optional things like sound can load later; mascot reactions like max win or big win can load later as long as,
// if they are not loaded yet, the idle stays on"). Written from a diner game and a three-character game staged loading
// (docs/LOADING.md). No framework: a Svelte game mirrors `state` into a `$state` with `onChange`.
//
// The order every game follows (docs/LOADING.md):
//   1. loading screen: what any first spin can draw: board, symbols, win art, a big win's titles, the bonus's pictures,
//      the mascot's rest loop (`loader` jobs, `ready()`);
//   2. as the game shows: the effects sounds and the mascot's most likely reaction (`firstSpin` gate opens after them);
//   3. then: music and the other sound sheets, the mascot's other reactions (`loadRest({ after: gate.promise })`), shop,
//      the other orientation.
// No spin waits for a sound (a one-shot not in yet is not played) or for a mascot reaction (`readyWaitMs: 0`).

export type StagedJob = { name: string; run: () => Promise<unknown> };

/** Jobs run one at a time, in order; any part of the game can wait for one by name. */
export class StagedLoader {
	/** what a game's screen may show: started, every job done, the job running now, the jobs done so far */
	readonly state = { started: false, done: false, pending: '', jobs: [] as string[] };
	private finished = new Set<string>();
	private waits = new Map<string, Promise<void>>();
	private opens = new Map<string, () => void>();
	private listeners = new Set<() => void>();
	private running = false;

	/** Call as the loading screen mounts: from then on `whenLoaded` waits for jobs not yet done. */
	start() {
		this.state.started = true;
		this.emit();
	}

	/** Run the jobs, in order, once (later calls are ignored). A job that throws is logged and counts as done. */
	run(jobs: StagedJob[]) {
		if (this.running) return;
		this.running = true;
		if (!this.state.started) this.start();
		void (async () => {
			for (const job of jobs) {
				this.state.pending = job.name;
				this.emit();
				try {
					await job.run();
				} catch (error) {
					console.error(`[staged] ${job.name}`, error);
				}
				this.mark(job.name);
			}
			this.state.pending = '';
			this.state.done = true;
			this.mark('all');
			// anything awaited under a name no job had resolves too
			for (const open of this.opens.values()) open();
		})();
	}

	/** Resolves once job `name` (or 'all') has finished; at once when staged loading is not in use (tests, replays). */
	whenLoaded(name = 'all'): Promise<void> {
		if (!this.state.started || this.state.done || this.finished.has(name)) return Promise.resolve();
		let w = this.waits.get(name);
		if (!w) this.waits.set(name, (w = new Promise<void>((r) => this.opens.set(name, r))));
		return w;
	}

	/** True once job `name` (or 'all') has finished (always when staged loading is not in use). */
	isLoaded(name = 'all') {
		return !this.state.started || this.state.done || this.finished.has(name);
	}

	/** Every job in `names` is done (the loading screen's TAP TO CONTINUE: `ready(loaderJobs)`). */
	ready(names: readonly string[]) {
		return names.every((n) => this.isLoaded(n));
	}

	onChange(fn: () => void) {
		this.listeners.add(fn);
		return () => this.listeners.delete(fn);
	}

	private mark(name: string) {
		this.finished.add(name);
		if (!this.state.jobs.includes(name) && name !== 'all') this.state.jobs.push(name);
		this.opens.get(name)?.();
		this.emit();
	}

	private emit() {
		for (const fn of this.listeners) fn();
	}
}

/**
 * A gate opened once (the first spin's needs are in: the effects sounds and the mascot's win). What only might be needed
 * waits for it. `promise` resolves at once when `open()` was called before anyone asked.
 */
export const gate = () => {
	let open: () => void = () => undefined;
	const promise = new Promise<void>((r) => (open = r));
	return { promise, open: () => open() };
};

/**
 * A fetch for a sound player (LLMdB's `fetch` option, or any loader that takes one): URLs matching `later` wait for
 * `until()` (e.g. the music and the lazy sheets until the first spin's needs are in), the rest go at once.
 */
export const gatedFetch =
	(later: RegExp, until: () => Promise<unknown>, f: (u: string) => Promise<Response> = (u) => fetch(u)) =>
	(u: string) =>
		later.test(u) ? until().then(() => f(u)) : f(u);

/** Does this round's book need a job first? A round names what it draws; plain spins need nothing past the loader. */
export const roundWaits = async (loader: StagedLoader, needs: readonly string[]) => {
	const t0 = typeof performance === 'undefined' ? Date.now() : performance.now();
	for (const n of needs) await loader.whenLoaded(n);
	return (typeof performance === 'undefined' ? Date.now() : performance.now()) - t0;
};
