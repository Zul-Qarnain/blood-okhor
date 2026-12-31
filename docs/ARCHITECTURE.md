# Okhor architecture (0.5.0)

Okhor is a pure-Blood, capability-free (`caps: []`) Bangla
input-method *engine*: Avro Phonetic transliteration, five
fixed keyboard layouts plus importable custom layouts,
typing automation, suggestions / autocorrect / spell-check,
reverse phonetic, an incremental IME session API, a learned
user dictionary, a full 213,849-word licensed dictionary,
and Bijoy (legacy) conversion. It contains no OS IME shell,
GUI, or layout editor — a downstream shell (IBus/TSF/CLI/app)
declares its own caps and calls this library (see
`docs/ROADMAP.md`).

The 0.5.0 pass reorganised the package into explicit layers
with one-way dependencies, split the generated dictionary
into size-packed blob files, tightened visibility (every
helper `priv`, handle-type fields `priv`), split the test
suite per layer, and rewrote this document. **No behaviour
changed**: the 124-case golden corpus, every test title, and
all generated dictionary content are byte-identical to
0.4.0 (see CHANGELOG [0.5.0] for the evidence table).

## What "good" looks like in Blood (evidence base)

This layout follows the conventions actually used by the
Blood compiler's own first-party packages (`anomalyco/blood`
at `v0.0.27`, studied in `~/okhor-work/research/blood`) and
by well-structured community packages on blood.supply
(`blood-instructor`, `blood-globset`, `blood-adbc-mysql`,
`bpe`):

- **One `package.blood` per package; `caps` explicit.**
  First-party leaves declare `caps: []` when pure
  (`pkg/trie/package.blood`, `pkg/ansi/package.blood`).
  Okhor's `src/` root is the standalone-repo form of the
  first-party flat package root: `blood new --lib` and the
  published community packages (`blood-instructor`,
  `blood-globset`) use `src/` + `tests/` + `examples/` +
  `SKILL.md` at the repo root, which Okhor mirrors.
  `package.blood` therefore deliberately omits a `src:`
  field: with `src: "src"` written explicitly, Blood
  0.0.27's `bench` verb refuses `benches/okhor_bench_tests.blood`
  ("no file ... in this checkout", verified during the
  0.5.0 pass) while default discovery finds `src/`,
  `tests/`, `benches/` and `examples/` alike.
- **Files named by contents, grouped by owner.**
  `docs/style.md` §2: source files are `snake_case` named
  by contents (no required entry file), internal splits
  fold into plain subfolders named for the concept
  (`pkg/brotli/brotli/tables.blood` holds that package's
  big tables in one owner-named file; `pkg/html/` splits
  by concept with a `*_tests.blood` beside each).
- **Sibling tests per module.** First-party packages put
  `foo_tests.blood` beside `foo.blood` (or in `tests/`
  for `src/`-layout repos, e.g. `blood-instructor` splits
  `tests/instructor_tests.blood`, `v3_tests.blood`,
  `v4_tests.blood`). Okhor now splits by layer the same
  way; the test namespace and every test title are
  unchanged from 0.4.0.
- **Visibility is written down.** `AGENTS.md` (Blood):
  "write `pub` on exported items and exported `pub struct`
  fields, `priv` on hidden ones; never leave new helpers
  bare." Okhor now conforms: only the documented API is
  `pub`; every helper is a free `priv fn` (callable by
  siblings in the same `okhor` namespace, invisible
  outside the package), and the four handle structs
  (`Session`, `UserDict`, `Autocorrect`, `CustomLayout`)
  have `priv` fields behind their constructors — the
  "opaque handle + validating constructor" shape
  `docs/style.md` §1 prescribes.
- **Module docs are `///` above `namespace`.** First-party
  files open with a `///` module contract above the
  `namespace` line (see e.g. `pkg/html/attr.blood`), so
  `blood map --docs` shows them. All Okhor hand-written
  and generated files now do the same.
- **Errors are data or `Option`, never traps.**
  `docs/style.md` §3/§4: routine absence is `Option`;
  `pub` constructors must not trap — declare `fails` or
  return `Option`. Okhor has no `fails` anywhere: lookups
  return `Option` (`autocorrect_word`, `dictionary_word_at`,
  `dictionary_tier`, `layoutfile_parse`), counts return 0,
  unknown layouts return the input unchanged. There is no
  `Result<_, str>` surface to migrate.
