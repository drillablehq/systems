# SYS-005: ripgrep (`globset`) Ignores Backslash Escapes Inside Bracket Expressions in `.gitignore`

- **Status:** Filed upstream — [BurntSushi/ripgrep#3668](https://github.com/BurntSushi/ripgrep/issues/3668)
- **Affected Version:** `ripgrep 16.0.0` (`rev 669cb4c755`, current `HEAD`)
- **Culprit Code:** `crates/globset/src/glob.rs:1020-1125` (`Parser::parse_class()`) paired with `crates/ignore/src/gitignore.rs:587` (`.backslash_escape(true)`)
- **Reference Oracles:** `git check-ignore` (`git 2.43.0` / `2.50.1`) and `cpburnz/python-pathspec@master` (`74b1b13359`) both pass all 7 cases.

## Summary

When `backslash_escape(true)` is enabled (as `ignore` does for `.gitignore` files in `crates/ignore/src/gitignore.rs:587`), `globset`'s `Parser::parse_class()` in `crates/globset/src/glob.rs:1020-1125` omits backslash escape handling inside bracket expressions (`[...]`).

1. `[a\-z].txt`: `\` (ASCII 92) is treated as a literal character, turning `\-z` into the ASCII range `\`..`z` (92..122). `rg` silently hides files such as `m.txt` and `_.txt` while failing to ignore `-.txt`.
2. `[\]].txt`: `parse_class()` closes the bracket class at the escaped `]`, so `].txt` is not ignored while `\].txt` is ignored.

This diverges from both `gitignore(5)` (`git check-ignore`) and `crates/globset/src/lib.rs` ("When backslash escapes are enabled, a backslash (`\`) will escape all meta characters in a glob").

## Verification

```sh
python3 verify.py
```

`verify.py` builds a temporary git repository containing `.gitignore` rules `[a\-z].txt` and `[\]].txt` plus all 7 test files, verifies `git check-ignore` matches the expected `gitignore(5)` behavior, and checks `rg --files` when `rg` is installed on the host.
