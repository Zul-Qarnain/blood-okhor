# Okhor architecture (0.4.0)

Okhor is a pure-Blood, capability-free (`caps: []`) Bangla
input-method *engine*: Avro Phonetic transliteration, five
fixed keyboard layouts plus importable custom layouts,
typing automation, suggestions / autocorrect / spell-check,
reverse phonetic, an incremental IME session API, a learned
user dictionary (0.3.0), and (new in 0.4.0) a full
213,849-word licensed dictionary plus Bijoy conversion. It contains no OS
IME shell, GUI, or layout editor — a downstream shell
(IBus/TSF/CLI/app) declares its own caps and calls this
library (see `docs/ROADMAP.md`).

## Layers

```
  downstream shell (not in this package: IBus / TSF / CLI / GUI)
        |  declares caps, calls the public API below
        v
  src/session.blood     incremental IME sessions: feed / backspace /
                        commit / reset / set_layout, grapheme helpers
        |
  +------------------+  +---------------------+  +----------------+
  | src/okhor.blood  |  | src/dictionary.blood|  | src/layouts.   |
  | phonetic engine: |  | roots + autocorrect,|  | blood          |
  | first-byte       |  | indexed lookups,    |  | five fixed     |
  | token dispatch,  |  | candidates/suggest, |  | layouts,       |
  | word autocorrect |  | spell-check,        |  | key conversion |
  +------------------+  +---------------------+  +----------------+
        |                       |                        |
        +-----------+-----------+------------------------+
                    v
  src/automation.blood   codepoint passes: reph -> kar-join ->
                         vowel-form -> chandrabindu (fused in
                         normalize_typing, one string build)
  src/reverse.blood      Bangla -> Latin phonetic (also feeds the
                         dictionary's reverse-spelling index)
  src/userdict.blood     learned pairs + counts, TSV export/import,
                         candidates_with / transliterate_user /
                         spell *_with, autocorrect text IO (0.3.0)
  src/layoutfile.blood   Avro v5 layout-file parser -> CustomLayout
                         (188 cells), custom converters (0.3.0)
  src/bijoy.blood        Bijoy <-> Unicode conversion (0.4.0)
  src/dict_data.blood    GENERATED union dictionary blobs +
                         reverse index (0.4.0, tools/)
  src/weights_data.blood GENERATED CC BY-SA-fenced frequency
                         tiers, aligned with dict_data (0.4.0)
```

All five files share namespace `okhor`; there is no global
mutable state. Every public function is a pure function of
its arguments (sessions carry their own raw input), which
is what makes the incremental-equals-whole property below
testable.

## Data structures (v0.2.0)

- **Phonetic tokenizer** (`okhor.blood`): first-byte dispatch
  on the raw ASCII bytes. 3-byte tokens (`t```, `chh`, `kkh`,
  `rri`), then 2-byte tokens, then digits, then 1-byte
  tokens — the same precedence as v0.1.1's slice-and-compare
  table, token for token (locked by a 124-case golden
  corpus captured from v0.1.1). The lookahead token is
  computed once per step, not twice.
- **Sorted index tables** (`dictionary.blood`, generated
  offline from the hand-written roots — see the comment
  block above `WORD_REV`):
  - `WORD_SORTED`: permutation of the 184 roots in codepoint
    order -> `dict_exact` by binary search.
  - `AUTO_SORTED`: permutation of the 142 autocorrect keys
    -> `autocorrect_word` by binary search.
  - `WORD_REV` / `WORD_REV_SORTED`: each root's
    reverse-phonetic spelling (captured from
    `bangla_to_phonetic`) and its sorted permutation ->
    prefix-range lookup by binary search. This replaces
    v0.1.1's per-call `bangla_to_phonetic(word)` recompute
    for every dictionary word on every `suggest` call.
  - `WORD_WEIGHT[184]`: hand-set frequency tiers (90
    everyday core, 55 common, 40 default, 18 rare, plus a
    few overrides) used to rank dictionary candidates.
  - `WORD_CP_LEN` / `WORD_REV_CP_LEN`: codepoint lengths,
    so edit-distance scans skip length-incompatible words
    without allocating.
- **Prefix buckets**: candidates whose key/reverse-spelling
  starts with the input form a contiguous range in the
  sorted tables; the range start is a binary search and the
  (small) bucket is restored to table order when order
  matters. This is the array-based equivalent of a prefix
  trie for a 184/142-entry table: no pointer chasing, the
  whole index is a handful of `const` arrays.
