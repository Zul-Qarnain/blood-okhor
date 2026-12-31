# Okhor roadmap

Okhor 0.3.0 is a pure-Blood Bangla input-method logic library:
Avro Phonetic engine, five fixed layouts, typing automation,
suggestions/autocorrect/dictionary helpers, and reverse
phonetic. Everything below is **not** in 0.2.0. Each item is
written as a ready-to-file contributor issue with acceptance
criteria. Nothing has been filed yet. Okhor 0.2.0 is
published (GitHub `Zul-Qarnain/blood-okhor` and the
blood.supply registry `zul-qarnain/okhor`); the publish
issue at the end is done, the rest below remains roadmap.

## Note (0.3.0): shipped since the issues below were written
- Learned user dictionary (`src/userdict.blood`): learn with
  counts, TSV export/import, learned-aware candidates/
  transliteration/spellcheck, session commit-and-learn.
- Avro layout file v5 import (`src/layoutfile.blood`):
  original parser -> editable CustomLayout, custom
  converters, custom sessions, per-key AltGr feeding.
- Suffix junctions + compound stem transliteration,
  punctuation-aware candidates, ALL-CAPS handling,
  word-start vowel forming. See `CHANGELOG.md` [0.3.0] and
  `docs/REVERSE-ENGINEERING-MAP.md` (the static analysis
  behind these choices). The OS-shell, Bijoy, and large
  dictionary issues below remain open.

## Note (0.2.0): shipped since the issues below were written
- Incremental session API (`src/session.blood`), ranked
  `candidates`, indexed dictionary lookups, grapheme-safe
  backspace, and measured benchmarks shipped in 0.2.0 —
  see `docs/ARCHITECTURE.md`. The OS shell items below
  remain open; a future GUI shell may use Blood 0.0.27
  `pkg/text/font` (pure-Blood TTF/OTF) and the MCP catalog
  downstream — the library itself deliberately does not.

## Issue: OS IME shell (Linux IBus)
- File `okhor-ibus` as a separate downstream package that
  declares the needed caps/FFI and calls `okhor.transliterate`,
  `okhor.convert_keys_normalized`, and `okhor.suggest`.
- Acceptance: typing "ami" in a Linux app with the shell
  active commits আমি; Probhat mode converts keystrokes via
  `convert_keys_normalized`; `blood check/lint/test` green in
  both packages; exact-Unicode integration test committed.

## Issue: OS IME shell (Windows TSF)
- Same shape as the IBus shell, for Windows Text Services.
- Acceptance: same conversions as the IBus shell on Windows;
  no behavior difference in the shared `okhor` core.

## Issue: CLI shell with capabilities
- Small downstream binary package declaring `.Stdio` and
  `.Env` caps: reads words from argv/stdin, prints
  `transliterate` output to stdout (the in-repo demo is
  cap-free; its demo builds a showcase string and asserts it
  in `main()` — no `dbg`, so consumers can depend on it).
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

## Issue: Avro layout file v5 import — DONE in 0.3.0 (parser in `src/layoutfile.blood`; original issue text kept below)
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

## Issue: Auto-learned user dictionary (autodict) — DONE in 0.3.0 (`src/userdict.blood`; original issue text kept below)
- User-added words (beyond autocorrect pairs) consulted by
  `suggest`/`spell_suggestions`, persisted by the shell.
- Acceptance: `add_word` + `suggest` round-trip test;
  built-in behavior unchanged when no words are added.

## Issue: Publish to blood.supply — DONE in 0.1.0 (2026-12-30)
- GitHub repo `Zul-Qarnain/blood-okhor` (tag `v0.1.0`) and
  blood.supply registry entry `zul-qarnain/okhor`.
- Done criteria: consumer-by-registry `blood pkg add
  zul-qarnain/okhor` (or the GitHub install line in the
  README); version in README/CHANGELOG matches the
  published tag.
