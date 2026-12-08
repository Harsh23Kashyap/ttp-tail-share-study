import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Predictor { key: string; name: string; mse: number; n: number; display: string; claim: string; evidence: string }
interface Ratio { a: string; b: string; value: number; ci: number[]; sessions: number; display: string[]; claim: string; evidence: string }
interface Tail { share: number; ci: number[]; fraction: number; display: string[]; claim: string }

const PREFS_KEY = "ttp-bench-prefs";
const REFERENCE = "ttp_probabilistic";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
let current: StudyData | null = null;
let chosen = "ttp_point_estimate";
let playback: Playback | null = null;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function drawRibbon(tail: Tail): void {
  const host = document.querySelector<HTMLElement>("#ribbon-chart")!;
  const W = 600, track = 28;
  const chunkW = Math.max(W * tail.fraction, 3);
  const shareW = W * tail.share;
  const lo = W * tail.ci[0], hi = W * tail.ci[1];
  host.innerHTML = `
    <p class="lbl">All test chunks</p>
    <svg viewBox="0 0 ${W} ${track}" aria-hidden="true" focusable="false">
      <rect class="track" x="0.5" y="0.5" width="${W - 1}" height="${track - 1}" rx="3"></rect>
      <rect class="seg" data-step="1" x="${W - chunkW}" y="0" width="${chunkW}" height="${track}" rx="1"></rect>
    </svg>
    <p class="note" data-step="1">Slow chunks: ${tail.display[3]}% of chunks</p>
    <p class="lbl">Squared-error reduction, point estimate minus probabilistic</p>
    <svg viewBox="0 0 ${W} ${track + 14}" aria-hidden="true" focusable="false">
      <rect class="track" x="0.5" y="0.5" width="${W - 1}" height="${track - 1}" rx="3"></rect>
      <rect class="seg" data-step="2" x="${W - shareW}" y="0" width="${shareW}" height="${track}" rx="1"></rect>
      <path class="ci" data-step="2" d="M${W - hi} ${track + 3} v10 M${W - hi} ${track + 8} H${W - lo} M${W - lo} ${track + 3} v10"></path>
    </svg>
    <p class="note" data-step="2">Slow chunks: ${tail.display[0]} of the reduction; the bracket marks the 95% CI, ${tail.display[1]} to ${tail.display[2]}</p>`;
  host.setAttribute("role", "img");
  host.setAttribute("aria-label", `Slow chunks are ${tail.display[3]}% of test chunks and ${tail.display[0]} of the error reduction`);
}

function showStep(i: number): void {
  document.querySelectorAll<HTMLElement | SVGElement>("#ribbon-chart [data-step]").forEach((node) => {
    node.classList.toggle("off", Number(node.dataset.step) > i);
  });
}

function setupPlayback(): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const apply = () => {
    const reduce = reducedMotion.matches;
    play.hidden = reduce;
    pause.hidden = reduce;
    state.hidden = reduce;
    if (reduce) showStep(2);
  };
  playback = new Playback(3, 900, showStep, (s) => { state.textContent = s; });
  play.onclick = () => { playback!.reset(); playback!.play(); };
  pause.onclick = () => playback!.pause();
  reducedMotion.addEventListener("change", apply);
  showStep(2);
  apply();
}

function renderBench(data: StudyData): void {
  const preds = data.predictors as Predictor[];
  const ratios = data.ratios as Ratio[];
  const picker = document.querySelector<HTMLElement>("#picker")!;
  const result = document.querySelector<HTMLElement>("#result")!;
  picker.replaceChildren(...preds.filter((p) => p.key !== REFERENCE).map((p) => {
    const b = el("button", p.name);
    b.type = "button";
    b.dataset.predictor = p.key;
    b.setAttribute("aria-pressed", String(p.key === chosen));
    b.onclick = () => { chosen = p.key; writePrefs(PREFS_KEY, { predictor: chosen }); renderBench(data); };
    return b;
  }));
  const a = preds.find((p) => p.key === chosen)!;
  const ref = preds.find((p) => p.key === REFERENCE)!;
  const ratio = ratios.find((r) => r.a === a.key && r.b === REFERENCE);
  const rows = el("dl", undefined, "pair-list");
  const row = (k: string, v: string, cls = "") => { const d = el("div"); d.append(el("dt", k), el("dd", v, cls)); rows.append(d); };
  row(`${a.name}, MSE (s squared)`, a.display, "fig strong");
  row(`${ref.name}, MSE (s squared)`, ref.display, "fig");
  row("Chunks in each", a.n.toLocaleString("en-US"), "fig");
  if (ratio) row("Error ratio to the probabilistic TTP", `${ratio.display[0]} (95% CI ${ratio.display[1]} to ${ratio.display[2]}, ${ratio.sessions} sessions)`, "fig");
  const note = ratio
    ? el("p", `The ratio and its session-bootstrap interval are claim ${ratio.claim}.`, "muted")
    : el("p", "No ratio with an interval was computed for this pair, so the bench shows the two errors side by side only.", "muted");
  const ev = el("p", undefined, "evidence");
  ev.append("Stored at ", el("code", a.evidence), ` (claim ${a.claim}${ratio ? ", " + ratio.claim : ""})`);
  result.replaceChildren(el("h3", `${a.name} against the probabilistic TTP`), rows, note, ev);
}

function renderClaims(data: StudyData): void {
  const labels = (data.labels ?? {}) as Record<string, string>;
  document.querySelector("#claim-list")!.replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("strong", c.id + " "), c.text, el("span", labels[c.id] ? ` (${labels[c.id]})` : "", "muted"));
    return li;
  }));
}

function exportRecord(): void {
  if (!current) return;
  const preds = current.predictors as Predictor[];
  const ratios = current.ratios as Ratio[];
  const a = preds.find((p) => p.key === chosen)!;
  const ref = preds.find((p) => p.key === REFERENCE)!;
  const ratio = ratios.find((r) => r.a === a.key && r.b === REFERENCE) ?? null;
  const ids = ratio ? [a.claim, ratio.claim] : [a.claim];
  downloadJson(`ttp-comparison-${a.key}.json`, {
    kind: "ttp-bench-comparison",
    setting: "held-out Puffer day, all test chunks",
    predictor: { key: a.key, mse: a.mse, n: a.n, evidence: a.evidence },
    reference: { key: ref.key, mse: ref.mse, n: ref.n, evidence: ref.evidence },
    ratio: ratio ? { value: ratio.value, ci95: ratio.ci, sessions: ratio.sessions, evidence: ratio.evidence } : null,
  }, current, ids);
}

function render(data: StudyData): void {
  current = data;
  const saved = readPrefs(PREFS_KEY, { predictor: "ttp_point_estimate" });
  const keys = (data.predictors as Predictor[]).map((p) => p.key);
  chosen = typeof saved.predictor === "string" && keys.includes(saved.predictor) && saved.predictor !== REFERENCE ? saved.predictor : "ttp_point_estimate";
  drawRibbon(data.tail as Tail);
  if (!playback) setupPlayback(); else showStep(2);
  renderBench(data);
  renderClaims(data);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.predictors) || !Array.isArray(data.ratios) || typeof data.tail !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
document.querySelector("#export")!.addEventListener("click", exportRecord);
void start();
