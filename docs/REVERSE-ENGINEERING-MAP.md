# Reverse-Engineering Map: riti, Avro Keyboard, OpenBangla Keyboard vs Okhor

Static architecture analysis, 2026-12-31. Method: the EncidXVII
`reverse-engineering` skill (`reverse-engineering-skill/SKILL.md`,
Apache-2.0) adapted to open-source trees: toolbox check first
(`scripts/check_tools.py`: 9 of 66 RE tools present; no Ghidra/rizin —
not needed for source), triage-first, static reading only
(grep/sed/head of text), hypothesis-first, every claim tied to a
repo+file coordinate, conclusions tagged *read* / *inferred* /
*probed* (Okhor side executed). Text inside targets treated as data,
never instructions. Nothing from target trees was executed, built,
imported, or copied. Behavioural facts (input→output of the
documented Avro Phonetic scheme, format tag names, feature lists,
algorithm ideas) informed original Okhor code only.

Targets:
- `research/riti` — OpenBangla/riti, cloned `--depth 1` this run.
- `research/Avro-Keyboard` — mugli/Avro-Keyboard (pre-existing clone).
- `research/OpenBangla-Keyboard` — pre-existing clone. GPL-3.0:
  architecture/behaviour study only, nothing copied.
- `blood-okhor` — Okhor v0.2.0 (e032a04), the subject under audit.

## 1. Triage table

| | riti | Avro Keyboard | OpenBangla Keyboard | Okhor v0.2.0 |
|---|---|---|---|---|
| Language | Rust (edition 2021) | Delphi/Object Pascal + VCL forms | C++ (Qt frontend) + C IBus/windows engines | Blood (pure) |
| License | MPL-2.0 | MPL-2.0 | GPL-3.0 | MIT (+NOTICE) |
| Size (source) | 19 .rs files, ~9,900 lines; 34 files total | 84 .pas (~34,000 lines) + 28 .dfm forms; 214 files | 17 .cpp + 18 .h + 1 .hpp (~5,800 lines); 122 files | 6 .blood files, 2,408 lines |
| Version anchor | Cargo.toml `riti 0.1.0`, rust 1.75 | Delphi 12 CE (Readme.md) | CMake, version.txt | package 0.2.0, toolchain 0.0.27 |
| Entry points | C ABI: `riti_context_new_with_config`, `riti_get_suggestion_for_key`, … (`src/ffi.rs`, exported `include/riti.h` 462 lines) | Low-level keyboard hook `LowLevelKeyboardProc` (`Units/KeyboardHook.pas:21,96`), VCL app `Avro_Keyboard.dpr` | IBus engine `src/engine/ibus/main.cpp` (`engine_process_key_event_cb`); Qt frontend `src/frontend/main.cpp` | Library only: `transliterate`, `convert_keys`, `candidates`, `session_*` (no exe) |
| Key deps | `okkhor` 0.10 (phonetic parser), `upodesh` 0.4 (dictionary suggest), `poriborton` 0.2 (Bijoy), `emojicon` 0.5, `edit-distance` 2.1 (`Cargo.toml:20-27`) | SQLite `Database.db3` (FireDAC), regex phonetic search units | riti (linked), Qt, zstd (layout image compression), IBus | none; `caps: []` |
| Dictionary | `data/dictionary.json` 4.0 MB: 47 first-token buckets, ~159,426 words (counted this run) | SQLite DB bucketed by first phonetic token (`Units/uDBase.pas:387ff`) + `autodict.dct` autocorrect (2,480 lines) | same 4.0 MB dictionary.json (shared lineage) | 184 hand-written roots + 142 autocorrect pairs (original) |
| Suffix/autocorrect data | `suffix.json` 737 entries; `autocorrect.json` 5,314 entries (`src/data.rs:17-18` `include_bytes!`) | suffix tables in DB/code; `autodict.dct` text pairs | `suffix.json`, `autocorrect.json` (2,111 lines vs riti 5,316 — *inferred*: older snapshot), `regex.json` 859 lines | 10 strip suffixes, 6 generated suffixes, all original |

## 2. Architecture maps

### 2.1 riti (Rust IME library)

Modules (`src/`): `lib.rs` re-exports; `config.rs` (Config +
per-method defaults + user/db dir resolution); `context.rs`
(`RitiContext`, `trait Method` at `context.rs:86`, factory
`impl dyn Method::new` at `:102-…`: phonetic if `is_phonetic()`,
else khipro if `is_khipro()`, else fixed); `ffi.rs` (C ABI);
`keycodes.rs` (316 virtual-key constants, shift variants);
`suggestion.rs` (`Suggestion::{Full,Single}`, `Rank` enum);
`data.rs` (suffix/autocorrect/emoji maps, `include_bytes!`);
`utility.rs` (`SplittedString`, smart quoter, char-class traits);
three methods: `phonetic/{method,suggestion}.rs`,
`fixed/{method,layout,chars}.rs`, `khipro/{method,classic}.rs`.

