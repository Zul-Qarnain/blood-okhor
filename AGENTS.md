# Okhor — agent/contributor quick rules

Pure-Blood Bangla IME engine (`caps: []`, namespace
`okhor`, published 0.5.1). Clean-room: never copy code or
dictionary data from Avro Keyboard (MPL-2.0) or OpenBangla
Keyboard (GPL-3.0); see `NOTICE`. Full picture:
`docs/ARCHITECTURE.md`.

## Verify (Blood 0.0.27 full toolchain install)

```
B="$HOME/.blood/toolchains/v0.0.27/blood"
$B check        # must pass
$B lint         # must report 0 findings
$B test         # 57/57, exact Unicode
$B run okhor.examples.demo
$B run okhor.examples.probe
$B bench benches/okhor_bench_tests.blood --save v050-pre
$B bench benches/okhor_bench_tests.blood --compare      v050-pre
python3 tools/generate_dictionary.py && git diff --exit-code -- src/data data
```

## Layout (one-way layers, all `namespace okhor`)

`session/` > `scheme/` + `layouts/` + `ranker/` +
`bijoy/` > `lexicon/` > `data/` (generated only).
Tests split per layer under `tests/` (titles are the
golden lock — don't rename). Benches:
`benches/okhor_bench_tests.blood`.

## Rules that bite

- `src/data/` is generator-owned
  (`tools/generate_dictionary.py`, `tools/generate_bijoy.py`).
  Never edit by hand; regen must be byte-idempotent.
- Helpers are `priv fn`; only the documented API is
  `pub`. Handle structs keep `priv` fields. New public
  API must be exercised by `examples/demo.blood`
  (`unwired_export` lint).
- Do not add `src:` to `package.blood` — Blood 0.0.27
  then refuses `blood bench benches/...` (verified).
- `caps: []` stays. No `dbg` in `examples/` (banned in
  external deps); demo/probe assert silently by design.
- Behaviour changes need a golden A/B + bench compare
  and a CHANGELOG entry listing every output change.
- Contributions welcome: fork the repo, use your own git
  identity, and open a pull request. AI agents are welcome
  too — follow the verify steps above before opening a PR.

## Version touchpoints (bump together)

`package.blood`, `okhor.version()` in
`src/scheme/okhor.blood`, `tests/` version assert,
README (status/install/API), `SKILL.md`, CHANGELOG,
`docs/ARCHITECTURE.md` + `docs/ROADMAP.md` headers,
generator header templates in `tools/`.