- **Leaf `package.blood` at licence/format boundaries.**
  First-party style puts a package boundary at capability,
  FFI, or format boundaries. Okhor is a single fetched
  package, so its licence boundary is kept at *file*
  level instead: the only CC BY-SA 4.0 data lives in
  `src/data/weights_data.blood` and its `weight_blob_NN`
  group files, each carrying the fence header (see
  Generation below).

## Layers

```
  downstream shell (not in this package: IBus / TSF / CLI / GUI)
        |  declares caps, calls the public API below
        v
  src/session/session.blood   incremental IME sessions (top layer):
                              feed / backspace / commit / candidates,
                              grapheme helpers; depends on every
                              layer below, nothing depends on it
        |
  +-----------+-----------+--------------+---------------+
  | scheme/   | layouts/  | ranker/      | bijoy/        |
  | okhor:    | layouts:  | ranker:      | bijoy:        |
  | phonetic  | five fixed| candidates / | Bijoy 2000 <->|
  | engine,   | layouts + | suggest /    | Unicode codec |
  | digits,   | key conv.;| spell-check  | (standalone;  |
  | reverse,  | layout-   | over the     | depends only  |
  | automation| file:     | lexicon      | on data/)     |
  |           | custom    |              |               |
  +-----+-----+ layouts   +------+-------+---------------+
        |                          |
        +------------+-------------+
                     v
  src/lexicon/lexicon.blood   roots + autocorrect tables, sorted
                              indexes, morphology, full-dictionary
                              accessors; userdict.blood (learned
                              pairs) sits in this folder and feeds
                              ranker/session `*_with` variants
                     |
                     v
  src/data/           GENERATED (tools/): dict_data.blood facade
                      + dict_blob_NN / rev_blob_NN group files,
                      weights_data.blood facade (CC BY-SA fence)
                      + weight_blob_NN groups, bijoy_data.blood
```