```
shell (IBus/TSF/C)
  | ffi.rs: keycode+modifier+selection  ->  Suggestion{preedit candidates}
  v
RitiContext (context.rs) -- owns Config + Data + RefCell<Box<dyn Method>>
  +-- PhoneticMethod (phonetic/method.rs)   buffer:String, selections:HashMap, prev_selection
  |     +-- PhoneticSuggestion (phonetic/suggestion.rs)
  |           okkhor::Parser (phonetic), upodesh::Suggest (dictionary),
  |           HashMap cache word->Vec<Rank>, user_autocorrect
  +-- FixedMethod (fixed/method.rs)         buffer, typed, suggestions, PendingKar state
  |     +-- Layout (fixed/layout.rs)        parsed JSON key map, get_char_for_key(key,mod,numpad)
  +-- KhiproMethod (khipro/method.rs)       deterministic, lonely suggestion only
        +-- classic::Engine (khipro/classic.rs: const MAPS/STATES tables, m17n_im engine)
Data (data.rs): suffix.json + autocorrect.json (embedded) + emojicon crates
Config (config.rs): layout path-or-"avro_phonetic"/"khipro", database_dir,
  user_dir (autocorrect.json + phonetic-candidate-selection.json),
  booleans: phonetic/fixed suggestion, include-english, ansi, smart-quote,
  shift-space-english, fixed_* automations (vowel, chandra, kar, old-reph,
  numpad, kar-order)
```

Data flow (phonetic): keycode→char (`keycode_to_char`) appended to
buffer → `create_suggestion`: if suggestion on,
`PhoneticSuggestion::suggest` else `suggest_only_phonetic`
(`phonetic/method.rs:60-84`). `suggest` (`suggestion.rs:106`):
`SplittedString::split` peels leading/trailing meta chars
(`utility.rs:81`); preceding/trailing are phonetically converted
too; optional smart-quote rewrite (`utility.rs:157`); then
`suggestion_with_dict` (`:212`): autocorrect hit → `Rank::First`;
dictionary via `upodesh::Suggest::suggest(word)` ranked by
`edit_distance(phonetic_output, item)*10` (`suggestion.rs:186-190`);
results cached per word; `add_suffix_to_suggestions` (`:44`) splices
cached base with suffix-dict forms incl. junction fixes (য় inserted
between vowel-final base and kar-initial suffix `:63`; ৎ→ত; ং→ঙ);
emoji by emoticon/name/Bengali-name interleaved by rank; phonetic
output appended as `Rank::Last(_,2)`; typed English as `Last(_,3)`
if enabled; sort by `Rank` Ord (First < Emoji/Other(by score) <
Last — dictionary always beats raw phonetic); `get_prev_selection`
(`:252`) finds the user's remembered candidate index.
`candidate_committed` (`method.rs:114`): if index ≠ previous
default, learns `selections[typed_word]=chosen` and persists JSON to
user dir (`:121-128`); clears buffer. Backspace: pop char, or
Ctrl = clear whole word + end session (`:158`). Selection preserved
across punctuation keypresses (method.rs test at `:207-…`).

Fixed method: keycode+modifier → layout string (`fixed/layout.rs`
`get_char_for_key`, key names like `Key_ParenRight_Shift` decoded
from JSON), then `process_key_value` (`fixed/method.rs:237`) mutates
a Bangla buffer with pending-kar/reph state machine (auto-vowel,
auto-chandra, traditional-kar ZWNJ joins, old-style reph insertion
`:471`, zo-fola ZWJ rules, double-hasanta→hasanta+ZWNJ). Dictionary
suggestions over the composed Bangla word via `upodesh` fixed
suggest, truncated to 9 (8 + typed-English slot) (`:201-205`).

Khipro: shift-free deterministic transliteration; buffer converted
by a table-driven finite-state engine (const MAPS/STATES in
`classic.rs`, ~4.4k lines of tables); always a lonely suggestion.

ANSI/Bijoy: every `Suggestion` carries `ansi: bool`; at the shell
boundary `get_pre_edit_text` converts Unicode→Bijoy via
`poriborton::bijoy2000::unicode_to_bijoy` (`suggestion.rs:135,137`).

