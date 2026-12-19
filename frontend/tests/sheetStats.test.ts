import test from "node:test";
import assert from "node:assert/strict";
import { fmtLeft, minutesLeft, passesStatus } from "../lib/sheetStats.ts";

test("time left adds up by difficulty and reads naturally", () => {
  assert.equal(minutesLeft({ EASY: 3, MEDIUM: 2, HARD: 1 }), 60 + 80 + 75);
  assert.equal(fmtLeft(0), "");
  assert.equal(fmtLeft(35), "about 35 min");
  assert.equal(fmtLeft(200), "about 3 h 20 min");
  assert.equal(fmtLeft(180), "about 3 h");
  assert.equal(fmtLeft(2520), "about 42 h");
});

test("status filter", () => {
  assert.equal(passesStatus("", true, false), true);
  assert.equal(passesStatus("todo", true, false), false);
  assert.equal(passesStatus("todo", false, false), true);
  assert.equal(passesStatus("done", true, true), true);
  assert.equal(passesStatus("revise", false, true), true);
  assert.equal(passesStatus("revise", true, false), false);
});