Folders are owners, not namespaces: every file below
`src/` is `namespace okhor` (Blood's folder=namespace rule
is still a target in 0.0.27, and the first-party repo uses
the same plain-subfolder shape today, e.g.
`pkg/brotli/brotli/`). The dependency arrows are the
contract: a lower layer never calls a higher one. Because
all files share one namespace, Blood cannot enforce the
arrows between `priv` free helpers — the rule is enforced
by review, by each file's `///` header stating its layer,
and by the test split (a layer's tests import only its
own and lower layers' public API). The one documented
exception to "generated data has no code": `lexicon.blood`
reads the generated facades; generation never reads
runtime code except the WORDS/WORD_REV tables (which the
generator asserts against its Python reverse port).

There is no global mutable state. Every public function
is a pure function of its arguments (sessions and user
dictionaries are values the caller owns), which is what
makes the incremental-equals-whole property below
testable.

### Layer responsibilities

- **scheme** (`src/scheme/`): the documented Avro Phonetic
  scheme as a first-byte token dispatcher
  (`okhor.blood`), Bangla -> Latin reverse spelling
  (`reverse.blood`), and the four fixed-layout typing
  automations as pure codepoint passes (`automation.blood`).
  Depends on: lexicon (autocorrect table + root spelling
  lookup) for `transliterate`; nothing for
  `transliterate_raw`.
- **layouts** (`src/layouts/`): the five fixed layouts as
  factual key legends (47 keys × 4 layers) plus keystroke
  conversion (`layouts.blood`), and the Avro v5 layout-file
  parser producing editable `CustomLayout` values
  (`layoutfile.blood`). Depends on: automation (for the
  `*_normalized` variants).
- **lexicon** (`src/lexicon/`): membership and identity —
  the 184 hand roots + 142 autocorrect entries with sorted
  indexes, suffix-strip/join morphology, `is_in_dictionary`
  over roots and the full union, and the full-dictionary
  accessors (`dictionary_count/word_at/page/tier`).
  `userdict.blood` (learned typed->Bangla pairs with
  counts, TSV IO) lives here because it is a second,
  caller-owned lexicon consulted by the ranker variants.
- **ranker** (`src/ranker/`): scoring — `candidates`
  (ranked `(word, score)` bands), `suggest` (top-8 texts),
  `spell_suggestions` (edit-distance neighbours). Built
  only on lexicon lookups. The band arithmetic is
  documented at `candidates_core` in `ranker.blood` and
  locked by `tests/ranker_tests.blood`.
- **bijoy** (`src/bijoy/`): legacy-encoding codec; depends
  only on its generated table in `src/data/`.
- **session** (`src/session/`): the stateful shell-facing
  layer. A `Session` accumulates raw keystrokes + mode +
  AltGr marks and recomputes the composition from them,
  so it can never split a conjunct mid-edit. Depends on
  scheme, layouts, ranker and lexicon.

### The perfect-IME picture (and where Okhor sits)

Reference engines converge on the same shape:
riti (OpenBangla's engine) has a `Method` trait per input
method (`phonetic`, `fixed`, `khipro` in
`research/riti/src/*/method.rs`) over a shared suggestion
type and a persisted candidate-selection store; Hellsten's
WFST emoji keyboard and the upodesh FST word lists model
the lexicon as a finite-state transducer; LOUDS/trie
compression is the standard way to ship a large lexicon
in a small binary. Okhor's mapping is deliberately
smaller — pure functions instead of traits, because
Blood 0.0.27 has no downstream shell in this package to
dispatch through:

| Perfect-engine concern | Okhor 0.5.0 |
|---|---|
| scheme parser / method trait | scheme layer; the mode dispatch is `Session.layout` + `session_composition` |
| lexicon (borrowed, compressed) | lexicon layer over generated blob facades (see below) |
| ranker / candidate scoring | ranker layer with stable score bands |
| session state machine | `Session` value: feed/backspace/commit/reset/set_layout; recompute-from-raw is the invariant |
| learned/user model | `UserDict` value, caller-persisted via TSV |
| shell (IBus/TSF/GUI) | downstream package (roadmap); library stays `caps: []` |

The honest gaps versus a WFST/FST lexicon are size and
fuzzy reach, not structure: the blob index is larger than
a minimised FST would be, and full-dictionary spell search
is bucketed by first codepoint (see Honest limits).

## Data structures

### Hand tables (lexicon layer)

- `WORDS[184]` + `WORD_WEIGHT[184]`: everyday roots with
  hand frequency tiers (90 core / 55 common / 40 default /
  18 rare + overrides).
- `AUTOCORRECT[142]`: scheme-unreachable spellings
  (`facebook` -> ফেসবুক).
- Sorted permutations `WORD_SORTED`, `WORD_REV_SORTED`,
  `AUTO_SORTED`, `AUTO_VAL_SORTED` + codepoint-length
  tables: every exact/prefix lookup is a binary search or
  a contiguous range scan. This is the array form of a
  prefix trie at this scale — no pointer chasing, the
  index is a handful of `const` arrays.
- Morphology by rule: `is_in_dictionary` = root, or root +
  up to two stripped suffixes (গুলো, দের, কে, তে, এর, র,
  থেকে, খানা, টা…), with junction-aware joins
  (`join_suffix`: মা + ের -> মায়ের).

### Generated dictionary (data layer, v0.4.0 content)

- 213,849 unique words = upodesh (MIT) ∪ Google lexicon
  (CC BY 4.0) ∪ bn_50k (CC BY-SA words; counts only feed
  tiers) ∪ the 184 roots, NFC-normalised with nukta
  composition, junk-filtered, deduplicated
  (`data/README.md` for counts + SHA-256, NOTICE for
  licences). Raw inputs are committed under `data/`.
- Words in codepoint order, bucketed by first codepoint
  (57 buckets). Each bucket is one newline-terminated
  blob; `DICT_BLOCK_OFFSETS` indexes every 128 words so a
  word is materialised by slicing its block, never by
  copying a bucket.
- Reverse index: `rev|NNNNNN` entries (rev =
  `bangla_to_phonetic(word)`, NNNNNN = global word index)
  bucketed by first rev byte (40 buckets), same block
  scheme. This is what lets `suggest` find dictionary
  words from their phonetic spelling.
- `DICT_ORIG_GLOBALS[184]`: the global indexes of the
  original roots inside the union — the seam where the
  hand tables' bands meet the full-dictionary bands.
- Tiers 0–9 per word (`weights_data.blood` blobs aligned
  bucket-for-bucket with the word blobs): tier 9 =
  original roots + most frequent bn_50k; absent-from-bn_50k
  words sit at tiers 2–3.

**File layout (0.5.0).** v0.4.0 shipped this as one
9,080,991-byte `dict_data.blood`. Blood parses it fine
(cold `blood check` ≈1.3 s), but no editor, diff, or
reviewer can open a 9 MB single-line-heavy file, and any
regeneration rewrote every line. The 0.5.0 generator
packs the same blobs greedily in bucket order into
group files of at most 768 KiB of escaped text
(`dict_blob_NN.blood`, `rev_blob_NN.blood`,
`weight_blob_NN.blood` in `src/data/`); the facades
(`dict_data.blood`, `weights_data.blood`) keep the index
arrays and name the per-bucket consts
(`DICT_BLOB_00…56`). Content is provably unchanged: the
generator was re-run and every blob string and index
array compared equal against the v0.4.0 files (see
CHANGELOG [0.5.0]). Cold compile time is unchanged
(1.35 s vs 1.32 s median, same machine) because total
source bytes are the same — the split buys reviewability
and diff locality, not speed, and says so.

## Generation (ownership)

Generated files are exactly the files under `src/data/`
plus nothing else. Every one opens with
`GENERATED by tools/generate_*.py -- do not edit by hand`
and the rebuild command. Ownership rules:

- `tools/generate_dictionary.py` reads `data/` (committed
  raw inputs) and the WORDS/WORD_REV tables in
  `src/lexicon/lexicon.blood` (asserting its Python port
  of `bangla_to_phonetic` still matches WORD_REV exactly),
  and rewrites `src/data/dict_data.blood`,
  `dict_blob_NN.blood`, `rev_blob_NN.blood`,
  `weights_data.blood`, `weight_blob_NN.blood`. It deletes
  stale group files before writing, so a packing change
  cannot leave orphans. It is byte-idempotent: running it
  on the committed tree produces no diff (CI enforces
  this), and running it twice produces the same bytes.
- `tools/generate_bijoy.py` reads a poriborton checkout
  (`../research/poriborton` by default, matching
  `~/okhor-work/research/poriborton`) and rewrites
  `src/data/bijoy_data.blood`. Its input is not committed
  (the table is 260 pairs; the extraction is documented
  in NOTICE), so CI does not re-run it; the committed
  output is verified by the Bijoy tests.
- Hand-written code never edits generated files; data
  changes go through the generators with the raw inputs
  committed beside their licences (`data/`).

## API surface discipline

The public API is the `pub` set: 78 functions + 4 handle
structs (counted with the 0.5.0 `priv` sweep; the v0.4.0
bare helpers were reachable in practice but never
documented, and are now `priv`). Naming taxonomy, frozen
since 0.4.0 and deliberately **not** renamed in 0.5.0
(the names are published in the registry; an architecture
pass must not break consumers):

- Owner prefix = the handle/type the first argument
  belongs to: `session_*`, `userdict_*`, `layout_*`,
  `custom_layout_*`, `autocorrect_*`, `dictionary_*`.
  Ownerless operations keep the bare verb/noun:
  `transliterate`, `suggest`, `candidates`, `normalize_typing`.
- Constructors: `*_new()` for pure empty values
  (`session_new`, `userdict_new`, `autocorrect_new`,
  `custom_layout_new`); `*_new_layout/_custom` for
  session modes.
- Mutators take `mut` first (`session_feed(mut s, key)`,
  `userdict_learn(mut d, typed, bangla)`,
  `autocorrect_add(mut rules, from, to)`,
  `custom_layout_set(mut cs, key, layer, value) -> bool`).
- Lookups return `Option` for routine absence; nothing
  traps; booleans only for total predicates
  (`is_in_dictionary`, `contains_bangla`).
- Known wart, documented not renamed: the `*_with`
  suffix is overloaded — `transliterate_with(s, rules)`
  takes `Autocorrect` rules while `candidates_with`,
  `suggest_with`, `spell_suggestions_with`,
  `is_in_dictionary_with`, `transliterate_user` and the
  `session_*_with` family take a `UserDict`. Renaming
  either family in a minor release would break published
  consumers for a cosmetic gain; a future major may
  split them (`*_rules` / `*_user`), and CHANGELOG will
  carry the deprecation if so.
- `dictionary_words()` returns the original 184 roots
  (legacy name, kept); the union is `dictionary_count()`
  (213,849), `dictionary_word_at`, `dictionary_page`,
  `dictionary_tier`.

## Sessions (state machine)

`Session` = raw input + mode (`"phonetic"`, a fixed-layout
name, or a custom layout's name) + per-key AltGr marks.
Transitions: `session_feed` / `session_feed_altgr` append
raw keys, `session_backspace` deletes the last grapheme
cluster of the raw input, `session_backspace_word`
deletes to the last space/newline, `session_commit_candidate`
replaces the current word's raw spelling with a chosen
candidate, `session_commit_learn` additionally records
the pairing into a `UserDict`, `session_commit` finalises
and clears, `session_reset` clears keeping the mode,
`session_set_layout` switches mode. The composition is
always recomputed from raw input (`session_composition`),
which is the invariant that makes incremental typing
byte-identical to whole-string `transliterate` /
`convert_keys_normalized` — locked by the session tests.

## Verification shape

- `tests/<layer>_tests.blood` (7 files, namespace
  `okhor.tests`, 40 tests with their 0.4.0 titles):
  scheme (14), lexicon (6), ranker (5), layouts (4),
  session (5), userdict (4), bijoy (2). The golden corpus
  (`tests/scheme_tests.blood`) is the 124-case v0.1.1 lock.
- `benches/okhor_bench_tests.blood`: 14 `blood bench`
  benches; save/compare names survive the 0.5.0 pass so
  `--compare v050-pre` (saved on v0.4.0) is a true A/B.
- `examples/demo.blood` + `examples/probe.blood` exercise
  every `pub` export (the `unwired_export` lint enforces
  this) and are consumer-safe (no `dbg`).
- CI (`.github/workflows/ci.yml`): fetch, check, lint,
  test, demo + probe runs, and a generator-idempotence
  step (`generate_dictionary.py` then `git diff
  --exit-code` on `src/data/`). The star-gate workflow is
  unchanged.
- A separate consumer package (path dep) typechecks and
  runs against the public API only — this is the check
  that the `priv` sweep did not overreach.

## Measured performance (0.5.0 vs 0.4.0)

Same harness, same machine, `blood bench` medians
(`--compare v050-pre`, saved on the v0.4.0 tree):
transliterate 0.996x, transliterate_raw 0.988x, suggest
0.988x, spell 1.002x (median ratios, all 14 benches within
±1.3% except transliterate_user at 0.943x, i.e. faster);
nothing in the refactor touches a hot path — files moved,
helpers were marked `priv`, blobs were repacked with
identical contents. Cold `blood check` (fresh `--db`):
1.35 s -> 1.32 s median (3 runs each, final A/B). Full table
in CHANGELOG [0.5.0] / the v0.5.0 report.

## Honest limits + next architecture steps

- The blob lexicon is not an FST: ~9 MB of source for
  213,849 words vs a minimised transducer's fraction of
  that. If binary size or cold-parse time ever matters
  more than source transparency, the next step is a
  LOUDS/FST blob format behind the same lexicon accessors
  (`dict_word_at_global` is the single seam).
- Full-dictionary spell search is bucketed by first
  codepoint: a word whose first letter is itself mistyped
  is found only among the 184 roots. Ranker-side fix
  (neighbour-bucket scan) is a behaviour change and waits
  for its own release with a golden diff.
- Layer arrows between same-namespace `priv` helpers are
  convention, not compiler-enforced (Blood 0.0.27 has no
  package-internal visibility boundary beyond `priv`
  fields). When Blood's planned folder=namespace lands,
  each layer folder becomes a namespace mechanically.
- No OS shell: session/layout/ranker are pure values a
  downstream IBus/TSF/CLI package drives (see ROADMAP).
  The trait-shaped dispatch of riti becomes relevant
  there, in the shell package, not in this library.
