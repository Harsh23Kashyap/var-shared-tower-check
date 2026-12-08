# UI spec

## Audience and job

A researcher in sensing or forecasting who has read the paper's abstract. In under a minute they should learn the question (does the 25-node VAR still beat the 8-node VAR when both are scored on the same towers), the answer with its interval and denominators, and the control beside it. Then they pick a sampling rate, read its evidence, compare it with a second rate and export a record that a bundled checker accepts.

## Direction

- Product: a one-page study of one table in a sensor-network forecasting paper, plus a small tool to inspect each sampling rate.
- Character: exact, outdoors, a little warm.
- World: a weather station's thermograph drum: buff chart paper, a single amber-brown ink trace, pencilled annotations, tower numbers stencilled on a field map.
- Signature: a tower strip of 25 sensor cells with the 8 towers both runs forecast marked in ink, set beside one dumbbell chart (8-node MAE to 25-node MAE per rate, on the shared 8 towers).
- Avoid: dashboard tiles, gradient heroes, uppercase tracked labels, more than one chart.

## Type pairing

- Headings: Avenir Next Condensed, weight 500 (fallback: Avenir Next, Helvetica Neue, sans-serif). Condensed reads like station stencils and keeps long headings on fewer lines at 250% text.
- Body: Iowan Old Style (fallback: Palatino, Georgia, serif), 1.0625rem, line height 1.55.
- Figures: SF Mono or ui-monospace, tabular, three decimals as in claims.json.

## Palette and contrast

Declared in palette.json, checked by `prt contrast`.

- Light: paper #f6f1e7, ink #2a2118, muted ink #5c5045, accent amber-brown #994c00 (6.2:1 on white, used for the shared towers, the 25-node dot and the primary button), hairline #d8cdbb, 8-node dot #5c5045.
- Dark: night #1a1612, ink #efe6d8, muted #bfb2a0, accent #e8a55e, hairline #3d342b.
- The accent appears in three places per screen: the shared-tower cells, the 25-node marks and the primary action.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Section gap 48, inside a group 12. Max text measure 68ch.

## Layout archetype

Thermograph-log split. First screen: question and the paper's claim on the left, our measured answer with the control on the right (stacks below 52rem). Below: the tower strip and the rate tool, then disclosures for the paper, reproduction, extension, methods and limits, evidence, sources and licenses.

## Signature visualisation

One SVG dumbbell chart, four rows (15, 30, 45, 60 minutes). Each row draws a line from the 8-node MAE (hollow muted dot) to the 25-node MAE (solid amber dot) with both values labelled directly; no gridline numbers. The selected rate row gets a pale band. A text table under the chart repeats every value for screen readers.

## Control states

Buttons and selects: rest (hairline border on paper), hover (paper one step darker), focus (3px ink outline, 2px offset), pressed (inset 1px), disabled (muted ink, no pointer). Rate selector is a radio group; compare is a select; export and play are buttons. Minimum target 44px.

## Motion

One user-started playback that steps through the four rates once (900 ms per step), pauses on a hidden tab, and is replaced by a static note under reduced motion. Row band changes with a 150 ms opacity fade. Nothing moves on load.

## Copy tone

Plain declaratives, sentence case, numbers with denominators and units (degrees C, minutes). The paper's result and ours are stated in separate sections with their own headings. No exclamation marks.

## References and the decision each informed

1. Paper Table 2 layout (arXiv 2511.05179v2): rows by sampling rate, so the chart and selector are by rate too.
2. Thermograph chart paper at weather stations: the buff paper ground and one ink colour.
3. Cleveland dot plots (Cleveland, The Elements of Graphing Data): a dumbbell, not paired bars, because the gap is the subject.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no uppercase tracked labels, one accent, one chart, sentence-case buttons without trailing periods.
5. WCAG 2.2 reflow (1.4.10): label and value lists stack at 250% text instead of squeezing into columns.
