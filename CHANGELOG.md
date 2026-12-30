# Changelog

All notable changes to Okhor are documented here. Format:
[Keep a Changelog](https://keepachangelog.com/), semantic
versioning.

## [0.1.0] — 2026-12-30

First published release — on GitHub
(`Zul-Qarnain/blood-okhor`, tag `v0.1.0`) and in the
blood.supply registry (`zul-qarnain/okhor`). Pure Blood, no
capabilities (`caps: []`), toolchain 0.0.26.

### Added

- Avro Phonetic engine (`transliterate`, `transliterate_raw`):
  independent vowels and kar forms, consonants with case
  sensitivity, conjuncts/reph/phala, signs (ং ঃ ঁ ৎ), danda,
  taka sign, Bangla digits, backtick escape. Documented
  extensions: sentence-initial capitals, `aa`, word-final `o`.
- Built-in autocorrect dictionary (142 entries, including
  facebook -> ফেসবুক, download -> ডাউনলোড,
  computer -> কম্পিউটার, and `okhor` -> অক্ষর) and user
  rules via `autocorrect_new`/`autocorrect_add`/
  `transliterate_with`.
- Okhor (অক্ষর, "letter") is the chosen final project name
  (package, namespace `okhor`, and example module paths
  `okhor.examples.demo` / `okhor.examples.probe`). The
  strict Avro Phonetic spelling is `okkhor`, which the
  scheme alone already gives (`transliterate("okkhor")`
  is অক্ষর); like Avro's dictionary, Okhor's autocorrect
  also accepts the common spelling `okhor`
  (`transliterate("okhor")` is অক্ষর), while the raw scheme
  stays `transliterate_raw("okhor")` = অখর (scheme only,
  no dictionary).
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
  `examples/probe.blood`), exact-Unicode tests (19 tests),
  `docs/ANALYSIS.md`, `docs/ROADMAP.md`, README, LICENSE
  (MIT), NOTICE, `SKILL.md`.
- CI (`.github/workflows/ci.yml`): SHA-pinned
  `actions/checkout` and `acifani/setup-blood`
  (Blood 0.0.26), running `blood pkg fetch`, `blood check`,
  `blood lint`, `blood test`, and
  `blood run okhor.examples.demo`; committed
  `package.lock` (empty dependency list).
- Star-gate workflow (`.github/workflows/star-gate.yml`
  with `.github/scripts/star-gate.js`): every PR author is
  politely asked to star the repository before merging;
  the repository owner, collaborators and bots are exempt,
  and the author's public starred list is checked as a
  fallback.

### Known limitations

- Library/engine only: no OS IME app shell (IBus/TSF), GUI,
  layout editor, or Avro layout-file import yet — see
  `docs/ROADMAP.md`.
- No Unicode <-> Bijoy converter yet.
- Dictionary is intentionally small (184 words, 142
  autocorrect entries; see NOTICE).
