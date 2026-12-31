---
name: okhor
description: Use Okhor, the pure-Blood Bangla input-method logic library (Avro Phonetic transliteration, five fixed layouts Probhat/National/Munir Optima/Avro Easy/Bornona, typing automation, suggestions/autocorrect, reverse phonetic). Use when a task needs English-phonetic -> Bangla Unicode conversion (ami -> আমি), fixed-layout keystroke conversion, Bangla digit conversion, or Bangla -> Latin phonetic spelling.
---

# Okhor

Pure Blood 0.0.27 library, namespace `okhor`, `caps: []` (no
IO/Env/Stdio). Published 0.5.0: `blood pkg add
github:Zul-Qarnain/blood-okhor@v0.5.0 --name okhor` or
`blood pkg add zul-qarnain/okhor`. MIT for the code (clean-room, see `NOTICE`) — never copy
code/data from Avro Keyboard or OpenBangla Keyboard into
this package. Dictionary/Bijoy data carries its own source
licenses (NOTICE + data/README.md); regenerate with
`python3 tools/generate_dictionary.py` /
`tools/generate_bijoy.py`, never edit generated files.

## Core calls

| Need | Call | Example |
|---|---|---|
| Phonetic + autocorrect | `okhor.transliterate(s)` | `"ami bangla"` -> `আমি বাংলা` |
| Scheme only, no dictionary | `okhor.transliterate_raw(s)` | `"dhonnobad"` -> `ধন্নবাদ` |
| User autocorrect rules first | `okhor.transliterate_with(s, rules)` with `okhor.autocorrect_new()` / `okhor.autocorrect_add(mut rules, from, to)` | rules checked before the 142-entry built-in table (indexed binary search) |
| Fixed-layout typing | `okhor.convert_keys(layout, keys)` | `("probhat","vmi")` -> `আমি`; `("national","fhQVh")` -> `বাংলা` |
| Fixed-layout + automation | `okhor.convert_keys_normalized(layout, keys)` | what an IME shell commits |
| AltGr layer | `okhor.convert_keys_altgr(layout, keys)`, `okhor.layout_key(layout, key, layer)` (0 normal, 1 shift, 2 AltGr, 3 shift+AltGr) | `layout_key("probhat","a",0)` -> `া` |
| Layout names | `okhor.layout_names()` | `probhat, national, munir-optima, avro-easy, bornona` |
| Reverse phonetic | `okhor.bangla_to_phonetic(s)` | `আমি` -> `ami`, `অক্ষর` -> `okkhor` |
| Suggestions while typing | `okhor.suggest(input)` (max 8), `okhor.candidates(input)` -> `Vec<(str, u64)>` scored | `suggest("bhalo")` starts `ভালো`; `candidates("bhalo")[0]` is `("ভালো", 90000)` |
| IME session (key-by-key) | `okhor.session_new()` / `session_new_layout(name)`, `session_feed(mut s, key)`, `session_backspace`, `session_commit`, `session_reset`, `session_set_layout(mut s, name)`, `session_composition(s)`, `session_candidates(s)` | feed `a`,`m`,`i` -> `আ`, `আম`, `আমি` (= `transliterate`) |
| Learned user dictionary | `okhor.userdict_new()`, `userdict_learn(mut d, typed, bangla)`, `candidates_with(input, d)`, `transliterate_user(s, d)`, `userdict_export(d)` / `userdict_import(text)` | learned exact picks outrank built-ins; empty dict = legacy behaviour |
| Custom layout files | `okhor.layoutfile_parse(text) -> Option<CustomLayout>`, `convert_keys_custom(cs, keys)`, `session_new_custom(cs)` | Avro v5 format import; no layout data embedded |
| Session candidate commit | `okhor.session_commit_candidate(mut s, idx)`, `session_commit_learn(mut s, mut d, idx)`, `session_backspace_word(mut s)`, `session_feed_altgr(mut s, key)` | commit chosen candidate; learn the pairing |
| Grapheme-safe delete | `okhor.drop_last_grapheme(s)`, `okhor.last_grapheme_len(s)` | `drop_last_grapheme("কর্ম")` -> `ক` |
| Spell help | `okhor.spell_suggestions(word)`, `okhor.is_in_dictionary(word)`, `okhor.dictionary_words()` | full 213,849-word union behind `is_in_dictionary`/`spell_suggestions` (spell is first-letter bucketed over the full set, exhaustive over the 184 roots); `dictionary_words()` still returns the 184 roots; `dictionary_count()`/`dictionary_word_at()`/`dictionary_page()`/`dictionary_tier()` expose the union |
| Bijoy (legacy) conversion | `okhor.unicode_to_bijoy(s)`, `okhor.bijoy_to_unicode(s)` | `"বাংলা"` -> `"evsjv"` and back; documented limits in `src/bijoy/bijoy.blood` |
| Digits | `okhor.to_bangla_digits(s)` / `okhor.to_ascii_digits(s)` | `2026` <-> `২০২৬` |
| Typing automation | `okhor.form_vowels/join_kars/fix_chandrabindu/fix_reph/normalize_typing(s)` | pure functions over Bangla text |

Layout names are exactly: `probhat`, `national`,
`munir-optima`, `avro-easy`, `bornona`. Unknown layout in
`convert_keys*` returns input unchanged; `layout_key`
returns `""`.

## Scheme notes that surprise

- Case is meaningful: `T` ট vs `t` ত, `D` ড vs `d` দ,
  `N` ণ vs `n` ন, `S/sh` শ vs `Sh` ষ. Sentence-initial
  capitals (`Ami`) are an Okhor extension mapping like
  lowercase.
- Word-final `o` after a simple consonant is ো
  (`bhalo` -> ভালো); after a conjunct it stays inherent
  (`kormo` -> কর্ম).
- Backtick escapes: `ek`i` -> একই, `a`` -> া, `ag`lano` breaks
  the conjunct. `.` -> । (danda), `$` -> ৳, `^` -> ঁ,
  `:` -> ঃ (but literal `:` between digits, `10:30`).
- `transliterate` applies the autocorrect dictionary
  (`facebook` -> ফেসবুক); `transliterate_raw` does not.
  Report scheme bugs against `transliterate_raw` first.

## Verify changes

Use the installed toolchain binary (bare binary copies lack
the stdlib share): `~/.blood/toolchains/v0.0.27/blood`.

```
blood load . && blood check && blood lint && blood test
blood run okhor.examples.demo     # asserting showcase main (silent, exit 0)
blood run okhor.examples.probe    # edge-case table (silent, exit 0)
```

Gates: check ok, lint 0 findings, all tests pass. Any new
public export must be called from `examples/demo.blood` or
lint `unwired_export` fires. Tests assert exact Unicode —
pin codepoints for nukta letters (ড় = U+09DC precomposed).

## Not implemented (roadmap)

OS IME shell (IBus/TSF), GUI/layout editor. See
`docs/ROADMAP.md` before promising any of these. (Avro
layout-file v5 import, Unicode<->Bijoy and the large
licensed dictionary all landed by 0.4.0; 0.5.0 is an
architecture-only layered restructure — same API,
no behaviour change; see `docs/ARCHITECTURE.md`.)
