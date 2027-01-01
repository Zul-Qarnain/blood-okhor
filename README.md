# Okhor (অক্ষর)

[![CI](https://github.com/Zul-Qarnain/blood-okhor/actions/workflows/ci.yml/badge.svg)](https://github.com/Zul-Qarnain/blood-okhor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Blood 0.0.27](https://img.shields.io/badge/Blood-0.0.27-red.svg)](https://github.com/anomalyco/blood)

An Avro Keyboard + OpenBangla Keyboard equivalent in [Blood](https://github.com/anomalyco/blood):
Avro Phonetic transliteration, five fixed Bangla keyboard
layouts, typing automation, suggestions/autocorrect, and
reverse phonetic conversion — as a pure, capability-free
Blood library (`caps: []`).

**Name.** Okhor is the chosen project name for অক্ষর
("letter"). The strict Avro Phonetic spelling is
"okkhor", and like Avro, Okhor's autocorrect dictionary
also accepts "okhor" and gives অক্ষর
(`transliterate("okhor")` is অক্ষর). Typing follows the documented
Avro Phonetic scheme (see the scheme highlights under
*API* below, and `phonetic_scheme()`).

Okhor is an **original clean-room implementation**. It was
written from the documented Avro Phonetic scheme and the
factual, published key legends of the fixed layouts. No
source code or dictionary/data files were copied from
Avro Keyboard (MPL-2.0) or OpenBangla Keyboard (GPL-3.0);
see `NOTICE` and `docs/ANALYSIS.md`.

**Status: published 0.5.1.** Okhor is available on
[GitHub](https://github.com/Zul-Qarnain/blood-okhor) and in
the [blood.supply](https://blood.supply/registry/#/zul-qarnain/okhor)
registry (see *Install* below).

**Honest limits:** Okhor is a library/engine only —
pure Blood conversion logic with no OS IME app shell yet
(no IBus/TSF shell, GUI, or layout editor; see
`docs/ROADMAP.md`). The embedded dictionary is the full
213,849-word union of upodesh + Google lexicon + bn_50k +
the original 184 roots, generated into a bucketed blob
index (see *Suggestions, dictionary, spell-check* below
and `docs/ARCHITECTURE.md`). 0.5.0 was an architecture-only
release (layered `src/`, split generated data, tightened
visibility) with no behaviour change; 0.5.1 fixes
sentence-case/all-caps typing (see CHANGELOG). Spell
search over the full dictionary is bucketed by first letter
(dictionary words whose first letter is itself mistyped are
found only among the original 184 roots). Bijoy conversion
has documented limits (joiners dropped, the forward
স্তু-family loss). Since 0.3.0 users can teach missing words
via the learned `UserDict`, and layout files in Avro v5 format
can be imported as editable custom layouts.

## Install

From GitHub:

```sh
blood pkg add github:Zul-Qarnain/blood-okhor@v0.5.1 --name okhor
```

Or from the [blood.supply registry](https://blood.supply/registry/#/zul-qarnain/okhor):

```sh
blood pkg add zul-qarnain/okhor
```

No caps or grants lines are needed: this package declares
`caps: []` and asks for nothing.

## Quick start

```blood
namespace app

pub fn main() {
    assert okhor.transliterate("ami bangla bhalobashi") == "আমি বাংলা ভালোবাসি"
    assert okhor.transliterate("kemon acho") == "কেমন আছো"
    assert okhor.bangla_to_phonetic("আমি") == "ami"
    assert okhor.convert_keys("probhat", "vmi") == "আমি"
}
```

Run the bundled demo from the package root (needs a full
Blood toolchain install, e.g. `blood toolchain install 0.0.27`;
use that binary, not a bare copy — see `docs/ANALYSIS.md`).
The demo/probe are consumer-safe (no `dbg`): each builds its
showcase as a string internally and `main()` asserts key lines,
so `blood run` exits 0 silently by design — copy the pattern
into your own cap-declaring app if you want visible output:

```
blood run okhor.examples.demo
```

A second, larger probe of edge cases lives in
`examples/probe.blood` (`blood run okhor.examples.probe`).

## API

Namespace `okhor`, version `0.5.1` (`okhor.version()`).

### Avro Phonetic — English -> Bangla

- `transliterate(s)` — scheme + built-in autocorrect
  dictionary, word by word. `ami` -> আমি, `bangla` -> বাংলা,
  `dhonnobad` -> ধন্যবাদ, `facebook` -> ফেসবুক.
- `transliterate_raw(s)` — the documented scheme only, no
  dictionary. `dhonnobad` -> ধন্নবাদ (dictionary form needs
  `transliterate`).
- `transliterate_with(s, rules)` — user rules first.
- `autocorrect_new()` / `autocorrect_add(rules, from, to)` —
  user autocorrect entries (add replaces an existing entry).
- `autocorrect_word(word) -> Option<str>`,
  `autocorrect_entries() -> Vec<(str, str)>` (142 entries).
- `to_bangla_digits(s)`, `to_ascii_digits(s)` — 2026 <-> ২০২৬.
- `contains_bangla(s)`, `phonetic_scheme()` — helpers and the
  scheme table for layout viewers/help.

Scheme highlights: independent vowels vs kar forms by
context, consonants with case sensitivity (`T/t`, `D/d`,
`N/n`, `S/sh/Sh`), conjuncts via hasanta (`kkh` ক্ষ,
`str` স্ত্র), reph (`kormo` কর্ম), য-ফলা/ব-ফলা (`bybohar`
ব্যবহার, `bishwo` বিশ্ব), signs (ং ঃ ঁ ৎ), danda (`.` -> ।),
taka (`$` -> ৳), Bangla digits, backtick escape (`ek`i` একই).

Documented extensions beyond the bare scheme: sentence-initial
capitals map like lowercase (`Ami` -> আমি), `aa` is আ/া, and a
word-final `o` after a simple consonant is ো (`bhalo` ভালো)
while after a conjunct it stays inherent (`kormo` কর্ম).

### Fixed layouts

`layout_names()` -> `["probhat", "national", "munir-optima",
"avro-easy", "bornona"]`. Each layout covers all 47 main keys
(a-z, 0-9, punctuation) in four layers: normal, shift, AltGr,
shift+AltGr.

- `layout_key(layout, key, layer)` — one key's character;
  layer 0/1/2/3 = normal/shift/AltGr/shift+AltGr.
  `layout_key("probhat", "a", 0)` is া.
- `convert_keys(layout, keys)` — simulate typing US-layout
  keystrokes (uppercase/shifted symbols select the shift
  layer). `convert_keys("probhat", "vmi")` is আমি;
  `convert_keys("national", "fhQVh")` is বাংলা.
- `convert_keys_altgr(layout, keys)` — AltGr layer with
  fallback to normal/shift where unmapped.
- `convert_keys_normalized(layout, keys)` — `convert_keys`
  plus the typing automation below; what an IME shell would
  commit.

### Typing automation (pure functions over Bangla text)

- `form_vowels(s)` — অ + kar -> independent vowel (অা -> আ);
  since 0.3.0 also a word-start kar (া -> আ) and hasanta+kar (্ু -> উ).
- `join_kars(s)` — preposed-kar reordering and ে+া -> ো
  joining for fixed-layout typing order (িক -> কি).
- `fix_chandrabindu(s)` — ঁ position fixing (কঁা -> কাঁ).
- `fix_reph(s)` — old-style reph (কর্ -> র্ক).
- `normalize_typing(s)` — all four, in order.

### Suggestions, dictionary, spell-check

- `suggest(input) -> Vec<str>` — up to 8 ranked candidates
  for phonetic input being typed. `suggest("bhalo")` starts
  with ভালো and includes ভালোবাসা.
- `candidates(input) -> Vec<(str, u64)>` — the same ranking
  with scores (at most 16; see `docs/ARCHITECTURE.md` for
  the score bands). Dictionary hints are ranked by
  hand-set frequency weights.
- `dictionary_words() -> Vec<str>` — the original 184-word
  common-word list (roots), unchanged since 0.1.
- `dictionary_count()`, `dictionary_word_at(i)`,
  `dictionary_page(start, n)`, `dictionary_tier(word)` — the
  full v0.4.0 union dictionary (213,849 words in sorted
  order; tier 0-9 from bn_50k log-frequency, roots are 9).
- `is_in_dictionary(word)`, `spell_suggestions(word)` —
  edit-distance spell help (empty when the word is known).
  `is_in_dictionary` also recognises a root plus common
  suffixes (গুলো, দের, কে, তে, ের, র, থেকে...), and
  `candidates` generates such forms while typing.

Since 0.4.0 the dictionary behind `is_in_dictionary`,
`candidates`/`suggest` and `spell_suggestions` is the union
of every permissively licensed source available: upodesh
words (MIT), the Google bn lexicon (CC BY 4.0) and bn_50k
frequency words (CC BY-SA 4.0, words only — the frequency
tiers derived from its counts live in their own fenced file,
`src/data/weights_data.blood`; see NOTICE and data/README.md for
per-source licenses, counts and regeneration). Original-root
bands/scores are unchanged; new full-dictionary words rank by
frequency tier inside their bands (exact reverse-phonetic
matches 93000 + 10*tier, prefix matches 70000 + 200*tier).

### Learned user dictionary (0.3.0)

- `userdict_new()`, `userdict_learn(dict, typed, bangla)` —
  teach typed->Bangla pairings with commit counts (stronger
  counts win competing outcomes for one typed word).
- `userdict_count`, `userdict_forget`, `userdict_len`,
  `userdict_entries` — inspect/maintain the learned pairs.
- `userdict_export(dict)` / `userdict_import(text)` — TSV
  lines (`typed<TAB>bangla<TAB>count`) for shell persistence.
- `candidates_with(input, dict)` / `suggest_with(input, dict)` —
  learned exact picks outrank every built-in band; an empty
  dict returns `candidates(input)` exactly.
- `transliterate_user(s, dict)` — learned whole-word pairs
  (and their case/compound variants) win over built-ins.
- `is_in_dictionary_with(word, dict)`,
  `spell_suggestions_with(word, dict)` — learned words count
  as known to the spellchecker.
- `autocorrect_user_entries(rules)`, `autocorrect_export(rules)`,
  `autocorrect_import(text)` — list/persist user rules as
  `from<TAB>to` lines (space-separated autodict lines import too).

Also new in 0.3.0: suffix junctions (মা + ের = মায়ের) and
compound stem+suffix transliteration (`manushgulo` ->
মানুষগুলো), punctuation-aware `candidates` (`ami,` keeps its
comma on every candidate), ALL-CAPS lookup + letter-name
candidates (`FACEBOOK` -> ফেসবুক, `USA` offers ইউএসএ), and
autocorrect-produced words recognised as dictionary roots
(সবের is known).

### Custom layout files (0.3.0)

- `layoutfile_parse(text) -> Option<CustomLayout>` — parse an
  Avro layout file (v5 format: `Key_<KEY>_<LAYER>` elements,
  CDATA/entities understood) into an editable layout; None for
  non-5 versions or keyless text. No layout data is embedded.
- `custom_layout_new(name)`, `custom_layout_set(cs, key, layer, value)`,
  `custom_layout_key(cs, key, layer)`, `custom_layout_name(cs)`.
- `convert_keys_custom(cs, keys)`, `convert_keys_custom_altgr`,
  `convert_keys_custom_normalized` — custom-layout typing.

### Reverse phonetic — Bangla -> Latin

- `bangla_to_phonetic(s)` — scheme read backwards.
  আমি -> `ami`, অক্ষর -> `okkhor`, কৃষ্ণ -> `krriShNo`.
  Meant for search keys/suggestions; dictionary-dependent
  words may not round-trip through `transliterate_raw`.
### Bijoy (legacy) conversion (0.4.0)

- `unicode_to_bijoy(s)` — Bangla Unicode -> Bijoy 2000
  encoding as Unicode codepoints of the legacy bytes:
  `unicode_to_bijoy("বাংলা আমার ভাষা।")` is
  `"evsjv Avgvi fvlv|"`.
- `bijoy_to_unicode(s)` — the inverse parser:
  `bijoy_to_unicode("evsjv Avgvi fvlv|")` is
  `"বাংলা আমার ভাষা।"`. Round-trips the table-covered
  clusters; documented limits are in `src/bijoy/bijoy.blood`
  (joiners dropped; `|`/`\`/ASCII digits read back as
  ।/॥/Bangla digits; the reference forward loss for
  ত-final conjunct + ু beyond স্তু/ন্তু). The conversion
  table data is reused under MIT from OpenBangla/poriborton
  (see NOTICE); the Blood code around it is original.

### Incremental IME sessions (0.2.0)

For keyboard shells, `session_*` drives one key at a time:

```blood
let s = okhor.session_new()             // phonetic mode
okhor.session_feed(mut s, "a")          // -> "আ"
okhor.session_feed(mut s, "m")          // -> "আম"
okhor.session_feed(mut s, "i")          // -> "আমি"
okhor.session_candidates(s)             // ranked hints for current word
okhor.session_backspace(mut s)          // grapheme-safe
okhor.session_commit(mut s)             // -> "আমি", clears input
okhor.session_set_layout(mut s, "probhat")  // fixed-layout mode
okhor.session_commit_candidate(mut s, 0)    // commit chosen candidate
okhor.session_backspace_word(mut s)         // delete current word
okhor.session_feed_altgr(mut s, "a")        // AltGr layer (fixed modes)
let d = okhor.userdict_new()
okhor.session_commit_learn(mut s, mut d, 0) // commit + learn the pairing
okhor.session_new_custom(custom_layout)     // parsed layout-file mode
```

Key-by-key composition equals `transliterate(whole)` at
every prefix (tested). `drop_last_grapheme(s)` /
`last_grapheme_len(s)` handle conjunct/kar clusters
(ক্ষ, স্ত্র, কি, র্ক) as units.

## Development

```
blood load .
blood pkg fetch
blood check
blood lint     # 0 findings
blood test     # 26 tests, exact Unicode expectations
```

Toolchain: Blood 0.0.27 (`package.blood` pins it; upgraded
from 0.0.26 in 0.2.0 after a full green check/lint/test).
Benchmarks: `blood bench benches/okhor_bench_tests.blood`
(measured v0.1.1 -> v0.2.0 on Blood 0.0.27: transliterate
−66%, raw −70%, suggest −77%, spell −57%, normalize −83%,
reverse −18%, convert_keys −21%; see
`docs/ARCHITECTURE.md`). All
example data is fake/common words; no credentials, no
network use at runtime, no capabilities.

## Layout of this package

Layered `src/` tree, one-way dependencies (see
`docs/ARCHITECTURE.md` for the full picture):

- `src/scheme/` — `okhor.blood` phonetic engine + digits +
  user rules, `reverse.blood` Bangla -> Latin phonetic,
  `automation.blood` typing automation
- `src/layouts/` — `layouts.blood` five fixed layouts +
  key conversion, `layoutfile.blood` Avro v5 layout-file
  parser + custom layouts
- `src/lexicon/` — `lexicon.blood` word list, autocorrect,
  indexed lookups, full-dictionary accessors;
  `userdict.blood` learned user dictionary
- `src/ranker/` — `ranker.blood` `candidates` / `suggest` /
  `spell_suggestions`
- `src/bijoy/` — `bijoy.blood` Bijoy 2000 <-> Unicode
- `src/session/` — `session.blood` incremental IME sessions
  + grapheme helpers
- `src/data/` — GENERATED files only (`dict_data.blood`
  facade + `dict_blob_NN` / `rev_blob_NN` groups,
  `weights_data.blood` facade + `weight_blob_NN` groups,
  `bijoy_data.blood`); rebuild with
  `tools/generate_dictionary.py` / `tools/generate_bijoy.py`,
  never edit by hand
- `tests/` — per-layer exact-Unicode test files
  (`scheme_tests.blood`, `lexicon_tests.blood`,
  `ranker_tests.blood`, `layouts_tests.blood`,
  `session_tests.blood`, `userdict_tests.blood`,
  `bijoy_tests.blood`; 40 tests)
- `benches/okhor_bench_tests.blood` — `blood bench` benchmarks
- `examples/demo.blood`, `examples/probe.blood` — runnable demos
- `docs/ARCHITECTURE.md` — layers, data layout, measured performance
- `docs/ANALYSIS.md`, `docs/ROADMAP.md` — reference analysis, roadmap
- `AGENTS.md` — contributor/agent quick rules

## License

MIT — see `LICENSE` and `NOTICE`.
