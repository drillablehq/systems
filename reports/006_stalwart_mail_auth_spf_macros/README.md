# SYS-006: `stalwartlabs/mail-auth` SPF Macro Parser Accepts RFC 7208 §7.1 Syntax Errors

- **Target:** `stalwartlabs/mail-auth` `main` (`f5e8ac08`, `v0.17.3+`, `src/spf/parse.rs:828-864`)
- **Upstream issue:** [stalwartlabs/mail-auth#78](https://github.com/stalwartlabs/mail-auth/issues/78)
- **Status:** `REPORTED_UPSTREAM` (2026-12-18)

## Finding

`SPFParser::parse_macro` in `src/spf/parse.rs:828-864` parses the interior of `%{...}` with a single unordered `while let Some(&ch) = self.next()` loop. Three distinct classes of malformed SPF macro expansions silently return `Ok(SpfRecord)` and expand into live DNS lookup targets instead of returning `Error::Parse` (`SpfResult::PermError` per RFC 7208 §4.6.1 and §7.1):

1. **Zero transformer digits (`%{d0}`, `%{d00}`):** `num_parts` is initialized to `0` to denote "no digit limit", so explicit `0` digits leave `num_parts == 0` and silently expand the entire domain. RFC 7208 §7.1 states: *"If the number is zero, then it is a syntax error."*
2. **Unclosed `%{...` at EOF (`v=spf1 exists:%{d`):** Reaching EOF exits the `while` loop without checking that a closing `}` was encountered.
3. **Out-of-order / duplicate transformers (`%{dr2}`, `%{d.2}`, `%{d2.r3}`, `%{drr}`):** RFC 7208 §7.1 requires strict `macro-expand = "%{" macro-letter *DIGIT [ "r" ] *delimiter "}"`. `mail-auth` accepts digits after `r` or delimiters, duplicate `r`, and even concatenates separated digits (`%{d2.r3}` -> `num_parts = 23`).

## Measured Verification (`f5e8ac08`)

With domain `a.b.c.example.org`, all 7 invalid inputs return `Ok(SpfRecord)` on `f5e8ac08` (control `%{d2r}` also parses cleanly):

| Input | RFC 7208 §7.1 | `mail-auth@f5e8ac08` | Expanded Domain |
| :--- | :--- | :--- | :--- |
| `v=spf1 exists:%{d0}.example.com -all` | `PermError` | `Ok` (`num_parts=0`) | `a.b.c.example.org.example.com.` |
| `v=spf1 exists:%{d00}.example.com -all` | `PermError` | `Ok` (`num_parts=0`) | `a.b.c.example.org.example.com.` |
| `v=spf1 exists:%{d` | `PermError` | `Ok` (unclosed) | `a.b.c.example.org` |
| `v=spf1 exists:%{dr2}.example.com -all` | `PermError` | `Ok` (`num_parts=2, r=true`) | `b.a.example.com.` |
| `v=spf1 exists:%{d.2}.example.com -all` | `PermError` | `Ok` (`num_parts=2`) | `example.org.example.com.` |
| `v=spf1 exists:%{d2.r3}.example.com -all` | `PermError` | `Ok` (`num_parts=23, r=true`) | `org.example.c.b.a.example.com.` |
| `v=spf1 exists:%{drr}.example.com -all` | `PermError` | `Ok` (`r=true`) | `org.example.c.b.a.example.com.` |

## Files

- [`repro.rs`](repro.rs) — Self-contained Rust reproducer runnable as a `mail-auth` example (`cargo run --example repro`).
- [`verify.py`](verify.py) — Standalone RFC 7208 §7.1 ABNF oracle and reproducer verifier.
