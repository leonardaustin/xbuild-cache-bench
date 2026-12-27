import { mean, rollups, deviation } from "d3";
import Papa from "papaparse";
import { z } from "zod";

export const revision = "base";

const record = z.object({ time: z.number(), sample: z.number() });

export function summarise(csv: string, width: number) {
  const parsed = Papa.parse(csv, {
    header: true,
    dynamicTyping: true,
    skipEmptyLines: true,
  });
  const series = parsed.data.map((row) => record.parse(row));
  return rollups(
    series,
    (rows) => ({
      average: mean(rows, (r) => r.sample),
      spread: deviation(rows, (r) => r.sample),
      count: rows.length,
    }),
    (r) => Math.floor(r.time / width),
  ).map(([bin, stats]) => ({ bin, ...stats }));
}

export function signal(count: number, period: number) {
  return Papa.unparse(
    Array.from({ length: count }, (_, time) => ({
      time,
      sample: Math.sin((2 * Math.PI * time) / period),
    })),
  );
}

// PR baseline