Complexity: per keystroke O(word) buffer append + cached dictionary
lookup; cache makes repeated prefixes O(1)-ish; edit-distance
ranking per dictionary hit set. *Read* from method code; exact
upodesh/okkhor internals are external crates not in-tree — *not
verified* (honest limit).

### 2.2 Avro Keyboard (Delphi/Windows IME)

Modules (`Keyboard and Spell checker/`): `Forms/` (VCL: top bar,
preview window `ufrmPrevW`, options, autocorrect editor, layout
viewer, mouse keyboard); `Classes/` (engines:
`clsE2BCharBased` char-based phonetic engine 1,569 lines,
`clsEnglishToBangla` 1,457, `clsGenericLayoutModern/Old` fixed
layouts, `clsLayout` mode facade 292, `clsAvroPhonetic` thin wrapper
105, `clsPhoneticRegExBuilder` typed-word→regex 880,
`clsAbbreviation` all-caps letter-name spelling 98,
`clsE2BCharBased` candidate/selection persistence);
`Units/` (hook, layout loader, DB, regex search, autocorrect,
similarity sort, Levenshtein, settings via registry/XML);
`SpellChecker/` (separate app: hash-table dictionary, custom +
ignore dictionaries, phonetic-regex builder copy, edit-distance
search, reverse phonetic `clsReversePhonetic` 315);
plus sibling apps: Layout Editor, Skin Designer, Unicode→ASCII
converter.

```
Windows low-level hook (KeyboardHook.pas) -- blocks/rewrites keys, SendInput injects Bangla
  v
TLayout facade (clsLayout.pas) -- mode: phonetic | fixed; ProcessVKeyDown/UP
  +-- TAvroPhonetic -> TE2BCharBased (clsE2BCharBased.pas)
  |     buffer EnglishT; ParseAndSend (1143): char-parse Text1 (autocorrect-aware)
  |     vs Text2 (pure); modes ONLYCHAR(exact reader) / CHAR / DICT first-item policy
  |     candidates: PhoneticCache[length] reuse -> SearchPhonetic(regex over DB buckets)
  |       -> AddSuffix (suffix dict + য/ৎ/ং junctions, :125-162) -> SimilarSort (similarity
  |       to phonetic Text2) -> Abbreviation.CheckConvert (all-caps letter names, :1200)
  |       -> PadResults (meta pad) ; EnglishT appended last (:1231)
  |     selection: CandidateDict persisted (Load :452 / Save :1519 / Update :1562),
  |       applied via SelectItem (:1234)
  +-- TGenericLayoutModern/Old (clsGenericLayout*.pas) -- dead-key/kar/reph stateful
        typing: InsertKar, InsertReph, LastChar step backspace, ParseAndSendNow immediate
Data: uDBase SQLite Database.db3 bucketed by first phonetic chunks
  (W_Hash_A/AA/I/II/U/UU/RRI/E/OI/O/OU/B/BH/C/CH/D/Dd/... :387ff), each bucket
  TStringList + TDictionary<string,Boolean>; Suffix_Spell sorted list (:162-187)
  uAutoCorrect: autodict.dct "typed<space>produced" lines (uAutoCorrect.pas:61ff)
SpellChecker app: HashTable WordPresent_Basic + suffix-strip recognition
  (SpellChecker/HashTable.pas), EditDistance search (uSpellEditDistanceSearch),
  phonetic-regex suggestions (clsSpellPhoneticSuggestionBuilder Search/AddSuffix/
  BuildSuggestion), custom/ignore dict persistence (uCustomDictionary)
```

Data flow: hook captures key → modifiers classified (logical/true
shift, AltGr, Ctrl — `KeyboardFunctions.pas`) → engine appends to
English buffer, recomputes preview list, decides selected index
(autocorrect Text1 vs dictionary first vs learned CandidateDict) →
space/enter/candidate-pick commits by erasing the typed Latin
(backspace injection) and sending Bangla. Fixed layouts send
immediately per key (*inferred* from `ParseAndSendNow` +
`MyProcessVKeyDown` structure; form bodies only skimmed).

Layout files: `.avrolayout` v5 XML — `<AvroKeyboardVersion>5</…>`,
`<LayoutName><![CDATA[…]]]>`, and per-key elements
`Key_<KEY>_{Normal,Shift,AltGr,ShiftAltGr}` for A-Z, 0-9, COMMA,
PERIOD, MINUS, PLUS, OEM1..7 (`; / \` [ \\ ] '`), Num0-9/NumAdd/…;
`Units/KeyboardLayoutLoader.pas` `GetCharForKey(vk, logicalShift,
trueShift, altGr)` builds `Key_<name>_<layer>` names (read: function
signature + name construction). Factual tag inventory counted from
`assets/keyboard-layouts/Probhat.avrolayout` this run.

