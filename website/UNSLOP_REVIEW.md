# Unslop review

Method: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at as images: desktop home, tablet at 200% text, phone at 250% text (3 screenshots).

## Direction

- Product: a one-page study of one table in a sensor-network forecasting paper, with a tool to inspect each sampling rate.
- Character: exact, outdoors, a little warm.
- World: a thermograph drum at a weather station: buff paper and one amber-brown ink.

## Signs checked

- Surfaces and color: no gradients, glows, blobs or glass. One accent (#994c00) on the shared tower cells, the 25-node marks, the headline figure and the primary buttons. Hairlines are neutral. None found.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, figures in one mono format with three decimals. None found.
- Icons: no emoji or icon set; the legend uses two plain swatches. None found.
- Spacing: steps on a 4px scale; evidence rows share one gap. None found.
- Copy: no greeting, no exclamation marks, no hype words, buttons without trailing periods. None found.
- Components: one chart with two series, direct labels, no gridline numbers, no stat-card sparklines. None found.
- Hero: asymmetric split (paper half, our half), one primary action on the first screen. None found.
- Motion: nothing moves on load; playback is user-started, finite and pauses on a hidden tab. None found.

## Fixed after looking

- Tablet at 200% text: monospace values in the evidence list hyphenated mid-word ("de-grees"). Set `hyphens: manual` on figures and list values.
- Legend: the second swatch label wrapped to an orphan word at desktop width. Added space before the second swatch.
- An earlier QA run found a visually hidden status line and a hidden data table flagged as squeezed text at 250%; the table was replaced by a full text label on the chart, and the status line is hidden after load.

- Phone at 390 px (found in final verification): the chart had a 480 px minimum width inside a scroll box, so the 60 minute row cut off the hollow 8-node marker and its 3.366 label. The chart now draws its viewBox at the box width (300 to 640 px); below 560 px the rate label sits above each row and both value labels stay inside the box. Rechecked on the new phone-home.png: all 4 rows show both markers and both labels.

## Left as is

- At 200% and 250% text the chart's SVG labels stay at their drawn size, so they read smaller than the body text. Every value is repeated in the evidence list and in the chart's text label.

QA after these fixes: 40 of 40 checks pass (qa/qa-report.json, rerun 2026-12-06 after the phone chart fix).
