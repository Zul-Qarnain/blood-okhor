# Changelog

All notable changes to Okhor are documented here. Format:
[Keep a Changelog](https://keepachangelog.com/), semantic
versioning.

## [0.5.1] — 2027-01-01

Quality fix for sentence-case / all-caps typing, from a real
Arch/KDE typing test: "Amar nam Mohammad Shihab Hossain"
committed as "আমার নামে মহাম্ম্দ ষিহাব হস্সাইন" (plus a
tofu-like broken glyph in the KDE candidate/preedit rendering
of the wrong conjuncts). Root cause: case variants of a word
only consulted the autocorrect table, so a dictionary word
whose natural spelling differs from its reverse-phonetic
spelling (শিহাব, আমার) fell through to the raw scheme, where
capitals are phonemes (S = ষ, R = ড়, D = ড), and the name
spellings মোহাম্মদ / হোসাইন were not reachable from the
natural romanisations mohammad / hossain at all.

### Fixed

- Case-variant resolution (`case_pattern` gate): sentence-case
  words resolve their lowering through learned/user/common/
  autocorrect tables; all-caps words additionally through the
  original-root and full-dictionary reverse-spelling indexes.
  Mixed-case phonetic words (kI, kOI, Igol) are untouched —
  the v0.1.1 golden lock stays byte-identical (all 40
  pre-existing tests pass unchanged).
- `transliterate` now gives: Amar/amar/AMAR → আমার,
  Mohammad/mohammad/MOHAMMAD → মোহাম্মদ, Shihab/shihab/
  SHIHAB → শিহাব, Hossain/hossain/HOSSAIN → হোসাইন.
- Candidate ranking: common-spelling fixes share the 100000
  autocorrect band; sentence-case/all-caps lowerings rank
  their exact hits at 100000/99000/98000, so the dictionary
  word is top-1 in any case pattern (`suggest` and the IME
  session commit inherit this).
- Session/bridge: no API change needed — composition and
  candidates flow through the fixed paths.

### Added

- `COMMON_FIXES` table (33 entries): name spellings
  (mohammad/mohammed/mohamad/muhammad, shihab, hossain/
  hosain/hossein/hussain/husain, rahman, islam, ahmed, ali,
  chowdhury, sarker) and everyday words the bare scheme
  writes wrongly (apni আপনি, tomake তোমাকে, dim ডিম,
  coffee কফি, call কল, surjo সূর্য, …). Output flips are
  limited to these typed words (any case) plus all-caps
  words whose lowering is an exact dictionary reverse
  spelling; each flip is covered by the new corpus.
- Golden corpus `tests/golden_corpus_tests.blood`: 786 cases
  (handwritten sentences/words, sentence-case and all-caps
  variants, name spellings, dictionary reverse spellings).
  Measured on 1,384 probe cases before/after: commit-or-top1
  accuracy 83.5% → 94.3%; all-caps 33.7% → 91.7%;
  capital-first 65.5% → 81.0% (remaining misses are
  phoneme-capital ambiguities like Tumi/Dhormo, kept
  scheme-faithful on purpose).

## [0.5.0] — 2026-12-31

Architecture perfection pass (evidence: Blood 0.0.27
first-party `pkg/` + `docs/style.md`, community
`blood-instructor`/`blood-globset`/`blood-adbc-mysql`/`bpe`,
riti trait layout). **No behaviour change** and **no
public API rename**: every `pub` name, argument order and
score band is unchanged; `caps: []` unchanged; dictionary
count stays 213,849; licences/attribution unchanged.

### Changed (structure only, golden outputs identical)

- Layered `src/` tree with one-way dependencies (see
  `docs/ARCHITECTURE.md`): `scheme/` (phonetic engine,
  reverse, automation), `layouts/` (fixed layouts +
  Avro v5 layout-file parser), `lexicon/` (hand roots/
  autocorrect + full-dictionary accessors + learned
  `UserDict`), `ranker/` (split out of the old
  `dictionary.blood`: `candidates`/`suggest`/
  `spell_suggestions`), `bijoy/`, `session/`, and
  `data/` for generated files only. All files remain
  `namespace okhor`; folders are owners.
- Generated dictionary split: the 9,080,991-byte
  `src/dict_data.blood` is now a 32,869-byte facade
  (index arrays) plus size-packed blob group files
  (`src/data/dict_blob_NN.blood` x8,
  `rev_blob_NN.blood` x6, `weight_blob_NN.blood` x1;
  each <=768 KiB escaped). Every blob string and index
  array was machine-compared byte-equal against the
  v0.4.0 files after regeneration. `weights_data.blood`
  remains the only CC BY-SA 4.0 data (facade + its group
  files, each fence-headed).
- Visibility tightening: all 125 formerly-bare helper
  functions are now `priv fn`, and the four handle
  structs (`Session`, `UserDict`, `Autocorrect`,
  `CustomLayout`) have `priv` fields behind their
  constructors. The documented `pub` API (78 functions)
  is unchanged. Breaking only for undocumented uses:
  constructing the handle structs by literal outside the
  package, or calling formerly-bare internal helpers
  (e.g. `okhor.cps`) from another package — neither was
  ever in the README/SKILL API.
- Tests split per layer (`tests/scheme_tests.blood`,
  `lexicon_tests`, `ranker_tests`, `layouts_tests`,
  `session_tests`, `userdict_tests`, `bijoy_tests`):
  same namespace `okhor.tests`, same 40 test titles,
  same assertions (except the version-string assert).
- Every hand-written and generated `.blood` file now
  opens with a `///` module doc above `namespace`
  (visible via `blood map --docs`), per Blood's style
  guide. Generators updated (`tools/generate_dictionary.py`
  reads roots from `src/lexicon/lexicon.blood` and writes
  `src/data/`; `tools/generate_bijoy.py` writes
  `src/data/bijoy_data.blood`); both remain
  byte-idempotent (dictionary regen verified diff-clean;
  CI now enforces it).
- `package.blood` stays minimal (`name`, `version`,
  `caps: []`, `toolchain`): an explicit `src: "src"` was
  tested and reverted because Blood 0.0.27 then refuses
  `blood bench benches/okhor_bench_tests.blood`.
- Batched header comment in `benches/okhor_bench_tests.blood`
  corrected (it named a nonexistent bench path).

### Performance (same harness, median ratio vs v0.4.0)

`blood bench benches/okhor_bench_tests.blood --compare
v050-pre` (baseline saved on the untouched v0.4.0 tree):
transliterate 0.996x, transliterate_raw 0.988x, suggest
0.988x, spell 1.002x; all 14 benches within ±1.3% except
transliterate_user 0.943x (faster). Cold `blood check`
(fresh `--db`, 3 runs each, final A/B): 1.350 s -> 1.324 s
median — unchanged within noise. `blood check` / `lint` 0 / tests 40/40 /
demo / probe / consumer green.

## [0.4.0] — 2026-12-31

Dictionary + Bijoy release: the full union of every available
permissively licensed word source, plus Bijoy (legacy)
conversion. Raw sources are committed under `data/` with
licenses and checksums (`data/README.md`); generated data is
reproducible via `tools/generate_dictionary.py` and
`tools/generate_bijoy.py`. API additive (`caps: []`
unchanged); `transliterate`/`transliterate_raw` outputs are
unchanged (golden battery below).

### Added

- Full dictionary (213,849 unique words): upodesh words (MIT,
  OpenBangla), Google bn lexicon words (CC BY 4.0) and bn_50k
  words (CC BY-SA 4.0), unioned with the original 184 roots,
  shipped as compact bucketed blobs with a reverse-phonetic
  index (`src/dict_data.blood`, generated). Frequency tiers
  from bn_50k counts live in `src/weights_data.blood` — the
  only CC BY-SA 4.0 data file (see NOTICE).
- API: `dictionary_count()`, `dictionary_word_at(index)`,
  `dictionary_page(start, n)`, `dictionary_tier(word)`.
  `dictionary_words()` still returns the original 184 roots.
- `is_in_dictionary` searches the full union (after the
  original roots+suffix search, so common-word lookups keep
  their fast path), with nukta/vowel-sign normalisation of
  the input and up to two plain suffix strips over the full
  set.
- `candidates`/`suggest` gain full-dictionary bands for
  non-original words: exact reverse-phonetic matches score
  93000 + 10*tier (85000 + 10*tier when the plain
  transliteration is itself a known word of equal-or-higher
  tier); reverse-prefix matches score 70000 + 200*tier
  (best 24 kept; scans capped at 4096 entries). Original-root
  bands/scores unchanged.
- `spell_suggestions` also searches the full-dictionary
  bucket sharing the word's first codepoint (edit distance
  <= 2, length-filtered), merged with the exhaustive
  original-roots search by (distance, weight, order).
