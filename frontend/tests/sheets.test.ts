import test from "node:test";
import assert from "node:assert/strict";
import { topicOf, compareTopics, sheetFromParam, sheetsOf, isSheetTag } from "../lib/sheets.ts";

test("topicOf picks the most specific tag", () => {
  assert.equal(topicOf({ tags: ["array", "backtracking", "striver-a2z"] }), "backtracking");
  assert.equal(topicOf({ tags: ["array", "binary-search", "striver-sde"] }), "binary-search");
  assert.equal(topicOf({ tags: ["tree", "bst", "striver-sde"] }), "tree");
  assert.equal(topicOf({ tags: ["array", "hash-table", "striver-sde"] }), "array");
  assert.equal(topicOf({ tags: ["sorting", "striver-sde"] }), "sorting");
  assert.equal(topicOf({ tags: ["striver-sde"] }), "other");
});

test("topics sort in the fixed sheet order, unknown ones last", () => {
  const sorted = ["graph", "other", "array", "dynamic-programming", "string", "backtracking"].sort(compareTopics);
  assert.deepEqual(sorted, ["array", "string", "backtracking", "graph", "dynamic-programming", "other"]);
});

test("Magic 50 is a third sheet with its own pill and links", () => {
  assert.equal(sheetFromParam("m50")?.tag, "magic-50");
  assert.equal(sheetFromParam("magic50")?.tag, "magic-50");
  assert.equal(sheetFromParam("magic-50")?.short, "M50");
  assert.equal(isSheetTag("magic-50"), true);
  assert.deepEqual(sheetsOf(["array", "striver-a2z", "magic-50"]).map((s) => s.short), ["A2Z", "M50"]);
  assert.equal(topicOf({ tags: ["array", "dynamic-programming", "magic-50"] }), "dynamic-programming");
});

test("Magic 50 stays exactly 50 problems (nothing gets added to it by new batches)", async () => {
  const { readFileSync } = await import("node:fs");
  const snapshot = JSON.parse(readFileSync(new URL("../public/problems-snapshot.json", import.meta.url), "utf8")) as { tags: string[] }[];
  assert.equal(snapshot.filter((p) => p.tags.includes("magic-50")).length, 50);
});

test("Math and Bit Manipulation are steps 4 and 5, right after Array, String and Linked List", () => {
  const sorted = ["stack", "bit-manipulation", "matrix", "math", "linked-list", "string", "array", "tree"].sort(compareTopics);
  assert.deepEqual(sorted, ["array", "string", "linked-list", "math", "bit-manipulation", "matrix", "stack", "tree"]);
});
