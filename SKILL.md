---
name: okkhor
description: Use Okkhor, the pure-Blood Bangla input-method logic library (Avro Phonetic transliteration, five fixed layouts Probhat/National/Munir Optima/Avro Easy/Bornona, typing automation, suggestions/autocorrect, reverse phonetic). Use when a task needs English-phonetic -> Bangla Unicode conversion (ami -> আমি), fixed-layout keystroke conversion, Bangla digit conversion, or Bangla -> Latin phonetic spelling.
---

# Okkhor

Pure Blood 0.0.26 library, namespace `okkhor`, `caps: []` (no
IO/Env/Stdio). Local and unpublished; import by path until
Shihab approves publishing. MIT, clean-room (see `NOTICE`) —
never copy code/data from Avro Keyboard or OpenBangla
Keyboard into this package.

## Core calls

| Need | Call | Example |
|---|---|---|
| Phonetic + autocorrect | `okkhor.transliterate(s)` | `"ami bangla"` -> `আমি বাংলা` |
| Scheme only, no dictionary | `okkhor.transliterate_raw(s)` | `"dhonnobad"` -> `ধন্নবাদ` |
| User autocorrect rules first | `okkhor.transliterate_with(s, rules)` with `okkhor.autocorrect_new()` / `okkhor.autocorrect_add(mut rules, from, to)` | rules checked before the 141-entry built-in table |
| Fixed-layout typing | `okkhor.convert_keys(layout, keys)` | `("probhat","vmi")` -> `আমি`; `("national","fhQVh")` -> `বাংলা` |
| Fixed-layout + automation | `okkhor.convert_keys_normalized(layout, keys)` | what an IME shell commits |
| AltGr layer | `okkhor.convert_keys_altgr(layout, keys)`, `okkhor.layout_key(layout, key, layer)` (0 normal, 1 shift, 2 AltGr, 3 shift+AltGr) | `layout_key("probhat","a",0)` -> `া` |
| Layout names | `okkhor.layout_names()` | `probhat, national, munir-optima, avro-easy, bornona` |
| Reverse phonetic | `okkhor.bangla_to_phonetic(s)` | `আমি` -> `ami`, `অক্ষর` -> `okkhor` |
| Suggestions while typing | `okkhor.suggest(input)` (max 8) | `suggest("bhalo")` starts `ভালো` |
| Spell help | `okkhor.spell_suggestions(word)`, `okkhor.is_in_dictionary(word)`, `okkhor.dictionary_words()` | 184-word original list |
| Digits | `okkhor.to_bangla_digits(s)` / `okkhor.to_ascii_digits(s)` | `2026` <-> `২০২৬` |
| Typing automation | `okkhor.form_vowels/join_kars/fix_chandrabindu/fix_reph/normalize_typing(s)` | pure functions over Bangla text |

Layout names are exactly: `probhat`, `national`,
`munir-optima`, `avro-easy`, `bornona`. Unknown layout in
`convert_keys*` returns input unchanged; `layout_key`
returns `""`.

## Scheme notes that surprise

- Case is meaningful: `T` ট vs `t` ত, `D` ড vs `d` দ,
  `N` ণ vs `n` ন, `S/sh` শ vs `Sh` ষ. Sentence-initial
  capitals (`Ami`) are an Okkhor extension mapping like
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
the stdlib share): `~/.blood/toolchains/v0.0.26/blood`.

```
blood load . && blood check && blood lint && blood test
blood run okkhor.examples.demo     # showcase of every public API
blood run okkhor.examples.probe    # edge-case table
```

Gates: check ok, lint 0 findings, all tests pass. Any new
public export must be called from `examples/demo.blood` or
lint `unwired_export` fires. Tests assert exact Unicode —
pin codepoints for nukta letters (ড় = U+09DC precomposed).

## Not implemented (roadmap)

OS IME shell (IBus/TSF), GUI/layout editor, Avro layout-file
v5 import, Unicode<->Bijoy, large dictionary. See
`docs/ROADMAP.md` before promising any of these.