- Bijoy (legacy) conversion: `unicode_to_bijoy(s)` and
  `bijoy_to_unicode(s)` (`src/bijoy.blood`), original Blood
  code around the 260-entry conversion table reused as data
  under MIT from OpenBangla/poriborton (see NOTICE).
  Round-trip tests cover the poriborton MIT test vectors.

### Changed (golden outputs)

Battery: 54 phonetic inputs + 10 spell inputs run on v0.3.0
(git worktree at 62d96c2) and 0.4.0. `transliterate` and
`transliterate_raw` are byte-identical on all 54 —
`transliterate_raw` everywhere, by construction.
`suggest` top-1 changes exactly 3, each a dictionary
spelling now beating the scheme guess: `sona` সনা -> সোনা,
`tomake` তমাকে -> তোমাকে, `proyojon` প্রয়জন -> প্রয়োজন.
28 further inputs keep the same top-1 with expanded tails
(full-dictionary prefix words). `spell_suggestions` changes:
বাংল keeps বাংলা first (tail now nearer bucket words
বাল/বাবল/...), ভালোবাসা now known (returns []), অভিধন ->
অভিধা/অভিজন/অভিধান/... (was []), জেলম list replaced by
bucket neighbours জেল/জেলে/জেলা/জেলি/জুলম, কম্পিউটর gains
full-dict neighbours after কম্পিউটার, সোন tail changes.
One existing test premise changed: জেলা is a genuine
full-dictionary word now, so the userdict spell test uses
জেলম as its unknown near-miss instead.

