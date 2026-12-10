"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Day = { day: string; label: string; submissions: number; runs: number; accepted: number };

export function ActivityChart({ data }: { data: Day[] }) {
  const empty = data.every((d) => d.submissions === 0 && d.runs === 0);
  return (
    <div
      className="relative h-44 w-full"
      role="img"
      aria-label={`Activity over the last 7 days: ${data.map((d) => `${d.label} ${d.submissions} submissions, ${d.runs} runs`).join("; ")}`}
    >
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 4, left: -24, bottom: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--color-line)" />
          <XAxis dataKey="label" tickLine={false} axisLine={false} tick={{ fill: "var(--color-ink-muted)", fontSize: 11 }} />
          <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{ fill: "var(--color-ink-muted)", fontSize: 11 }} />
          <Tooltip
            cursor={{ fill: "var(--color-surface-2)" }}
            contentStyle={{ background: "var(--color-surface)", border: "1px solid var(--color-line)", borderRadius: 8, fontSize: 12, color: "var(--color-ink)" }}
          />
          <Bar dataKey="runs" name="Runs" stackId="a" fill="var(--color-accent-track)" />
          <Bar dataKey="submissions" name="Submissions" stackId="a" fill="var(--color-accent)" radius={[3, 3, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
      {empty && <p className="absolute inset-0 grid place-items-center text-xs text-ink-muted">No activity in the last 7 days yet.</p>}
    </div>
  );
}
