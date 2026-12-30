# Okhor — reference analysis

Clean-room analysis of the two reference projects, read as text
only. No code was built, run, imported, or copied from either
project (see `NOTICE`). This document records the architecture
and features Okhor is modelled on, and honestly maps each
feature to Okhor's current state.

## 1. Avro Keyboard (mugli/Avro-Keyboard)

- **Author/project:** Mehdi Hasan Khan / OmicronLab. MPL-2.0.
- **Platform:** Windows IME (Text Services Framework style
  integration; installs as a system input method).
- **Language:** Delphi (Object Pascal). Tested with Delphi 12
  Community Edition; `build-ce.bat` + `WholeProject.groupproj`.
- **Modules (from the repository layout):**
  - `Keyboard and Spell checker/` — the IME itself
    (.dpr/.dproj, `Classes`, `Forms`, `Units`, `Layout`,
    `Skin`, `SpellChecker` subfolders, `autodict.dct`
    auto-learn dictionary). Supports the Avro Phonetic scheme
    and user-supplied fixed layout files.
  - `Layout Editor/` — GUI to create/edit layout files
    (Avro layout file format, current version 5).
  - `Skin Designer/` — GUI to design keyboard skins.
  - `Unicode to ascii converter/` — Unicode <-> Bijoy/ANSI
    converter (`Unicode_to_Bijoy`).
  - `Formatter_Profile.config`, `ProjectDefines.inc` — build
    configuration (standard vs portable editions).
- **Features:** Avro Phonetic typing with dictionary-based
  autocorrect and suggestions, spell checking, fixed layouts
  from layout files, skinning, layout editing, Bijoy
  conversion.

## 2. OpenBangla Keyboard (OpenBangla/OpenBangla-Keyboard)

- **Organisation:** OpenBangla. GPL-3.0 (the keyboard
  application; sibling libraries carry their own licenses).
- **Platform:** GNU/Linux, IBus input method. Also has a
  `windows` engine directory upstream.
- **Language/stack:** C++ frontend (Qt widgets), CMake build,
  with a Rust IME engine library.
- **Modules (from `src/`):**
  - `src/engine/` — `ibus/` (IBus engine glue), `riti/`
    (the Rust IME library, MPL-2.0), `windows/`.
  - `src/frontend/` — Qt UI: `TopBar`, `LayoutViewer`,
    `SettingsDialog`, `AutoCorrectDialog`, `AboutDialog`,
    `AvroPhonetic`, `Layout`/`LayoutConverter` (imports Avro
    Keyboard layout files v5).
  - `src/shared/` — settings and filesystem helpers.
- **Data (`data/`):** `avrophonetic.json` (the phonetic
  scheme), five fixed layouts (`Probhat.json`,
  `National_Jatiya.json`, `Munir_Optima.json`,
  `Avro_Easy.json`, `Borno.json`), `dictionary.json`,
  `autocorrect.json`, `regex.json`, `suffix.json`. Okhor does
  **not** copy these data files; only the factual key legends
  of the layouts (standard published mappings) are encoded.
- **Features (per its README):** Top Bar, Layout Viewer,
  Avro Phonetic with 100% scheme compatibility, dictionary
  suggestions, autocorrect (including English spellings such
  as "facebook" -> ফেসবুক), user-editable autocorrect
  entries, preview window, typing automation (automatic vowel
  forming, old-style reph, traditional kar joining,
  chandrabindu fixing), five fixed layouts, Avro layout
  file v5 import.

Sibling OpenBangla projects noted for design reference:
`riti` (Rust IME library, MPL-2.0), `dhoni` (Bangla ->
phonetic, MIT), `poriborton` (Unicode <-> Bijoy, MIT),
`upodesh` (suggestions), `layout-editor` (MPL-2.0).

## 3. Absence check (2026-12-30)

No existing Blood package for Bangla/Avro input was found:

- `blood pkg search okhor|bangla|avro` (Blood toolchain
  0.0.26 registry): no matches for any term.
- GitHub repository search for `okhor`: 13 hits, all
  unrelated projects (news, streaming, profile repos).
- GitHub repository search for Bangla + Blood in
  name/description: hits are "blood donation" applications
  in Java/TypeScript/Dart, not the Blood programming
  language and not keyboards.