- **Morphology by rule**: `STRIP_SUFFIXES` (গুলো থেকে খানা
  গুলি দের কে তে ের টা র) are stripped (up to two) in
  `is_in_dictionary`; `GEN_SUFFIX_*` (গুলো গুলি দের কে তে র)
  generate root+suffix forms in `candidates` once the
  typist has typed past the root spelling. Effective
  vocabulary is therefore roots × suffixes without copying
  any corpus. Limits are documented in `dictionary.blood`:
  the stem must itself be a listed root (oblique pronoun
  stems like আমা- are not recognised), and generated forms
  are heuristic suggestions.
- **Grapheme clusters** (`session.blood`): a cluster is a
  base character plus following combining marks (kar signs,
  ং ঃ ঁ, nukta), with hasanta (্) pulling the next
  consonant in, so ক্ষ, স্ত্র, কি, র্ক are single clusters.
  `drop_last_grapheme` / `last_grapheme_len` operate on
  whole clusters.
- **Session**: raw keystrokes + mode. Composition is
  recomputed from the raw input on every key (`transliterate`
  in phonetic mode, `convert_keys_normalized` in a fixed
  layout), so key-by-key typing equals whole-string
  conversion at every prefix by construction, and
  backspace (which drops the last grapheme of the raw
  input) can never split a Bangla cluster in the output.
  Cost is O(input) per keystroke — word-scale inputs, fine
  for an IME preview; a future shell can cache prefixes.

## Ranked candidates

`candidates(input) -> Vec<(str, u64)>` (at most 16, highest
score first) and `suggest(input)` is its top-8 texts.
Score bands: exact autocorrect 100000; `transliterate`
90000; `transliterate_raw` 80000; dictionary prefix
70000 + 20·weight − index; autocorrect-key prefix
60200 − index; near-miss reverse spellings (edit ≤ 2)
40000 − 1000·distance + 5·weight − index; generated
root+suffix 30000 + 20·weight − index. One honest change
from v0.1.1: near-miss tails in `suggest` are now ordered
by frequency weight instead of pure dictionary order
(first elements and all existing test expectations are
unchanged; verified against a v0.1.1 golden capture).

## Complexity: v0.1.1 -> v0.2.0

| Operation | v0.1.1 | v0.2.0 |
|---|---|---|
| `autocorrect_word` | O(142) string compares | O(log 142) ≈ 8 byte-compares |
| `is_in_dictionary` (exact) | O(184) | O(log 184) ≈ 8 (+ bounded suffix strips) |
| `suggest` dictionary prefix | O(184) × `bangla_to_phonetic` recompute | binary search + bucket scan |
| `suggest` near-miss | O(184) full edit distances on recomputed spellings | length-filtered, bounded edit distance (early exit) on stored spellings |
| `spell_suggestions` | O(184) full edit distances | length-filtered bounded edit distance |
| `transliterate_raw` per token | ~40 slice+compare steps, lookahead computed twice | first-byte dispatch, lookahead once |
| `normalize_typing` | 4 passes, 4 string builds | 4 codepoint passes, 1 string build |
| `convert_keys` per key | layout-name compares per key | layout resolved once per call |

## Measured performance

Method: `blood bench benches/okhor_bench_tests.blood` (-O3,
median ns/iter) on this VPS, Blood **0.0.27** for both
sides — v0.1.1 code (`fd7b668`, in a git worktree) vs
v0.2.0 code, same bench file, paragraph = one phonetic /
Bangla sentence repeated 200×. Runs under Blood 0.0.26
showed the same ordering. Raw `blood bench` output is
reproducible with `--save`/`--compare`. The bench file is
named `*_tests.blood` so it lands in the test batch:
a plain `.blood` bench file breaks external consumers
(`std.perf.Bencher` service wiring is refused in fetched
`caps: []` packages — caught by a real git-dependency
consumer check and fixed before release).

| Benchmark | v0.1.1 ns/iter | v0.2.0 ns/iter | Change |
|---|---:|---:|---:|
| transliterate (paragraph) | 1,062,010 | 362,803 | −66% (2.9×) |
| transliterate_raw (paragraph) | 2,715,764 | 802,926 | −70% (3.4×) |
| suggest | 7,836,625 | 1,774,527 | −77% (4.4×) |
| spell_suggestions | 3,070,997 | 1,317,284 | −57% (2.3×) |
| normalize_typing | 1,111,641 | 185,260 | −83% (6.0×) |
| bangla_to_phonetic | 248,299 | 202,591 | −18% (1.2×) |
| convert_keys (5 layouts) | 10,498 | 8,247 | −21% |
| autocorrect_word/is_in_dictionary | 7,271 | 4,871 | −33% (1.5×) |
| autocorrect/dict tail+miss lookups | 31,117 | 9,188 | −70% (3.4×) |