### Performance (same harness, median ns/iter)

transliterate 403031 -> 396871 (0.98x), transliterate_raw
824611 -> 818615 (0.99x) — no regression. suggest
1828005 -> 4629789 per 60 calls (~30µs -> ~77µs per call,
interactive). spell 1337328 -> 44635298 per 40 calls
(~33µs -> ~1.1ms per call; bucketed over the full set).
New benches: bijoy 2355349 (fwd+rev paragraph),
dictionary 442422 (count/word_at/is_in/tier x50).
`blood check` ~0.5s warm / ~1.3s cold-parsing the generated
files; tests 40/40.

## [0.3.0] — 2026-12-31

Clean-room improvement release built from a static
architecture comparison of riti, Avro Keyboard and
OpenBangla Keyboard against Okhor (`docs/REVERSE-ENGINEERING-MAP.md`).
Additive API, backward compatible (`caps: []` unchanged).
The 124-case golden corpus (v0.1.1 lock) is byte-identical;
no golden output changed.

### Added

- Learned user dictionary (`src/userdict.blood`):
  `userdict_new`, `userdict_learn` (counts; stronger counts
  win competing outcomes), `userdict_count`,
  `userdict_forget`, `userdict_len`, `userdict_entries`,
  `userdict_export`/`userdict_import` (TSV lines, comments
  and malformed lines skipped, 4096-pair cap).
