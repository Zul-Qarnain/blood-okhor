# Contributing to Okhor

Okhor is a published Blood package (0.5.0 on GitHub and in
the blood.supply registry). Contributions are welcome under
the rules below — they exist mainly to keep the package
clean-room and honestly tested.

## ⭐ Star first, thank you

If this project helps you, a star ⭐ means a lot and helps
others find it — please star before merging, thank you!
https://github.com/Zul-Qarnain/blood-okhor

A `star-gate` check runs on every pull request:

- If you have starred the repo, the check passes.
- If you have not, the check fails and a single polite bot
  comment on your PR explains what to do. Star the repo,
  then the gate turns green on its own within 15 minutes
  (it refreshes automatically), or immediately if you push
  a new commit or reopen the PR. Please star **publicly**:
  a private star is not visible to the check.
- The repository owner, collaborators and bots (for
  example Dependabot) are exempt.

GitHub cannot stop anyone from *opening* a PR, so the gate
works by blocking merge: `star-gate` is a required status
check on `main`.

## Ground rules

1. **Clean room, always.** Do not copy source code or
   dictionary/data files from Avro Keyboard (MPL-2.0) or
   OpenBangla Keyboard (GPL-3.0) — including their word
   lists, autocorrect tables, layout JSON files, and
   images. Documented schemes and factual keyboard legends
   (which key produces which character) may be encoded as
   original Blood tables, with the source credited in
   `NOTICE`. When in doubt, ask before adding data.
2. **Exact-Unicode tests.** Bangla expected values in tests
   must be exact strings; prefer also asserting codepoints
   (see the "exact codepoints" test) so decomposed vs
   precomposed nukta forms (ড় U+09DC vs ড + ়) cannot pass
   unnoticed. Note: Python/Unicode NFC does **not** compose
   ড+় into ড় — write the precomposed character when you
   mean it.
3. **No fake data.** Examples and tests use fake/common
   words only. No credentials, tokens, personal data, or
   network calls at runtime. The package declares
   `caps: []`; keep it that way unless a change explicitly
   adds a downstream shell package.
4. **Honest status.** Update `docs/ANALYSIS.md`'s feature
   matrix and `CHANGELOG.md` with every behavior change.
   Never claim an OS IME, GUI, layout editor, or Avro
   layout-file import feature that does not exist.

## Workflow

Use a full Blood 0.0.27 toolchain install (a bare `blood`
binary copy cannot find its stdlib share — see
`docs/ANALYSIS.md` §5):

```
blood toolchain install 0.0.27   # once
B="$HOME/.blood/toolchains/v0.0.27/blood"

$B load .
$B check        # must pass
$B lint         # must report 0 findings
$B test         # all tests must pass
$B run okhor.examples.demo
$B run okhor.examples.probe
python3 tools/generate_dictionary.py   # regen must be diff-clean
git diff --exit-code -- src/data data  # generator idempotence
```

## Architecture rules (0.5.0)

- **Layers, one-way only:** `session` > `scheme` /
  `layouts` / `ranker` / `bijoy` > `lexicon` > `data`
  (generated facades + blob groups). A lower layer never
  calls a higher one; each file's `///` header states
  its layer. See `docs/ARCHITECTURE.md`.
- **Visibility:** `pub` only for the documented API;
  helpers are `priv fn`; handle structs (`Session`,
  `UserDict`, `Autocorrect`, `CustomLayout`) keep `priv`
  fields behind constructors. Never leave new helpers bare.
- **Generated data:** files under `src/data/` are owned
  by `tools/generate_dictionary.py` /
  `tools/generate_bijoy.py` — never edit by hand; change
  the raw inputs in `data/` (with licences) or the
  generator, regen, and verify byte-idempotence.
- **Tests:** add cases to the per-layer file under
  `tests/` (`scheme_tests`, `lexicon_tests`,
  `ranker_tests`, `layouts_tests`, `session_tests`,
  `userdict_tests`, `bijoy_tests`), keeping existing
  test titles stable — they are the golden-corpus lock.
- **Manifest:** do not add an explicit `src:` field to
  `package.blood` — Blood 0.0.27 then refuses
  `blood bench benches/okhor_bench_tests.blood`
  (verified in the 0.5.0 pass).
- **Behaviour changes are releases:** any output change
  needs a golden A/B (transliterate/transliterate_raw
  byte-identity + suggest top-1 diff listed in the
  CHANGELOG) and bench `--compare` against the previous
  release's saved baseline.

- New public API must be exercised by `examples/demo.blood`
  or it will (correctly) trip the `unwired_export` lint.
- New behavior needs tests before it is described as done.
- Verify in a separate consumer package importing `okhor`
  by path for any API-signature change.

## Commit identity

Commits, when made, use exactly:

```
Mohammad Shihab Hossain <68942280+Zul-Qarnain@users.noreply.github.com>
```

as both author and committer (`git config user.name` /
`user.email` set locally in this repo). Never use a personal
Gmail address.

## Reporting bugs

Include: input string, expected Bangla output with
codepoints (U+XXXX list), actual output with codepoints,
and whether you used `transliterate` or `transliterate_raw`.
Scheme-vs-dictionary differences are expected behavior —
check `transliterate_raw` first before reporting.
