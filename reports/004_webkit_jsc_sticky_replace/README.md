# SYS-004 — WebKit JavaScriptCore `String.prototype.replace` Ignores and Fails to Update `lastIndex` on Sticky (`/y`) RegExps

- **ID:** `SYS-004` | **Target:** WebKit JavaScriptCore (`jsc 330854@main` trunk & shipping macOS Safari / JavaScriptCore)
- **Status:** Reported upstream on WebKit Bugzilla (`2026-12-18`); regression test PR opened on `tc39/test262`.
- **Upstream Issue:** [WebKit Bugzilla #336791](https://bugs.webkit.org/show_bug.cgi?id=336791) | **Standards Test PR:** [tc39/test262#5241](https://github.com/tc39/test262/pull/5241)
- **Minimal Reproducer:** [repro.js](repro.js) | **Standalone Verifier:** [verify.py](verify.py)

---

## Summary
On shipping macOS JavaScriptCore and WebKit `main` (`330854@main`, with both default JIT and `--useRegExpJIT=false`), calling `String.prototype.replace(re, replaceValue)` with a non-global sticky regular expression (`/y`, `/uy`, `/vy`) ignores `re.lastIndex` and never updates or resets `re.lastIndex`.

The failure occurs for both string replacers and function replacers, and causes `s.replace(re, x)` to disagree with JSC's own `re[Symbol.replace](s, x)`, V8, SpiderMonkey, and ECMA-262 Sections `22.1.3.19` / `22.2.6.11`.

```js
// Case 1: String replacer ignores lastIndex and leaves it unchanged
const r1 = /a/y;
r1.lastIndex = 1;
"ba".replace(r1, "X"); // JSC: "ba", r1.lastIndex === 1 | Expected: "bX", 2

// Case 2: Mismatch fails to reset lastIndex to 0
const r2 = /z/y;
r2.lastIndex = 1;
"ba".replace(r2, "X"); // JSC: "ba", r2.lastIndex === 1 | Expected: "ba", 0

// Control: Direct Symbol.replace works in JSC
const r3 = /a/y;
r3.lastIndex = 1;
r3[Symbol.replace]("ba", "X"); // JSC: "bX", r3.lastIndex === 2
```

## Engine Comparison

| Case (`lastIndex = 1`, input `"ba"`) | WebKit JSC (shipping macOS & `330854@main`) | V8 (`16.2.58` / Node `v24.14.0`) | SpiderMonkey (`163.0b6`) | JSC `r[Symbol.replace]` |
| :--- | :---: | :---: | :---: | :---: |
| `"ba".replace(/a/y, "X")` | **`"ba"`, `lastIndex = 1`** | `"bX"`, `lastIndex = 2` | `"bX"`, `lastIndex = 2` | `"bX"`, `lastIndex = 2` |
| `"ba".replace(/a/y, () => "X")` | **`"ba"`, `lastIndex = 1`** | `"bX"`, `lastIndex = 2` | `"bX"`, `lastIndex = 2` | `"bX"`, `lastIndex = 2` |
| `"ba".replace(/z/y, "X")` | **`"ba"`, `lastIndex = 1`** | `"ba"`, `lastIndex = 0` | `"ba"`, `lastIndex = 0` | `"ba"`, `lastIndex = 0` |
| `"ba".replace(/a/uy, "X")` | **`"ba"`, `lastIndex = 1`** | `"bX"`, `lastIndex = 2` | `"bX"`, `lastIndex = 2` | `"bX"`, `lastIndex = 2` |

## Root Cause (WebKit `main`)
In `Source/JavaScriptCore/runtime/RegExpObjectInlines.h:127–152`, `RegExpObject::isSymbolReplaceFastAndNonObservable` checks watchpoints, `getLastIndex().isNumber()`, and prototype integrity, but does not check `!regExp()->sticky()`. As a result, `stringProtoFuncReplace` routes non-global sticky RegExps into `replaceUsingRegExpSearch`, which hardcodes `startPosition = 0` and never reads, updates, or resets `lastIndex`.

## Reproduce Locally

```bash
# Shipping macOS JavaScriptCore
/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc repro.js

# Node / V8 control
node repro.js

# Combined verifier
python3 verify.py
```