Honest notes: `bangla_to_phonetic` and `convert_keys`
improved only modestly (their hot loops were already
byte/codepoint scans; the gains are cached kar lookups
and resolve-layout-once). The tail-lookup bench exists
because the original autocorrect bench hits early table
entries (where a linear scan is accidentally fast);
binary search wins everywhere else and at any larger
table size.

Behaviour lock: a 124-case golden corpus (transliterate +
transliterate_raw) and spell-suggestion outputs captured
from v0.1.1 are byte-identical in v0.2.0; `suggest` first
elements are unchanged (only frequency-ordered tails
moved, see above). The golden corpus is a committed test
(`golden corpus v0.1.1 lock`).

## Research grounding

Design lessons applied (ideas only; no paper text or code
copied):

- Hellsten et al., 2017, *Transliterated mobile keyboard
  input via weighted finite-state transducers* (Google):
  transliteration as weighted transduction. Okhor models
  typing as a deterministic token machine with weighted
  candidates (`candidates` scores), optimised offline
  (generated index tables) rather than per keystroke.
- Abdullah, Islam & Khan (BRAC), error-tolerant
  finite-state recognizer + string-pattern-similarity
  Bangla spell-checker: finite-state (here: sorted-table)
  dictionary lookup, error-pattern statistics kept small —
  bounded edit distance with length filtering, small
  suggestion lists (8).
- Sarker et al., 2020, Bangla word completion with Trie +
  LSTM + N-gram: prefix retrieval for completion. Okhor
  uses sorted-array prefix ranges (the trie-equivalent for
  this table size) + hand-set frequency weights; no neural
  model (size/caps budget).
- Majumder, 2025 (BRAC thesis), rule-based Bangla
  transliteration + suggestion: edit distance over a whole
  dictionary does not scale — candidate generation must be
  indexed. That is the prefix-bucket + length-filter
  design above.

## Blood toolchain 0.0.27

`blood toolchain install 0.0.27` succeeded on this VPS
(2026-12-30). The pristine v0.1.1 code and the v0.2.0 code
both pass check/lint/test under the 0.0.27 binary, so
0.2.0 pins toolchain 0.0.27 (`package.blood`, CI
`setup-blood`, README badge). The 0.0.27 stricter
ownership/capability/manifest checks and `std.Box` linear
values needed no code changes here (`caps: []` was
already the strictest posture). `pkg/text/font` (pure
Blood TTF/OTF) and the MCP catalog are **not** used by
this library; they are only noted as possible inputs for a
future GUI shell (roadmap).

## Known limits

- The original 184 roots + 142 autocorrect entries are
  still hand-written and keep their fast paths/bands. Over
  them sits the full 213,849-word union dictionary
  (upodesh MIT + Google lexicon CC BY 4.0 + bn_50k CC BY-SA
  words; generated blob index, see the v0.4.0 section below).
  No GPL/MPL dictionary data is copied. Full-dictionary
  spell search is first-codepoint-bucketed (exhaustive over
  the original roots).
- Session composition recomputes from raw input per
  keystroke (O(word length)); no incremental WFST state.
- `suggest` tail ordering changed (frequency weights);
  documented above. Everything else user-visible is
  locked by the golden corpus.
- No OS IME shell, GUI, or layout editor UI yet — see
  `docs/ROADMAP.md`. (Avro v5 layout-file *import* landed in
  0.3.0; Unicode<->Bijoy conversion landed in 0.4.0 with the
  documented limits in `src/bijoy.blood`.)

### v0.3.0 additions (data structures)

- `UserDict`: Vec of (typed, Bangla, count) capped at 4096
  pairs. Learned exact picks score 110000+10*min(count,50) in
  `candidates_with` (above every built-in band); empty dict
  returns `candidates` unchanged. `dict_best` picks the
  highest-count outcome. Export/import is plain TSV text.
- `CustomLayout`: name + Vec<str> of 188 cells (47 keys x 4
  layers, layer-major) in the built-ins' key order; the v5
  parser scans `Key_<KEY>_<LAYER>` elements byte-wise
  (CDATA/entities handled, malformed input -> None).
- `AUTO_VAL_SORTED` (v0.3.0 generated permutation) lets
  `is_in_dictionary` recognise autocorrect *values* as roots
  by binary search; `AUTO_CP_LEN` bounds the compound-stem
  candidate scan. Suffix generation applies the standard
  junctions (য় insertion, ৎ->ত, ং->ঙ) via `join_suffix`
  and recognition tries the inverse stem variants.
- Session carries per-key AltGr marks (one '0'/'1' per raw
  codepoint) so fixed/custom composition can honour AltGr
  key-by-key while phonetic composition ignores them;
  candidate commit and word-backspace mirror the reference
  IMEs' session surface (see
  `docs/REVERSE-ENGINEERING-MAP.md`).

