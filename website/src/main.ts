import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface RateRow {
  rate_min: string;
  mae_8node: string;
  mae_25node: string;
  gap: string;
  ci_low: string;
  ci_high: string;
  composition: string;
  interval_includes_zero: boolean;
}

const PREFS_KEY = "stf-tradeoffs-prefs";
const SHARED_TOWERS = 8;
const ALL_TOWERS = 25;
const SVG_NS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

let data: StudyData;
let rows: RateRow[] = [];
let prefs = { rate: "60", compare: "" };
let playback: Playback | undefined;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function svg(tag: string, attrs: Record<string, string>, text?: string): SVGElement {
  const e = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

function rowFor(rate: string): RateRow | undefined {
  return rows.find((r) => r.rate_min === rate);
}

function renderTowers(): void {
  const strip = document.querySelector<HTMLElement>("#tower-strip")!;
  strip.replaceChildren();
  for (let i = 0; i < ALL_TOWERS; i++) strip.append(el("span", undefined, i < SHARED_TOWERS ? "cell shared" : "cell other"));
}

function renderRateOptions(): void {
  const box = document.querySelector<HTMLElement>("#rate-options")!;
  box.replaceChildren();
  for (const r of rows) {
    const label = el("label", undefined, "rate-option");
    const input = el("input");
    input.type = "radio";
    input.name = "rate";
    input.value = r.rate_min;
    input.id = `rate-${r.rate_min}`;
    input.checked = r.rate_min === prefs.rate;
    input.addEventListener("change", () => setRate(r.rate_min));
    label.append(input, document.createTextNode(` ${r.rate_min} minutes`));
    box.append(label);
  }
  const compare = document.querySelector<HTMLSelectElement>("#compare")!;
  compare.replaceChildren(new Option("No second rate", ""));
  for (const r of rows) compare.append(new Option(`${r.rate_min} minutes`, r.rate_min));
  compare.value = rowFor(prefs.compare) ? prefs.compare : "";
  compare.onchange = () => { prefs.compare = compare.value; save(); renderEvidence(); };
}

function evidenceCard(r: RateRow, role: string): HTMLElement {
  const card = el("article", undefined, "ev-card");
  card.id = role === "selected" ? "ev-selected" : "ev-compare";
  card.append(el("h3", `${r.rate_min} minute rate, 8 shared towers`));
  const dl = el("dl", undefined, "pair-list");
  const add = (k: string, v: string, id?: string) => {
    const dt = el("dt", k);
    const dd = el("dd", v, "fig");
    if (id) dd.id = id;
    dl.append(dt, dd);
  };
  const p = role === "selected" ? "ev" : "cmp";
  add("8-node VAR MAE", `${r.mae_8node} degrees C`, `${p}-mae8`);
  add("25-node VAR MAE", `${r.mae_25node} degrees C`, `${p}-mae25`);
  add("Gap, 8-node minus 25-node", r.gap, `${p}-gap`);
  add("95% interval", `${r.ci_low} to ${r.ci_high}`, `${p}-ci`);
  add("Interval includes zero", r.interval_includes_zero ? "yes, uncertain at this rate alone" : "no, clear at this rate", `${p}-zero`);
  add("Composition term", r.composition, `${p}-comp`);
  card.append(dl);
  return card;
}

function renderEvidence(): void {
  const box = document.querySelector<HTMLElement>("#evidence")!;
  box.replaceChildren();
  const sel = rowFor(prefs.rate);
  if (sel) box.append(evidenceCard(sel, "selected"));
  const cmp = rowFor(prefs.compare);
  if (cmp && cmp !== sel) box.append(evidenceCard(cmp, "compare"));
  renderChart();
}

function renderChart(): void {
  const chart = document.querySelector<SVGSVGElement>("#dumbbell")!;
  chart.replaceChildren();
  const box = chart.parentElement?.clientWidth ?? 640;
  const w = Math.round(Math.min(640, Math.max(300, box || 640)));
  const narrow = w < 560;
  const values = rows.flatMap((r) => [parseFloat(r.mae_8node), parseFloat(r.mae_25node)]);
  const lo = Math.min(...values) - 0.3;
  const hi = Math.max(...values) + 0.3;
  const x0 = narrow ? 64 : 150, x1 = w - (narrow ? 64 : 40), top = narrow ? 64 : 40, step = narrow ? 66 : 52;
  const height = top + (rows.length - 1) * step + 30;
  chart.setAttribute("viewBox", `0 0 ${w} ${height}`);
  const x = (v: number) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  chart.append(svg("text", { x: String(narrow ? 12 : x0), y: "18", class: "axis-label" }, "lower error is to the left"));
  rows.forEach((r, i) => {
    const y = top + i * step;
    const a = parseFloat(r.mae_8node), b = parseFloat(r.mae_25node);
    const isSel = r.rate_min === prefs.rate || r.rate_min === prefs.compare;
    const bandTop = narrow ? y - 42 : y - 22;
    if (isSel) chart.append(svg("rect", { x: "0", y: String(bandTop), width: String(w), height: narrow ? "62" : "44", class: "band" }));
    chart.append(svg("text", { x: "12", y: String(narrow ? y - 20 : y + 5), class: "row-label" }, `${r.rate_min} minutes`));
    chart.append(svg("line", { x1: String(x(b)), x2: String(x(a)), y1: String(y), y2: String(y), class: "stem" }));
    chart.append(svg("circle", { cx: String(x(a)), cy: String(y), r: "7", class: "dot-8" }));
    chart.append(svg("circle", { cx: String(x(b)), cy: String(y), r: "7", class: "dot-25" }));
    chart.append(svg("text", { x: String(x(a) + 12), y: String(y + 5), class: "val" }, r.mae_8node));
    chart.append(svg("text", { x: String(x(b) - 12), y: String(y + 5), class: "val val-25", "text-anchor": "end" }, r.mae_25node));
  });
  chart.setAttribute("aria-label", "MAE in degrees C on the 8 shared towers. " + rows.map((r) => `${r.rate_min} minutes: 8-node ${r.mae_8node}, 25-node ${r.mae_25node}`).join("; "));
}

let chartWidth = 0;
function watchChartWidth(): void {
  const region = document.querySelector<SVGSVGElement>("#dumbbell")?.parentElement;
  if (!region || typeof ResizeObserver === "undefined") return;
  let resizeFrame = 0;
  new ResizeObserver(() => {
    cancelAnimationFrame(resizeFrame);
    resizeFrame = requestAnimationFrame(() => {
      const now = region.clientWidth;
      if (Math.abs(now - chartWidth) < 8) return;
      chartWidth = now;
      renderChart();
    });
  }).observe(region);
}

function renderClaims(): void {
  const list = document.querySelector<HTMLElement>("#claim-list")!;
  list.replaceChildren();
  for (const c of data.claims) {
    const li = el("li");
    li.append(el("span", c.id, "claim-id"), document.createTextNode(` ${c.text}`));
    list.append(li);
  }
}

function save(): void {
  writePrefs(PREFS_KEY, prefs);
}

function setRate(rate: string): void {
  if (!rowFor(rate)) return;
  prefs.rate = rate;
  const input = document.querySelector<HTMLInputElement>(`#rate-${rate}`);
  if (input) input.checked = true;
  save();
  renderEvidence();
}

function setupPlayback(): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const note = document.querySelector<HTMLElement>("#reduced-note")!;
  const applyMotion = () => {
    play.hidden = reducedMotion.matches;
    state.hidden = reducedMotion.matches;
    note.hidden = !reducedMotion.matches;
  };
  applyMotion();
  reducedMotion.addEventListener("change", applyMotion);
  playback = new Playback(rows.length, 900, (i) => setRate(rows[i].rate_min), (s) => {
    state.textContent = s === "playing" ? "Playing" : s === "paused" ? "Paused" : "Done";
    play.textContent = s === "playing" ? "Pause" : "Step through the four rates";
  });
  let playing = false;
  play.onclick = () => {
    if (playing) { playback!.pause(); playing = false; return; }
    playback!.reset();
    playing = true;
    playback!.play();
  };
  document.addEventListener("visibilitychange", () => { if (document.hidden) playing = false; });
}

function setupExport(): void {
  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const picked = [prefs.rate, prefs.compare].filter((r, i, a) => r && rowFor(r) && a.indexOf(r) === i);
    downloadJson(`var-shared-towers-${picked.join("-vs-")}min.json`, {
      setting: "VAR, 8-node and 25-node runs scored on the 8 shared towers",
      rates: picked.map((r) => rowFor(r)),
    }, data, ["C1", "C3", "C4", "C5"]);
  };
}

function render(d: StudyData): void {
  data = d;
  rows = (d.rates as RateRow[]) ?? [];
  if (!Array.isArray(rows) || rows.length === 0) throw new Error("no rate rows");
  prefs = readPrefs(PREFS_KEY, { rate: "60", compare: "" });
  if (!rowFor(prefs.rate)) prefs.rate = "60";
  renderTowers();
  renderRateOptions();
  renderEvidence();
  renderClaims();
  setupPlayback();
  setupExport();
  watchChartWidth();
  document.querySelector<HTMLButtonElement>("#open-example")!.onclick = () => {
    setRate("60");
    document.querySelector<HTMLElement>("#tool")!.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
    document.querySelector<HTMLInputElement>("#rate-60")?.focus();
  };
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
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
void start();
