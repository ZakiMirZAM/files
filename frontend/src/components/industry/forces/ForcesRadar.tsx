// Radar chart of the reader's own five ratings (recharts RadarChart).
// Nothing drawn until at least one rating exists. Five fixed axes.
// No fill colour implying good or bad. Accessible text alternative.
// A second, dashed outline shows the reader's five-years-out ratings, drawn
// only once at least one of those exists.

import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  Radar,
  ResponsiveContainer,
} from "recharts";
import { FIVE_YEARS_OUT } from "../../../lib/forceForecastCopy";
import { CHART } from "../../../lib/chartTheme";

type ForceKey = "entry" | "rivalry" | "substitutes" | "buyers" | "suppliers";

interface ForcesRadarProps {
  ratings: Partial<Record<ForceKey, number>>;
  futureRatings?: Partial<Record<ForceKey, number>>;
}

const AXES: { key: ForceKey; label: string }[] = [
  { key: "entry", label: "Entry" },
  { key: "rivalry", label: "Rivalry" },
  { key: "buyers", label: "Buyers" },
  { key: "substitutes", label: "Substitutes" },
  { key: "suppliers", label: "Suppliers" },
];

const listed = (r: Partial<Record<ForceKey, number>>) =>
  AXES.filter((a) => r[a.key] != null)
    .map((a) => `${a.label}: ${r[a.key]}`)
    .join("; ");

export function ForcesRadar({ ratings, futureRatings = {} }: ForcesRadarProps) {
  const hasNow = AXES.some((a) => ratings[a.key] != null);
  const hasFuture = AXES.some((a) => futureRatings[a.key] != null);
  if (!hasNow && !hasFuture) return null;
  // The dashed outline needs all five: an unrated axis would plot at the
  // centre and read as a rating of 0. Until then the ratings are listed.
  const futureComplete = AXES.every((a) => futureRatings[a.key] != null);

  const data = AXES.map((a) => ({
    axis: a.label,
    value: ratings[a.key] ?? 0,
    future: futureRatings[a.key] ?? 0,
  }));

  return (
    <div className="mt-4">
      <p className="eyebrow mb-2">Your Ratings</p>
      <div className="w-full max-w-sm mx-auto" style={{ height: 260 }}>
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={data} cx="50%" cy="50%" outerRadius="75%">
            <PolarGrid stroke={CHART.grid} />
            <PolarAngleAxis
              dataKey="axis"
              tick={{ fill: CHART.axis, fontSize: 11 }}
            />
            {hasNow && (
              <Radar
                dataKey="value"
                stroke={CHART.gold}
                strokeOpacity={0.7}
                fill={CHART.gold}
                fillOpacity={0.08}
                strokeWidth={CHART.line}
                dot={{ r: 3, fill: CHART.gold, fillOpacity: 0.9 }}
              />
            )}
            {futureComplete && (
              <Radar
                dataKey="future"
                stroke={CHART.axis}
                fill="none"
                strokeWidth={CHART.line}
                strokeDasharray="4 3"
                dot={{ r: 2.5, fill: "rgba(255,255,255,0.7)" }}
              />
            )}
          </RadarChart>
        </ResponsiveContainer>
      </div>
      {futureComplete && (
        <p className="text-[0.7rem] text-white/55 text-center mt-1">
          <span className="text-gold">Solid: today</span>
          <span className="mx-2">·</span>
          <span>Dashed: {FIVE_YEARS_OUT.toLowerCase()}</span>
        </p>
      )}
      {hasFuture && !futureComplete && (
        <p className="text-[0.7rem] text-white/55 text-center mt-1">
          {FIVE_YEARS_OUT}: {listed(futureRatings)}. The dashed outline appears once all five are rated.
        </p>
      )}
      {/* Screen reader text */}
      <p className="sr-only">
        {`Force ratings today: ${listed(ratings) || "none"}.`}
        {hasFuture ? ` ${FIVE_YEARS_OUT}: ${listed(futureRatings)}.` : ""}
      </p>
    </div>
  );
}
