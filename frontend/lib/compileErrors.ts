/** Turns g++ / javac messages about the full judge program into positions inside the user's own code. */
export interface CompileError { line: number; column: number; message: string }

const PATTERN: Record<string, RegExp> = {
  cpp: /^[^\s:]*\.(?:cpp|cc):(\d+):(\d+): (?:fatal )?error: (.*)$/i,
  java: /^[^\s:]*\.java:(\d+):() error: (.*)$/i,
};

/**
 * `raw` is the unshifted compiler output, `prefix` the hidden code placed above the user's code, and `userCode` what
 * is in the editor. Errors that point into hidden code are dropped (there is no editor line to mark).
 */
export function parseCompileErrors(raw: string, lang: string, prefix: string, userCode: string): CompileError[] {
  const pattern = PATTERN[lang];
  if (!pattern) return [];
  const offset = prefix.split("\n").length; // hidden lines plus the opening marker line
  const userLines = userCode.replace(/\s+$/, "").split("\n").length;
  const out: CompileError[] = [];
  const seen = new Set<string>();
  for (const text of raw.split("\n")) {
    const m = text.trimEnd().match(pattern);
    if (!m) continue;
    const line = Number(m[1]) - offset;
    if (line < 1 || line > userLines) continue;
    const error = { line, column: m[2] ? Number(m[2]) : 1, message: m[3] };
    const key = `${error.line}:${error.column}:${error.message}`;
    if (!seen.has(key)) { seen.add(key); out.push(error); }
    if (out.length === 10) break;
  }
  return out;
}
