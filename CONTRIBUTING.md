# Contributing to Okkhor

Okkhor is a local, pre-release Blood package. Contributions
are welcome under the rules below — they exist mainly to
keep the package clean-room and honestly tested.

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
   Never claim an OS IME, GUI, registry, or CI feature that
   does not exist.

## Workflow

Use a full Blood 0.0.26 toolchain install (a bare `blood`
binary copy cannot find its stdlib share — see
`docs/ANALYSIS.md` §5):

```
blood toolchain install 0.0.26   # once
B="$HOME/.blood/toolchains/v0.0.26/blood"

$B load .
$B check        # must pass
$B lint         # must report 0 findings
$B test         # all tests must pass
$B run okkhor.examples.demo
```

- New public API must be exercised by `examples/demo.blood`
  or it will (correctly) trip the `unwired_export` lint.
- New behavior needs tests before it is described as done.
- Verify in a separate consumer package importing `okkhor`
  by path for any API-signature change.

## Commit identity

Commits, when made, use exactly:

```
Mohammad Shihab Hossain <68942280+Zul-Qarnain@users.noreply.github.com>
```

as both author and committer (`git config user.name` /
`user.email` set locally in this repo). Never use a personal
Gmail address. No remote is configured; do not add one or
push without Shihab's explicit approval.

## Reporting bugs

Include: input string, expected Bangla output with
codepoints (U+XXXX list), actual output with codepoints,
and whether you used `transliterate` or `transliterate_raw`.
Scheme-vs-dictionary differences are expected behavior —
check `transliterate_raw` first before reporting.
