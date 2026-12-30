# Changelog

All notable changes to Okkhor are documented here. Format:
[Keep a Changelog](https://keepachangelog.com/), semantic
versioning.

## [Unreleased] — 2026-12-30

### Renamed

- Package, namespace, repository directory, and source/test
  file names renamed to **Okkhor** — the correct Banglish
  spelling of অক্ষর ("letter/syllable") — including the
  `okkhor` package name in `package.blood`, namespace
  `okkhor` in `src/okkhor.blood`, and example module paths
  `okkhor.examples.demo` / `okkhor.examples.probe`.
  Typing follows the documented Avro Phonetic scheme; no
  behaviour, transliteration logic, layouts, dictionary,
  or tests changed apart from names/paths.

## [0.1.0] — 2026-12-30

Initial local (unpublished) release. Pure Blood, no
capabilities (`caps: []`), toolchain 0.0.26.

### Added

- Avro Phonetic engine (`transliterate`, `transliterate_raw`):
  independent vowels and kar forms, consonants with case
  sensitivity, conjuncts/reph/phala, signs (ং ঃ ঁ ৎ), danda,
  taka sign, Bangla digits, backtick escape. Documented
  extensions: sentence-initial capitals, `aa`, word-final `o`.
- Built-in autocorrect dictionary (141 entries, including
  facebook -> ফেসবুক, download -> ডাউনলোড,
  computer -> কম্পিউটার) and user rules via
  `autocorrect_new`/`autocorrect_add`/`transliterate_with`.
- Fixed layouts Probhat, National (Jatiya), Munir Optima,
  Avro Easy, Bornona: all 47 main keys × normal/shift/
  AltGr/shift+AltGr (`layout_names`, `layout_key`,
  `convert_keys`, `convert_keys_altgr`,
  `convert_keys_normalized`).
- Typing automation: `form_vowels`, `join_kars`,
  `fix_chandrabindu`, `fix_reph`, `normalize_typing`.
- Suggestions and dictionary helpers over a small original
  184-word list: `suggest`, `dictionary_words`,
  `is_in_dictionary`, `spell_suggestions`.
- Reverse phonetic conversion (`bangla_to_phonetic`).
- Digit helpers (`to_bangla_digits`, `to_ascii_digits`),
  `contains_bangla`, `phonetic_scheme`, `version`.
- Runnable examples (`examples/demo.blood`,
  `examples/probe.blood`), exact-Unicode tests (18 tests),
  `docs/ANALYSIS.md`, `docs/ROADMAP.md`, README, LICENSE
  (MIT), NOTICE.

### Known limitations

- No OS IME shell (IBus/TSF), GUI, layout editor, or Avro
  layout-file import yet — see `docs/ROADMAP.md`.
- No Unicode <-> Bijoy converter yet.
- Dictionary is intentionally small (see NOTICE).
- Not published to any registry; local only.
