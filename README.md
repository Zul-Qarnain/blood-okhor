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

**Status: published 0.2.0.** Okhor is available on
[GitHub](https://github.com/Zul-Qarnain/blood-okhor) and in
the [blood.supply](https://blood.supply/registry/#/zul-qarnain/okhor)
registry (see *Install* below).

**Honest limits (0.2.0):** Okhor is a library/engine only —
pure Blood conversion logic with no OS IME app shell yet
(no IBus/TSF shell, GUI, or layout editor; see
`docs/ROADMAP.md`), and the embedded dictionary is small
(184 words; 142 autocorrect entries; root+suffix morphology
recognises more forms by rule — see ARCHITECTURE). Unicode <-> Bijoy
conversion is not included yet either.

## Install

From GitHub:

```sh
blood pkg add github:Zul-Qarnain/blood-okhor@v0.2.0 --name okhor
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

Namespace `okhor`, version `0.2.0` (`okhor.version()`).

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

- `form_vowels(s)` — অ + kar -> independent vowel (অা -> আ).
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
- `dictionary_words() -> Vec<str>` — the embedded 184-word
  original common-word list (roots).
- `is_in_dictionary(word)`, `spell_suggestions(word)` —
  edit-distance spell help (empty when the word is known).
  `is_in_dictionary` also recognises a root plus common
  suffixes (গুলো, দের, কে, তে, ের, র, থেকে...), and
  `candidates` generates such forms while typing.

The embedded list is deliberately small and original; a
large corpus needs a permissively licensed word list, not a
copied one (roadmap).

### Reverse phonetic — Bangla -> Latin

- `bangla_to_phonetic(s)` — scheme read backwards.
  আমি -> `ami`, অক্ষর -> `okkhor`, কৃষ্ণ -> `krriShNo`.
  Meant for search keys/suggestions; dictionary-dependent
  words may not round-trip through `transliterate_raw`.
  Unicode <-> Bijoy conversion is **not** included yet
  (roadmap: only with a clean factual basic mapping).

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

- `src/okhor.blood` — phonetic engine, digits, user rules
- `src/dictionary.blood` — word list, autocorrect, suggest/spell
- `src/layouts.blood` — five fixed layouts + key conversion
- `src/automation.blood` — typing automation
- `src/reverse.blood` — Bangla -> Latin phonetic
- `src/session.blood` — incremental IME sessions + grapheme helpers
- `benches/okhor_bench_tests.blood` — `blood bench` benchmarks
- `tests/okhor_tests.blood` — exact-Unicode test suite
- `examples/demo.blood`, `examples/probe.blood` — runnable demos
- `docs/ARCHITECTURE.md` — layers, indexes, measured performance
- `docs/ANALYSIS.md`, `docs/ROADMAP.md` — reference analysis, roadmap

## License

MIT — see `LICENSE` and `NOTICE`.