Okhor is therefore the first Blood package in this space,
as far as these public indexes showed on the date above.
blood.supply publication has **not** happened; see the
publish steps in the final report / `docs/ROADMAP.md`.

## 4. Feature matrix

| Feature | Avro | OpenBangla | Okhor 0.2.0 |
|---|---|---|---|
| Avro Phonetic typing | Have | Have | **Have** (scheme + documented extensions) |
| Independent vowels / kar forms | Have | Have | **Have** |
| Conjuncts, reph, phala (ya/w) | Have | Have | **Have** |
| Case sensitivity (T/t, D/d, N/n, S/sh) | Have | Have | **Have** |
| Backtick escape (`) | Have | Have | **Have** |
| Bangla digits, danda, taka sign | Have | Have | **Have** |
| Autocorrect (incl. facebook/download) | Have | Have | **Partial** (142-entry original table, not a large corpus) |
| User autocorrect entries | Have | Have | **Have** (`autocorrect_add` + `transliterate_with`) |
| Suggestions / preview candidates | Have | Have | **Partial** (ranked from the small embedded list, max 8) |
| Spell checking | Have | Have (via dictionary) | **Partial** (edit-distance over 184-word list) |
| Fixed layout Probhat | Have (layout file) | Have | **Have** (normal/shift/AltGr/shift+AltGr tables) |
| Fixed layout National (Jatiya) | Have (layout file) | Have | **Have** |
| Fixed layout Munir Optima | Have (layout file) | Have | **Have** |
| Fixed layout Avro Easy | Have (layout file) | Have | **Have** |
| Fixed layout Bornona | Have (layout file) | Have | **Have** (named "bornona") |
| Typing automation (vowel forming, kar joining, reph, chandrabindu) | Partial | Have | **Have** (tested pure functions) |
| Reverse phonetic Bangla -> Latin | (converter tool) | Have (dhoni) | **Have** (tested; dictionary words may not round-trip) |
| User layout files / layout editor | Have | Have (v5 import) | **Roadmap** (no layout-file parser yet) |
| Avro layout file v5 import | n/a (native) | Have | **Roadmap** |
| Dictionary size / auto-learn | Have (large + autodict) | Have (large) | **Roadmap** (184 words by design; see NOTICE) |
| Unicode <-> Bijoy/ANSI | Have | Have (poriborton) | **Roadmap** (no clean factual basic mapping claimed yet) |
| OS IME integration (Windows TSF / Linux IBus) | Have | Have | **Not possible in Blood yet** — Blood on this host has no IBus/TSF FFI surface wired for a keyboard IME; needs an HS/FFI shell (see ROADMAP) |
| GUI (Top Bar, Layout Viewer, Skin Designer) | Have | Have | **Not possible in Blood yet** on this host — no GUI toolkit dependency is declared; the pure-logic API is shaped so a shell can render it |
| Preview window under cursor | Have | Have | **Roadmap** (needs IME shell; `suggest()` is the model-level equivalent) |

## 5. Blood limits encountered

- The bare toolchain binary at `~/okhor-work/bin/blood`
  cannot find its stdlib/guide share directory; the working
  toolchain is the installed one at
  `~/.blood/toolchains/v0.0.27/blood`
  (`blood toolchain install 0.0.27`; 0.2.0 pins 0.0.27,
  upgraded from 0.0.26 after a full green check/lint/test
  on the new toolchain). All gates in this project were run
  with that binary.
- Package capability model: `caps: []` means the library
  cannot provide `std.sys.Host`/`std.sys.Env`/`std.sys.Stdio`
  for a stdout CLI. The example demo therefore builds its
  showcase as a string inside `main()` and asserts it
  (since 0.1.1; `dbg` is banned in external deps via
  `dbg_in_external`) instead of printing. A downstream CLI
  package that declares `.Stdio`/`.Env` caps can wrap the
  same API (see ROADMAP issue "CLI shell with caps").
- No IBus/TSF/OS-input FFI exists in the declared
  dependency set, so Okhor currently ships the complete
  input-method *logic* (phonetic engine, layouts,
  automation, dictionary) with no OS IME shell. This is
  documented as Roadmap, not silently omitted.