### 2.3 OpenBangla Keyboard (GPL-3.0 — architecture only)

```
Qt frontend (src/frontend/)                engines (src/engine/)
  Settings (shared/Settings.cpp)             ibus/main.cpp: IBusEngine callbacks
  Layout.cpp: *.json discovery                  -> riti_get_suggestion_for_key(ctx,key,mod) (:254)
  LayoutConverter.cpp: convertAvroLayout (:309)      -> lonely: commit direct (:38-43)
    Avro v5 XML -> OBK JSON v2 via keyConversionMap   -> full: auxiliary text (:55),
    (:30ff; OEM1..7 -> Semicolon/Slash/BackQuote/      lookup table (:57-65), prev-selection (:65)
     OpenBracket/BackSlash/CloseBracket/Quote :360-373) backspace -> riti_context_backspace_event (:129)
  AvroPhonetic.cpp (legacy MPL pattern parser,        candidate pick -> riti_context_candidate_committed (:99,286)
    regex.json data-driven; superseded by riti)     windows/: TSF-side keycode map header
  AutoCorrectDialog, TopBar, LayoutViewer, updater (3rdParty)
data/: avrophonetic.json, 5 fixed-layout JSONs, dictionary/suffix/
  autocorrect/regex JSON, ibus component XML
```

OBK is a shell around riti: all engine intelligence (phonetic,
fixed, khipro successor) lives in riti; OBK adds settings UI, layout
file management/conversion (Avro→JSON with zstd+base91-compressed
preview images), autostart/updater, iBus/Windows glue. Settings
surface (`shared/Settings.h`): top-bar/layout-viewer positions,
layout name/path, fixed automations (auto-vowel, auto-chandra pos,
traditional kar, numpad, old reph), candidate window orientation,
show-phonetic-in-candidate-window, include-English, update check,
previous-user-data retention.

### 2.4 Okhor v0.2.0 (subject)

```
src/scheme/okhor.blood        first-byte phonetic tokenizer + state machine; word autocorrect
src/lexicon/lexicon.blood   184 roots/142 autocorrect, generated sorted indexes (WORD_SORTED,
                       AUTO_SORTED, WORD_REV/WORD_REV_SORTED, WORD_WEIGHT tiers,
                       CP-length tables), candidates() score bands, spell_suggestions
src/layouts/layouts.blood      5 fixed layouts as 47-key × 4-layer const tables; convert_keys*
src/scheme/automation.blood   post-hoc codepoint passes: reph→kar-join→vowel-form→chandra
src/scheme/reverse.blood      Bangla→Latin reverse phonetic (feeds WORD_REV)
src/session/session.blood      incremental Session{input, layout}; composition recomputed per key;
                       candidates(commit-time only via spell/transliterate); grapheme helpers
```
Pure functions, no globals, `caps: []`. Benchmarked 2.3–6× faster than
v0.1.1 (`docs/ARCHITECTURE.md`).

## 3. Feature matrix

Legend for Okhor column: **equal** ≈ parity, **better** ≥, **worse** <
but present, **missing**. Evidence in §4 for gap rows.

