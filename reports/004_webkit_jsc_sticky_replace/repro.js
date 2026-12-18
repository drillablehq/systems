// Minimal reproducer for SYS-004:
// WebKit JavaScriptCore String.prototype.replace ignores and fails to update/reset
// lastIndex on non-global sticky (/y, /uy, /vy) RegExps.
//
// Run on shipping macOS JavaScriptCore:
//   /System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc repro.js
// Compare with Node / V8:
//   node repro.js

const emit = typeof console !== "undefined" && console.log ? console.log : print;

// Case 1: String replacer ignores lastIndex and leaves it unchanged
const r1 = /a/y;
r1.lastIndex = 1;
const out1 = "ba".replace(r1, "X");

// Case 2: Function replacer ignores lastIndex and leaves it unchanged
const r2 = /a/y;
r2.lastIndex = 1;
const out2 = "ba".replace(r2, () => "X");

// Case 3: Mismatch fails to reset lastIndex to 0
const r3 = /z/y;
r3.lastIndex = 1;
const out3 = "ba".replace(r3, "X");

// Case 4: Unicode sticky (/uy) exhibits the same bug
const r4 = /a/uy;
r4.lastIndex = 1;
const out4 = "ba".replace(r4, "X");

// Control: Direct Symbol.replace works in JSC, V8, and SpiderMonkey
const r5 = /a/y;
r5.lastIndex = 1;
const out5 = r5[Symbol.replace]("ba", "X");

emit(JSON.stringify({
  case1_str: [out1, r1.lastIndex],
  case2_fn: [out2, r2.lastIndex],
  case3_mismatch: [out3, r3.lastIndex],
  case4_unicode_sticky: [out4, r4.lastIndex],
  control_symbol_replace: [out5, r5.lastIndex],
}));
