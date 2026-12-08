import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { formatInput, formatInputParts, formatOutput } from "../lib/example.ts";

const TWO_SUM = `import sys

def solve(nums, target):
    pass

def main():
    lines = sys.stdin.read().splitlines()
    pos = 0
    nums_len = int(lines[pos]); pos += 1
    nums = list(map(int, lines[pos].split())) if nums_len > 0 else []; pos += 1
    target = int(lines[pos]); pos += 1
    result = solve(nums, target)
    print(" ".join(map(str, result)))

if __name__ == "__main__":
    main()
`;

test("named arguments and list output, as on LeetCode", () => {
  assert.equal(formatInput(TWO_SUM, "4\n2 7 11 15\n9\n"), "nums = [2,7,11,15], target = 9");
  assert.equal(formatOutput(TWO_SUM, "0 1\n"), "[0,1]");
  assert.equal(formatInput(TWO_SUM, "0\n\n5\n"), "nums = [], target = 5");
  assert.equal(formatOutput(TWO_SUM, "\n"), "[]");
});

test("arguments are also available as name/value pairs", () => {
  assert.deepEqual(formatInputParts(TWO_SUM, "4\n2 7 11 15\n9\n"), [
    { name: "nums", value: "[2,7,11,15]" },
    { name: "target", value: "9" },
  ]);
});

test("unknown layouts fall back to null instead of guessing", () => {
  assert.equal(formatInput("def main():\n    x = 1\n\nif __name__", "1"), null);
  assert.equal(formatInput("no main here", "1"), null);
});

// Every sample of every seeded problem must format, so no problem silently keeps the raw display.
test("every seeded problem's samples format", () => {
  const url = new URL("../../backend/src/main/resources/seed/problems.json", import.meta.url);
  const problems = JSON.parse(readFileSync(url, "utf8")) as { slug: string; starterCode: Record<string, string>; testCases: { sample?: boolean; input: string; expectedOutput: string }[] }[];
  const failures: string[] = [];
  let checked = 0;
  for (const p of problems) {
    for (const t of p.testCases.filter((c) => c.sample)) {
      checked++;
      const i = formatInput(p.starterCode.python, t.input);
      const o = formatOutput(p.starterCode.python, t.expectedOutput);
      if (i === null || o === null) failures.push(`${p.slug}: input=${i} output=${o}`);
    }
  }
  assert.ok(checked > 100, `only checked ${checked} samples`);
  assert.deepEqual(failures, []);
});

test("pointer-style linked lists and decimals show as LeetCode-style arguments", () => {
  const seed = JSON.parse(readFileSync(new URL("../../backend/src/main/resources/seed/problems.json", import.meta.url), "utf8")) as { slug: string; starterCode: Record<string, string> }[];
  const py = (slug: string) => seed.find((p) => p.slug === slug)!.starterCode.python;
  assert.equal(formatInput(py("linked-list-cycle"), "4\n3 2 0 -4\n1\n"), "head = [3,2,0,-4], pos = 1");
  assert.equal(formatInput(py("linked-list-cycle"), "0\n\n-1\n"), "head = [], pos = -1");
  assert.equal(formatInput(py("intersection-of-two-linked-lists"), "5\n4 1 8 4 5\n6\n5 6 1 8 4 5\n3\n"), "headA = [4,1,8,4,5], headB = [5,6,1,8,4,5], shared = 3");
  assert.equal(formatInput(py("pow-x-n"), "2.10000\n3\n"), "x = 2.10000, n = 3");
  assert.equal(formatOutput(py("starting-point-of-loop-in-a-linked-list"), "1\n"), "1");
  assert.equal(formatOutput(py("pow-x-n"), "9.26100\n"), "9.26100");
  assert.equal(formatOutput(py("linked-list-cycle"), "true\n"), "true");
});

test("random-pointer and multi-level lists show as LeetCode-style arguments", () => {
  const seed = JSON.parse(readFileSync(new URL("../../backend/src/main/resources/seed/problems.json", import.meta.url), "utf8")) as { slug: string; starterCode: Record<string, string> }[];
  const py = (slug: string) => seed.find((p) => p.slug === slug)!.starterCode.python;
  assert.equal(formatInput(py("clone-linked-list-with-random-pointer"), "5\n7 13 11 10 1\n-1 0 4 2 0\n"), "head = [7,13,11,10,1], random = [-1,0,4,2,0]");
  assert.equal(formatOutput(py("clone-linked-list-with-random-pointer"), "7 -1\n13 0\n11 4\n"), "[[7,null],[13,0],[11,4]]");
  assert.equal(formatOutput(py("clone-linked-list-with-random-pointer"), "INVALID: the copy reuses nodes of the original list\n"), "INVALID: the copy reuses nodes of the original list");
  assert.equal(formatInput(py("flatten-a-linked-list"), "2\n5 7 8\n10 20\n"), "head = [[5,7,8],[10,20]]");
  assert.equal(formatOutput(py("flatten-a-linked-list"), "5 7 8 10 20\n"), "[5,7,8,10,20]");
});

test("graphs and next-pointer trees show as LeetCode-style arguments", () => {
  const seed = JSON.parse(readFileSync(new URL("../../backend/src/main/resources/seed/problems.json", import.meta.url), "utf8")) as { slug: string; starterCode: Record<string, string> }[];
  const py = (slug: string) => seed.find((p) => p.slug === slug)!.starterCode.python;
  assert.equal(formatInput(py("clone-graph"), "4\n2 4\n1 3\n2 4\n1 3\n"), "node = [[2,4],[1,3],[2,4],[1,3]]");
  assert.equal(formatOutput(py("clone-graph"), "1: 2 4\n2: 1 3\n3: 2 4\n4: 1 3\n"), "[[2,4],[1,3],[2,4],[1,3]]");
  assert.equal(formatOutput(py("clone-graph"), "INVALID: the copy reuses nodes of the original graph\n"), "INVALID: the copy reuses nodes of the original graph");
  assert.equal(formatInput(py("populating-next-right-pointers-in-each-node"), "7\n1 2 3 4 5 6 7\n"), "root = [1,2,3,4,5,6,7]");
  assert.equal(formatOutput(py("populating-next-right-pointers-in-each-node"), "1 # 2 3 # 4 5 6 7 #\n"), "[1,#,2,3,#,4,5,6,7,#]");
});