| Feature | riti | Avro | OBK | Okhor v0.2.0 |
|---|---|---|---|---|
| Avro Phonetic transliteration | ✓ (okkhor parser) | ✓ (char-based + parser) | ✓ via riti | **equal** (documented scheme, first-byte dispatch; 124-case golden lock) |
| Deterministic shift-free phonetic (Khipro) | ✓ (`khipro/`) | — | ✓ via riti | **missing** (roadmap) |
| Fixed layouts (Probhat/National/Munir/AvroEasy/Bornona) | ✓ JSON files | ✓ .avrolayout v5 | ✓ JSON + converter | **equal** (same 5, factual legends, 4 layers) |
| Custom layout files (user-imported) | ✓ JSON v2 path in Config | ✓ .avrolayout v5 loader | ✓ JSON discovery | **missing** → v0.3.0 (#6) |
| Layout editor | — (shell-side) | ✓ separate app | ✓ viewer + converter | **missing** (setter API in v0.3.0) |
| Dictionary suggestions | ✓ 159k words, edit-ranked | ✓ SQLite buckets, regex search | ✓ via riti | **worse** (184 roots; prefix+near-miss+generated forms) |
| Candidate ranking | First(autocorr) < dict(edit-dist) < phonetic < English | SimilarSort to phonetic base; dict-first or char-first by mode | via riti | **worse** (fixed bands; transliterate 90000 always above dict-prefix 70000+; probed §4.5) |
| Autocorrect (typed→Bangla map) | ✓ 5,314 + user file hot-reload | ✓ autodict.dct | ✓ via riti + editor dialog | **worse** (142 built-in + user rules struct; no export/import, no file persistence) |
| User candidate-selection learning | ✓ JSON persisted, suffix-aware recall | ✓ CandidateDict persisted | ✓ via riti | **missing** → v0.3.0 (#1) |
| User dictionary words (spellcheck) | — (autocorrect+selections only) | ✓ custom/ignore dicts (spell app) | — | **missing** → v0.3.0 (#1) |
| Suffix morphology in suggestions | ✓ 737-entry dict + য/ৎ/ং junctions | ✓ suffix dict + same junctions | ✓ via riti | **worse** (6 generated suffixes, no junctions; probed §4.2–4.3) |
| Spellcheck | — (dict suggest doubles) | ✓ dedicated app: hash+suffix recognise, edit-dist + phonetic-regex suggest | — | **worse** (184 roots, edit-dist ≤2 only; autocorrect-only words unrecognised, probed §4.4) |
| Preview/composition (preedit) | ✓ typed+auxiliary+preedit texts | ✓ preview window list | ✓ candidate window | **equal-ish** (session_composition + session_candidates; no auxiliary/prev-selection → §4.6) |
| Incremental session | ✓ Method trait: get_suggestion(key,mod,selection), commit-by-index, ctrl-backspace | ✓ buffer + backspace injection steps | ✓ IBus glue | **worse** (feed/backspace/commit-all only; no select-by-index, no modifiers, no word-backspace → §4.6) |
| Grapheme-safe backspace | ✓ buffer pop per typed char (latn) | ✓ step-wise | ✓ via riti | **equal** (cluster-aware on raw input; conjuncts never split) |
| Fixed-layout typing automation | ✓ in-buffer state machine (vowel/chandra/kar/reph/numpad/kar-order) | ✓ GenericLayout stateful insert + dead keys | ✓ settings toggles | **worse** (post-hoc passes; no pending-kar/reph state, no toggles; probed §4.7) |
| Smart quotes | ✓ (`smart_quoter`) | ✓ escaped-pad results | ✓ via riti | **missing** (quotes pass through) |
| Meta-char (punct) splitting for candidates | ✓ SplittedString wrap + selection preserve | ✓ CutText/PadResults | ✓ via riti | **missing** in candidates (probed §4.8); transliterate handles separators |
| Include-English candidate | ✓ config, last rank; shift-space commit-English | ✓ EnglishT always last (:1231) | ✓ setting | **missing** (no Latin candidate; roadmap) |
| Emoji/emoticon candidates | ✓ emojicon by emoticon/EN/BN name | — | via riti | **missing** (low priority) |
| All-caps letter-name spelling | — (okkhor case = phonemes) | ✓ CheckConvert extra candidate | — | **missing** → v0.3.0 (#5) |
| ANSI/Bijoy output | ✓ poriborton at boundary | ✓ separate converter app | ✓ via riti flag | **missing** (deferred §6 — table accuracy unverifiable clean-room) |
| Reverse conversion (Bangla→Latin) | — (okkhor is forward only, *read*) | ✓ in spellchecker | ✓ dhoni (frontend) | **equal** (bangla_to_phonetic + round-trip tests) |
| Digits / danda / taka / signs | ✓ scheme | ✓ scheme | ✓ | **equal** (incl. 10:30 colon guard) |
| OS shell (IBus/TSF/hook) | C ABI for shells | ✓ Windows hook app | ✓ IBus + Windows | **missing** by design (library; shells are roadmap downstream packages) |
| Speed | cached dict; bench fns in-tree | cache by length | via riti | **better** measured vs own v0.1.1; absolute vs riti unverified (different runtime) |

## 4. Okhor mistakes/gaps (ranked, probed on v0.2.0)

Probe method: temporary Blood tests asserting a placeholder, failure
output showing actual values (then deleted). Target side: *read*
citations above; runtime behaviour of targets *inferred* from code +
their in-tree tests, never executed.

### G1 — No user learning at all (missing; highest user impact)
riti persists per-word candidate choices and re-selects them
(`method.rs:114-128`, recall `suggestion.rs:252`); Avro persists
`CandidateDict` and selects it (`clsE2BCharBased.pas:50,452,1234,1562`).
Okhor has no learn API: `candidates()` is a pure function of the
built-in tables (`dictionary.blood:525`), `session_commit` always
takes the composition (`session.blood:188`), and user words are
consulted nowhere except whole-word `Autocorrect` pairs in
`transliterate_with`. Example: user picks ভালোবাসা for "bhalo-basha"
variant "valobasha" repeatedly — Okhor re-derives the ranking from
static weights every time; riti/Avro remember. → v0.3.0 UserDict.

### G2 — Compound stem+suffix transliteration is wrong (correctness)
Probed: `transliterate("manushgulo")` → `মানুশ্গুলো` (শ্‌গ conjunct)
and `candidates("manushgulo")[0]` the same — the intended
মানুষগুলো never appears because whole-word autocorrect misses and
the raw scheme conjuncts শ+g. riti/Avro compose dictionary base +
suffix (`add_suffix_to_suggestions`, `AddSuffix`) and rank it above
the phonetic string. Also `transliterate("shober")` → `শবের`
(wrong letter; autocorrect stem "shob"→সব + এর = সবের intended).
→ v0.3.0 compound fallback in convert_word + compound candidate band.

### G3 — Suffix junctions missing: য়-insertion, ৎ→ত, ং→ঙ (correctness)
riti (`suggestion.rs:63` and neighbours) and Avro
(`clsE2BCharBased.pas:149-160`) insert য় between a vowel-final base
and a kar-initial suffix, and rewrite final ৎ/ং before suffixes.
Okhor generation concatenates raw (`dictionary.blood:586-587`) and
recognition strips raw (`:404-410`). Probed:
`is_in_dictionary("মায়ের")` → `false` (valid word; strip ের→মায়→
not a root), while `is_in_dictionary("মানুষের")` → `true`.
→ v0.3.0 `join_suffix` + stem variants in recognition.

### G4 — Autocorrect-only words are not dictionary roots (correctness)
Probed: `is_in_dictionary("সবের")` → `false`. সব exists only as an
autocorrect *value* (`shob`→সব), and recognition consults only the
184 WORDS roots (`dict_exact`, `dictionary.blood:396`). Spellcheck
therefore flags legitimate words built on autocorrect vocabulary.
→ v0.3.0 recognise autocorrect values as roots (sorted value index).

### G5 — Candidate ranking: phonetic output always beats dictionary
Probed: `suggest("dhonno")` → `[ধন্ন, ধন্যবাদ]` — the raw
transliteration outranks the dictionary word the user almost
certainly means mid-typing. riti ranks dictionary items (Other)
strictly above the phonetic Last item by construction
(`Rank` Ord, `suggestion.rs:229-253`); Avro's DICT mode selects the
dictionary first item. Okhor's documented bands (90000 transliterate
> 70000+ dict-prefix) invert this. **Disposition: keep bands in
0.3.0** (they are published API, `dictionary.blood:513-524`, and
locked by tests incl. `candidates("bhalo")[0].1 == 90000`); the
learned-word band in v0.3.0 sits above transliteration, which fixes
the repeated-choice case. Global reorder is a breaking-change
decision for a future major.

### G6 — Session cannot select a candidate, take modifiers, or delete a word
riti's Method trait (`context.rs:86`) takes `(key, modifier,
selection)` and `candidate_committed(index)` ends/commits that
candidate; Ctrl+Backspace deletes the word. Okhor `Session`
(`session.blood:96-197`) offers feed (chars encode shift implicitly),
plain backspace, commit-all, reset. A shell cannot commit candidate
#2, feed an AltGr layer, or word-delete without aborting the session.
→ v0.3.0 `session_commit_candidate[_with]`, `session_backspace_word`,
`session_feed_altgr` for fixed layouts, `session_commit_learn`.

### G7 — Fixed-layout automation edge cases absent (post-hoc vs stateful)
riti's in-buffer machine forms a vowel from a lone kar and from
hasanta+kar, and turns double-hasanta into hasanta+ZWNJ
(`fixed/method.rs` tests `test_features:803`, `test_old_kar_order:939`
— behavioural facts read this run). Probed Okhor:
`form_vowels("া")` → `া` (riti: আ), `form_vowels("্ু")` → `্ু`
(riti: উ), `normalize_typing("্্")` → `্্` (riti: ্‌),
`convert_keys_normalized("probhat","a")` → `া`. Okhor passes only
handle অ+kar and mid-text rejoins. → v0.3.0 leading-kar/hasanta-kar
vowel forming at word starts + double-hasanta rule.
Adjacent quirk (kept, documented): Munir Optima shift-E legend is a
legacy-font private-use glyph U+F0B4 in both Avro's `.avrolayout`
and OBK's JSON (verified by reading those files' Key_E_Shift
entries this run); Okhor reproduces it faithfully. Changing it
would invent a mapping — left byte-identical, flagged here.

### G8 — Punctuation-unaware candidates
Probed: `suggest("ami,")` → `[আমি,, আমি, আমার]` — the comma sticks
to the transliteration band while near-misses drop it. riti splits
leading/trailing meta chars, converts them, wraps every candidate,
and preserves the user's selection across the punctuation keypress
(`utility.rs:81`, `phonetic/method.rs` preserve test). Avro does
CutText/PadResults equivalents. → v0.3.0 meta-split wrapper in
`candidates()` (scores of the core preserved; wrap via
`transliterate` of the meta pieces so `.`→। etc. stays consistent).

### G9 — Case handling: all-caps words miss autocorrect
Probed: `transliterate("FACEBOOK")` → `ফাচেবোওক`,
`transliterate("AMRA")` → `আম্ড়া`. Okhor only tries first-letter
lowering (`lower_first`, `okhor.blood:494`). Avro additionally
offers all-caps letter-name spellings as a candidate
(`clsAbbreviation.CheckConvert`, appended at `clsE2BCharBased.pas:1200`);
probed Okhor `candidates("USA")` → `[(ঊশা, 90000)]` only.
→ v0.3.0 all-lowercase autocorrect/userdict lookup (raw scheme
fallback unchanged, so phonetic capitals like `Taka`→টাকা are safe)
+ letter-name candidate band.

### G10 — No layout-file import / custom layouts
riti accepts arbitrary JSON layout paths (`config.rs:53-64`);
Avro loads `.avrolayout`; OBK converts Avro→JSON. Okhor hardcodes
five layouts with no way to load a user's file (roadmap item since
0.1.x). → v0.3.0 original Avro-v5-format parser (tag-name spec
level) producing an editable `CustomLayout` + converters + session
mode. No layout *values* from targets are embedded; tests use an
invented fixture.

### G11 — Dictionary scale (known, structural)
159k words (riti/OBK) and SQLite buckets (Avro) vs 184 roots.
Exact-word candidates for common loans miss: probed
`transliterate("coffee")` → `চফ্ফী` (কফি reachable only via
near-miss rev "kophi" at distance >2). Clean-room constraint
forbids copying GPL dictionary data; a permissively-licensed corpus
is a sourcing task, not a coding task (roadmap). v0.3.0 mitigates
via UserDict (users teach the missing words) — it does not fake corpus.

Non-gaps verified equal/better: phonetic scheme incl. escapes,
conjuncts, reph, য/ব-ফলা, signs, digits, colon-time guard;
grapheme-cluster backspace; reverse conversion; five factual
layout legends; indexed-lookup complexity (binary search vs Avro
per-bucket hash sets — comparable); speed on its own bench suite.

## 5. Research grounding → what each suggests next (ideas only)

- **Hellsten et al. 2017 (WFST transliteration, Google):** typing as
  weighted transduction; candidate score = path weight. Okhor's
  banded scores are a degenerate WFST. Next: treat UserDict counts
  as learned weights (done in 0.3.0 as additive bands); a true
  weighted transducer would unify transliterate/candidates/spellcheck
  scoring and allow length-normalised ranking (G5) — major-version work.
- **BRAC FSA spell-checker (Abdullah/Islam/Khan):** finite-state
  dictionary + string-pattern similarity. Okhor's sorted-index +
  bounded edit distance is the array analogue. Next: pattern classes
  (conjunct-aware edits: hasanta insert/delete cost < substitution)
  instead of flat Levenshtein — would fix cluster misspellings that
  flat distance under/over-weights.
- **Sarker et al. 2020 (Trie + n-gram completion):** prefix retrieval
  + context model. Okhor has prefix ranges; next step is *context*:
  bigram boost from the previous committed word (session already
  knows committed text — a future `Session` can carry last-word
  context into candidate weights). UserDict is the per-user prior.
- **Majumder 2025 (rule-based transliteration + suggestion):**
  whole-dictionary edit distance does not scale; index candidate
  generation. Validates the prefix-bucket design; next: generate
  near-misses from the sorted index neighbourhood (prefix ± edit)
  rather than scanning all roots, enabling a 10–50× larger
  permissive dictionary later without linear scans.

## 6. Improvement plan

### v0.3.0 (this run, clean-room, additive, backward compatible)
1. **UserDict learning API** (`src/lexicon/userdict.blood`): learn/count/
   forget/entries, text export/import (TSV lines), `candidates_with`/
   `suggest_with` (learned exact > all built-ins; learned prefix band),
   `transliterate_user`, `is_in_dictionary_with`,
   `spell_suggestions_with`; session commit-by-candidate with optional
   learning. Empty dict ⇒ byte-identical legacy behaviour.
2. **Suffix junctions + compound words**: `join_suffix` (য়/ৎ/ং rules),
   recognition stem variants + `এর` strip, autocorrect values as
   roots, stem+suffix fallback in `transliterate` and a compound
   candidate band above transliteration. Fixes G2–G4.
3. **Meta-aware candidates** (G8) and **case handling** (G9:
   all-lowercase lookup + all-caps letter-name candidate).
4. **Fixed-automation word-start vowel forming** + double-hasanta (G7).
5. **Avro v5 layout import** (`src/layouts/layoutfile.blood`): original
   parser → `CustomLayout` (188 cells), `convert_keys_custom*`,
   session custom mode, AltGr feeding (G6/G10).
6. **Autocorrect export/import** for user rules (text lines),
   `autocorrect_user_entries` accessor (closes the edit/persist loop
   Avro's autodict editor provides).

Golden-corpus policy: the 124-case v0.1.1 lock must stay
byte-identical; any flip is listed explicitly in CHANGELOG with the
input. (Expected flips: none in the golden set — all planned changes
are on currently-missing/wrong paths probed in §4; verified by test run.)

### Roadmap beyond 0.3.0
- Downstream app shells: IBus (Linux), TSF (Windows), CLI — separate
  packages declaring caps, calling this engine (OBK is the reference
  shape: `engine_process_key_event_cb` → riti FFI).
- Bijoy/ANSI conversion: needs a verifiable factual mapping source
  that is not a copied data table; until provenance is clean, defer
  rather than ship a guessed encoding (riti delegates to poriborton).
- Large permissive dictionary (MIT/CC0 sourcing + provenance in
  NOTICE) with index-neighbourhood candidate generation (§5).
- Ranking overhaul (WFST-style unified weights) as a major version;
  smart quotes; include-English candidate; emoji-by-name (original
  small table); Khipro-style deterministic mode.

## 7. Honest limits of this analysis

- Targets were read, never run (per clean-room rules). Avro runtime
  behaviour (hook blocking, candidate window selection policy) is
  *inferred* from `ParseAndSend` structure and identifiers, not
  observed. riti's phonetic/dictionary quality depends on external
  crates (okkhor, upodesh) whose code is not in-tree; claims stop at
  the riti boundary (*read*), crate internals unexamined.
- `.dfm` form files and `Internal_Layout.res` binaries were inventoried,
  not read.
- Size/word counts are from `find`/JSON parsing this run (reproducible);
  Avro's SQLite `Database.db3` is not present in the clone (only its
  loader), so Avro dictionary word count is unverified.
- Okhor-side claims in §4 are *probed* (executed on v0.2.0 via
  temporary tests, since removed); target-side expectations are
  *inferred* from code/tests unless marked read.


## Addendum (2027-01-01, v0.5.1 quality pass)

Re-audit after the Arch/KDE capital-typing bug report
("Amar nam Mohammad Shihab Hossain" committed garbage).
G9 (case handling) is now closed in the engine: sentence-case
and all-caps variants resolve through exact-match tables
(autocorrect + common-spelling fixes + reverse indexes for
all-caps), gated by `case_pattern` so mixed-case phonetic
capitals (kI, Igol, Taka) keep their scheme meaning; the
v0.1.1 golden lock is byte-identical. Candidate ranking for
names (mohammad/shihab/hossain) is top-1 in any case pattern.
A 786-case golden corpus (`tests/golden_corpus_tests.blood`)
locks the behaviour; on a 1,384-case probe the
commit-or-top1 accuracy went 83.5% -> 94.3% (all-caps
33.7% -> 91.7%).

Still missing vs riti/Avro/OBK (unchanged, tracked as issues
in ~/okhor-work/QUALITY-REPORT.md): G5 global ranking reorder
(dictionary above raw phonetic as default — a major-version
decision), smart quotes, include-English candidate, emoji
candidates, Khipro mode, Bijoy boundary conversion in shells,
Munir-Optima shift-E legacy private-use glyph U+F0B4 (kept
byte-identical to the factual layout legend; tofu in fonts
without the legacy glyph), context/bigram candidate boost,
conjunct-aware edit distance, and OS shells beyond the
app packages (IBus engine ships in okhor-app, not here).
