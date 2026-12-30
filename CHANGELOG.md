# Changelog

All notable changes to Okhor are documented here. Format:
[Keep a Changelog](https://keepachangelog.com/), semantic
versioning.

## [0.2.0] — 2026-12-30

Architecture and performance release. Tag `v0.2.0`.
Toolchain pinned to Blood 0.0.27 (installed and verified
green on this code; see `docs/ARCHITECTURE.md`). Public API
is backward compatible — additions only, plus two
documented behaviour refinements under Added. All
behaviour is locked by a 124-case golden corpus captured
from 0.1.1 (transliterate/transliterate_raw/spell outputs
byte-identical).

### Added

- Incremental IME session API (`src/session.blood`):
  `session_new`, `session_new_layout`, `session_set_layout`,
  `session_feed`, `session_backspace`, `session_commit`,
  `session_reset`, `session_composition`, `session_input`,
  `session_layout`, `session_candidates`. Key-by-key
  phonetic typing equals `transliterate(whole)` at every
  prefix.
- Grapheme-cluster helpers: `drop_last_grapheme`,
  `last_grapheme_len` (ক্ষ, স্ত্র, কি, র্ক are single
  clusters; session backspace never splits one).
- Ranked weighted candidates: `candidates(input) ->
  Vec<(str, u64)>` with documented score bands;
  `suggest` is now its top-8 wrapper. Near-miss tails in
  `suggest` are frequency-ordered (hand-set word weights)
  instead of pure dictionary order — first elements and
  all previous test expectations unchanged.
- Morphology by rule: `is_in_dictionary` recognises roots
  plus up to two common suffixes (গুলো, দের, কে, তে, ের,
  র, থেকে, খানা, টা...), and `candidates` generates
  root+suffix forms once typing passes the root spelling.
- Benchmarks (`benches/okhor_bench_tests.blood`, `blood bench`)
  and `docs/ARCHITECTURE.md` (layers, complexity table,
  measured before/after numbers, research grounding).

### Changed (internals, behaviour locked by golden corpus)

- Indexed dictionary: sorted tables + binary search for
  autocorrect/dictionary/reverse-spelling prefix ranges
  (generated index tables in `src/dictionary.blood`),
  replacing linear scans and per-call reverse-phonetic
  recomputation in `suggest`.
- Single-pass phonetic tokenizer: first-byte dispatch
  instead of slice-and-compare per token; lookahead token
  computed once; separator fast paths in `transliterate`.
- `normalize_typing` runs its four automation passes over
  one codepoint vector and builds the output string once.
- `convert_keys` resolves the layout once per call;
  `bangla_to_phonetic` caches kar lookups.
- Measured on this VPS (Blood 0.0.27, median ns/iter,
  v0.1.1 -> v0.2.0): transliterate −66%, transliterate_raw
  −70%, suggest −77%, spell_suggestions −57%,
  normalize_typing −83%, bangla_to_phonetic −18%,
  convert_keys −21%, tail lookups −70%. See
  `docs/ARCHITECTURE.md` for the full table and method.

### Known limitations

- Still a library/engine only: no OS IME shell, GUI,
  layout editor, or Unicode<->Bijoy (roadmap). The
  embedded dictionary remains 184 original roots (+142
  autocorrect entries); morphology expands recognition by
  rule, not coverage of arbitrary vocabulary.

## [0.1.1] — 2026-12-30

Consumer fix release. Tag `v0.1.1`.

### Fixed

- Examples no longer call `std.dbg`: `examples/demo.blood`
  and `examples/probe.blood` built their output with `dbg`,
  which fails `blood check` in every consumer
  (`dbg_in_external: external dependencies may not call
  std.dbg`) even though `blood pkg add` succeeded — so
  0.1.0 broke every external consumer at check time. The
  demo and probe now build their tables as strings inside
  `main()` and assert key lines, exiting 0 silently
  (this cap-free package cannot print, and `main` may only
  return `()` or `u8`).
  No API or behaviour changes to the `okhor` namespace.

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