- Learned-aware ranking/conversion: `candidates_with`
  (learned exact picks score 110000 + 10*min(count,50),
  above every built-in band; learned prefixes 69000 +
  10*min(count,20); empty dict returns `candidates`
  exactly), `suggest_with`, `transliterate_user`,
  `is_in_dictionary_with`, `spell_suggestions_with`
  (learned near misses first).
- User autocorrect persistence: `autocorrect_user_entries`,
  `autocorrect_export`, `autocorrect_import` (`from<TAB>to`
  lines; space-separated autodict-style lines import too).
- Avro layout file (v5) import (`src/layoutfile.blood`):
  original spec-level parser for `Key_<KEY>_<LAYER>`
  elements (CDATA and XML entities understood, non-5
  versions and keyless text rejected with None, never a
  trap) producing an editable `CustomLayout` (188 cells):
  `custom_layout_new`, `custom_layout_set`,
  `custom_layout_key`, `custom_layout_name`,
  `convert_keys_custom`, `convert_keys_custom_altgr`,
  `convert_keys_custom_normalized`. No layout data from
  any reference project is embedded.
- Session additions: `session_commit_candidate` /
  `session_commit_candidate_with` (commit candidate by
  index), `session_commit_learn` (commit + record the
  typed->chosen pair into a UserDict),
  `session_backspace_word` (delete current word),
  `session_feed_altgr` (per-key AltGr marks in fixed and
  custom layouts), `session_new_custom`,
  `session_candidates_with`.
- ALL-CAPS handling: autocorrect/user lookups try the
  whole-word lowercase form (`FACEBOOK` -> ফেসবুক) while
  the raw scheme keeps phonetic capitals; `candidates`
  offers an ALL-CAPS token its Bangla letter-name spelling
  at score 5000 (`USA` -> ইউএসএ).

### Changed (correctness fixes; none affect the golden corpus)

- Suffix junctions in generated and recognised forms:
  য় inserted between a vowel-final base and a kar-initial
  suffix (মা + ের = মায়ের), final ৎ->ত and ং->ঙ before
  suffixes; recognition tries the inverse stem variants
  and also strips এর. Fixes `is_in_dictionary("মায়ের")`
  (was false).
- Compound stem+suffix transliteration: `manushgulo` now
  transliterates to মানুষগুলো (was মানুশ্গুলো) and tops
  `candidates` at 95000-index; `shober` -> সবের.
- Autocorrect-produced words are dictionary roots:
  `is_in_dictionary("সবের")` is now true (সব comes from
  the `shob` autocorrect value; new sorted value index).
- `candidates` is punctuation-aware: leading/trailing
  meta characters are split, the core ranked, and every
  candidate re-wrapped (`suggest("ami,")`[0] is আমি, with
  the comma on all candidates; was inconsistently mixed).
- Fixed-layout vowel forming at word starts:
  `form_vowels("া")` is আ, `form_vowels("্ু")` is উ,
  doubled hasanta becomes hasanta+ZWNJ; mid-word forms
  (কা, স্কু) unchanged.

### Performance

Same-session A/B against v0.2.0 (e032a04 worktree, Blood
0.0.27, median ns/iter): transliterate 386632 -> 402232
(+4.0%), suggest 1730555 -> 1791201 (+3.5%),
transliterate_raw 808144 -> 801976 (-0.8%), spell
1286326 -> 1304296 (+1.4%), normalize_typing +3.4%.
New benches: transliterate_user 390668, candidates_with
1768779, layoutfile_parse 9276. VPS run-to-run noise is
±5% (both versions moved by that between runs); the
convert_word exact-hit path is unchanged in shape.

### Known limitations

- Still no OS IME shell, GUI, or layout editor UI (the
  editable CustomLayout + session APIs are the engine
  side); no Unicode<->Bijoy (deferred: needs a verifiable
  factual mapping rather than a copied table). The
  embedded dictionary remains 184 roots + 142 autocorrect
  entries; UserDict teaches missing words per user.
- Candidate score bands are unchanged from 0.2.0 by
  design, including transliterate outranking dictionary
  prefixes mid-typing (see map G5).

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