### Measured performance (0.3.0 vs 0.2.0)

Same-session A/B (v0.2.0 code in a git worktree at e032a04
vs 0.3.0, Blood 0.0.27, median ns/iter): transliterate
386632 -> 402232 (+4.0%), suggest 1730555 -> 1791201
(+3.5%), transliterate_raw 808144 -> 801976 (-0.8%),
spell_suggestions 1286326 -> 1304296 (+1.4%),
normalize_typing 186473 -> 192783 (+3.4%),
bangla_to_phonetic 184570 -> 188357 (+2.0%). New benches:
transliterate_user 390668, candidates_with 1768779,
layoutfile_parse 9276. VPS run-to-run noise measured at
±5% (both versions moved that much between runs), so
read the small deltas as flat. The 124-case golden corpus
is byte-identical (locked by test).


### v0.4.0 additions (data structures)

- Full dictionary (`src/dict_data.blood`, generated by
  `tools/generate_dictionary.py` from `data/`): the union of
  upodesh words (MIT), Google bn lexicon first-column words
  (CC BY 4.0) and bn_50k words (CC BY-SA 4.0), plus the
  original 184 roots — 213,849 unique words after NFC +
  nukta composition and junk filtering (non-Bangla chars,
  no letter, >24 codepoints, sign/kar/hasanta-leading).
  Representation: words in codepoint order bucketed by
  first codepoint (57 buckets); each bucket is one
  newline-terminated blob (5,042,907 bytes total) with a
  block-offset index every 128 words. The reverse index
  (`rev|NNNNNN` entries, rev = `bangla_to_phonetic(word)`,
  generated by a Python port validated against WORD_REV)
  is bucketed by first rev byte (40 buckets, 3,578,496
  bytes). Lookups are two-level: binary search over
  block-first entries, then a <=129-entry sequential scan.
- Frequency tiers (`src/weights_data.blood`, LICENSE
  FENCED CC BY-SA 4.0): one digit char per word aligned
  with the Bangla buckets. Original roots and bn_50k
  count>=10000 are tier 9; bn_50k counts map down a log
  ladder (3000/800/250/80/25/8/3/1 -> tiers 8..1); words
  absent from bn_50k are tier 3 (upodesh+Google) or 2
  (single source). Only this file's digits are CC BY-SA;
  words and code stay under their own licenses (NOTICE).
- `candidates` bands for non-original words: exact
  reverse matches 93000 + 10*tier (85000 + 10*tier when the
  plain transliteration is itself a known word of
  equal-or-higher tier), reverse-prefix matches
  70000 + 200*tier - index/10000 (best 24 kept, prefix
  scans capped at 4096 entries). Original-root bands and
  scores are unchanged (originals skipped via the generated
  DICT_ORIG_GLOBALS index).
- Bijoy (`src/bijoy.blood` + generated `src/bijoy_data.blood`):
  260-entry cluster table reused as DATA under MIT from
  OpenBangla/poriborton (`tools/generate_bijoy.py`);
  conversion code is original Blood (front/back kar order,
  reph \xa9 / য-ফলা \xa8 / hasanta `&` suffix bytes, গু/শু/হু/হৃ
  specials, স্তু/ন্তু ‘ specials, front-facing kar glyph
  choice). The reverse parser longest-matches the reversed
  table (259 entries; the one duplicated Bijoy value `q`
  resolves to precomposed য়).

### Measured performance (0.4.0 vs 0.3.0)

Same benchmark harness (Blood 0.0.27, -O3, median ns/iter,
saved baselines): transliterate 403031 -> 396871 (0.98x,
within noise), transliterate_raw 824611 -> 818615 (0.99x),
suggest 1828005 -> 4629789 (2.53x per 60 calls:
~30µs -> ~77µs per call, interactive), candidates_with
1775788 -> 4513389 (2.54x, same reason), spell_suggestions
1337328 -> 44635298 (33x per 40 calls: ~33µs -> ~1.1ms per
call; on-demand API, bucketed over ~18k words). New benches:
bijoy (forward+reverse on the 200-repeat paragraph)
2355349, dictionary (count/word_at/is_in/tier x50) 442422.
Golden battery (54 phonetic inputs + 10 spell inputs,
v0.3.0 worktree vs 0.4.0): `transliterate` and
`transliterate_raw` byte-identical on all 54; `suggest`
top-1 changes exactly 3 (sona, tomake, proyojon — dictionary
spellings now beat scheme guesses); listed in CHANGELOG.
`blood check` on the package: ~0.5s warm, ~1.3s with the
generated files first parsed. Source sizes: dict_data.blood
8.7MB, weights_data.blood 211KB, bijoy_data.blood ~30KB.
