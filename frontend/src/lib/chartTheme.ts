/**
 * Chart colors and line style, written once.
 *
 * Every value here is a color the app already used; charts read them from this
 * module so two charts never show the same thing in two shades.
 */
export const CHART = {
  gold: "#c9a84c",
  gain: "#9dd093",
  loss: "#df8884",
  /** Axis text and reference lines. */
  axis: "rgba(255,255,255,0.55)",
  grid: "rgba(201,168,76,0.08)",
  /** Width of a data line. */
  line: 1.5,
} as const;

/** Categorical series colors, in the order a chart assigns them. */
export const CHART_SERIES: readonly string[] = [
  CHART.gold,
  "#8fa8c9",
  "#b6a3d1",
  "#7fc2c2",
  "#c9b38c",
  CHART.gain,
  CHART.loss,
];
