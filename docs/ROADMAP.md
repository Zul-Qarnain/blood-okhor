# Okkhor roadmap

Okkhor 0.1.0 is a pure-Blood Bangla input-method logic library:
Avro Phonetic engine, five fixed layouts, typing automation,
suggestions/autocorrect/dictionary helpers, and reverse
phonetic. Everything below is **not** in 0.1.0. Each item is
written as a ready-to-file contributor issue with acceptance
criteria. Nothing has been filed or published yet; Okkhor is
local-only until Shihab approves publishing.

## Issue: OS IME shell (Linux IBus)
- File `okkhor-ibus` as a separate downstream package that
  declares the needed caps/FFI and calls `okkhor.transliterate`,
  `okkhor.convert_keys_normalized`, and `okkhor.suggest`.
- Acceptance: typing "ami" in a Linux app with the shell
  active commits আমি; Probhat mode converts keystrokes via
  `convert_keys_normalized`; `blood check/lint/test` green in
  both packages; exact-Unicode integration test committed.

## Issue: OS IME shell (Windows TSF)
- Same shape as the IBus shell, for Windows Text Services.
- Acceptance: same conversions as the IBus shell on Windows;
  no behavior difference in the shared `okkhor` core.

## Issue: CLI shell with capabilities
- Small downstream binary package declaring `.Stdio` and
  `.Env` caps: reads words from argv/stdin, prints
  `transliterate` output to stdout (the in-repo demo is
  cap-free and uses `dbg` to stderr).
- Acceptance: `echo ami | <cli>` prints আমি to stdout;
  exit code 0; `--help` documents modes (phonetic, layout).

## Issue: GUI layout viewer
- Render `layout_names()` + `layout_key(layout, key, layer)`
  for all 47 keys × 4 layers, and `phonetic_scheme()` rows.
- Acceptance: viewer data comes only from the public API
  (no duplicated tables); a screenshot/test fixture shows
  Probhat a-z rows matching `layout_key` output.

## Issue: Layout editor + document editing of layout tables
- In-memory editable layout value type wrapping the static
  tables, with save/load to a documented JSON shape of our
  own (not Avro v5).
- Acceptance: edit Probhat "a" normal layer, convert, observe
  the edit; round-trip save/load preserves all 47×4 cells.

## Issue: Avro layout file v5 import
- Parser for the factual Avro v5 layout-file key mapping
  (the same Key_*_Normal/AltGr naming the reference projects
  use), producing an editable layout value.
- Acceptance: importing a fixture layout file reproduces the
  reference key legends for sampled keys; malformed files
  fail with a typed error, never a trap; no reference data
  files are copied into the repo.

## Issue: Full dictionary and spellchecker corpus
- Replace/extend the 184-word embedded list with a large,
  permissively licensed (MIT/CC0) Bangla word list obtained
  with documented provenance. OpenBangla's dictionary is
  GPL-3.0 and must not be copied.
- Acceptance: license/provenance documented in `NOTICE`;
  `dictionary_words().len()` grows; `spell_suggestions`
  still returns [] for in-dictionary words; benchmark of
  `suggest()` on the full list stays interactive.

## Issue: Unicode <-> Bijoy/ASCII converter
- Only if a clean, factual basic mapping can be written from
  the published Bijoy key legends without copying reference
  data files (Avro's converter and poriborton are the
  references). Until then this stays roadmap.
- Acceptance: exact-codepoint tests for a documented basic
  subset; unmapped characters have a stated policy.

## Issue: Auto-learned user dictionary (autodict)
- User-added words (beyond autocorrect pairs) consulted by
  `suggest`/`spell_suggestions`, persisted by the shell.
- Acceptance: `add_word` + `suggest` round-trip test;
  built-in behavior unchanged when no words are added.

## Issue: Publish to blood.supply (needs Shihab approval)
- Steps: create GitHub repo under Shihab's account, push,
  register/publish the package, verify a fresh consumer can
  `blood pkg add okkhor`.
- Acceptance: consumer-by-registry (not by path) converts
  "ami bangla" -> "আমি বাংলা"; version in README/CHANGELOG
  matches the published tag. **Do not file/publish until
  Shihab approves.**
