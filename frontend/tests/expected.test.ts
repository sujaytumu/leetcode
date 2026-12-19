import test from "node:test";
import assert from "node:assert/strict";
import { compareOutput, referenceProgram } from "../lib/expected.ts";
import { parseCompileErrors } from "../lib/compileErrors.ts";

test("outputs compare like the judge does", () => {
  assert.equal(compareOutput("0 1  \r\n", "0 1"), "match");
  assert.equal(compareOutput("1 0", "0 1"), "differ");
  assert.equal(compareOutput("1 2 …", "1 2 …"), "unknown");
});

test("no reference program without a C++ solution or template", () => {
  assert.equal(referenceProgram("x", { cpp: "int main() {}" }, { cpp: "class Solution {};" }), null);
  assert.equal(referenceProgram("x", {}, undefined), null);
});

test("compiler errors map to editor lines and hidden-code errors are dropped", () => {
  const raw = [
    "Main.cpp: In function 'int solve(int)':",
    "Main.cpp:6:9: error: 'y' was not declared in this scope",
    "    6 |         return y;",
    "Main.cpp:2:1: error: hidden",
    "Main.cpp:40:1: error: also hidden",
  ].join("\n");
  assert.deepEqual(parseCompileErrors(raw, "cpp", "a\nb\nc\n", "x\ny\nz"),
    [{ line: 2, column: 9, message: "'y' was not declared in this scope" }]);
  assert.deepEqual(parseCompileErrors("Main.java:5: error: ';' expected", "java", "a\nb\nc\n", "x\ny"),
    [{ line: 1, column: 1, message: "';' expected" }]);
  assert.deepEqual(parseCompileErrors(raw, "python", "", "x"), []);
});

import { failureMessage } from "../lib/apierr.ts";
test("auth errors show the server's message alone, other 400s name the endpoint", () => {
  assert.equal(failureMessage(400, "Password must be 8-72 characters.", "/api/auth/reset"), "Password must be 8-72 characters.");
  assert.equal(failureMessage(400, "Bad.", "/api/problems/x/run"), "Bad (HTTP 400 on /api/problems/x/run)");
});

test("a bare 429 gets a readable message", () => {
  assert.match(failureMessage(429, "", "/api/problems"), /Too many requests/);
});
