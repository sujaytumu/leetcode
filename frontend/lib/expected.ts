/** LeetCode shows "Expected" for your own testcases too: we get it by running the C++ reference solution on that input. */
import { composeProgram, splitTemplate } from "./harness.ts";

/** The judge program for the C++ reference solution; null when this problem has no usable reference or template. */
export function referenceProgram(
  slug: string, starterCode: Record<string, string>, solutions: Record<string, string> | undefined,
): string | null {
  const solution = solutions?.cpp;
  const parts = splitTemplate(starterCode.cpp ?? "", "cpp", { slug, java: starterCode.java });
  return solution && parts ? composeProgram(parts, solution) : null;
}

/** Same comparison as the judge: line endings and trailing whitespace do not matter. */
export function normalizeOutput(text: string): string {
  return text.replace(/\r\n?/g, "\n").split("\n").map((l) => l.trimEnd()).join("\n").trimEnd();
}

/** The server cuts long output and ends it with "…"; two cut outputs cannot be compared honestly. */
export function compareOutput(actual: string, expected: string): "match" | "differ" | "unknown" {
  if (actual.endsWith("…") || expected.endsWith("…")) return "unknown";
  return normalizeOutput(actual) === normalizeOutput(expected) ? "match" : "differ";
}
