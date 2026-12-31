#!/usr/bin/env python3
"""Regenerate Okhor's bundled dictionary data files (v0.5.0).

Original Python (stdlib only), written for the Okhor project.
Rebuilds, from the raw source lists in data/:

  src/data/dict_data.blood    Facade: index arrays + the
                          DICT_BLOBS / REV_BLOBS name tables.
                          The blob strings themselves live in
                          size-packed group files (dict_blob_NN,
                          rev_blob_NN) in the same directory.
                          Bangla word blobs (MIT upodesh words,
                          CC BY 4.0 Google lexicon words, and the
                          original Okhor roots; see NOTICE) plus a
                          reverse-phonetic index into the same words.
  src/data/weights_data.blood Facade for the per-bucket tier
                          digits derived from the CC BY-SA 4.0
                          bn_50k counts (weight_blob_NN groups).
                          FENCED: only this file's data is
                          CC BY-SA 4.0 (see its header + NOTICE).

Inputs (all committed under data/ with their license files):
  data/upodesh-words.txt   OpenBangla/upodesh words, MIT.
  data/google-lexicon.tsv  Google bn lexicon, CC BY 4.0.
  data/bn_50k.txt          hermitdave/FrequencyWords bn (2018,
                           OpenSubtitles), CC BY-SA 4.0.
The original 184 Okhor roots are read from the WORDS table in
src/lexicon/lexicon.blood (and their reverse spellings from WORD_REV,
as an assertion that the Python reverse port below still matches
src/scheme/reverse.blood exactly).

Processing: NFC, then compose nukta sequences (ড+় -> ড় etc.) so
words match the precomposed spelling Okhor already uses; drop
words with non-Bangla characters, no Bangla letter, or more
than 24 codepoints; union all sources and deduplicate.

Representation (see the blob accessors in src/lexicon/lexicon.blood):
words sorted by codepoint order, grouped into buckets by first
codepoint; each bucket is one newline-terminated blob joined by
"\\n", with a block-offset index every BLOCK words. The reverse
index groups "rev|NNNNNN" entries (rev = bangla_to_phonetic(word),
NNNNNN = zero-padded global word index) by first rev byte.

Usage: python3 tools/generate_dictionary.py [--data-dir data]
       [--src-dir src] [--limit N]
--limit caps the union by tier then word (experiment aid only;
the committed data is the full union, no limit).
"""

import argparse
import collections
import json
import re
import sys
import unicodedata

BLOCK = 128
MAX_CP = 24

# ------------------------------------------------------------------
# Reverse phonetic port. Mirrors bangla_to_phonetic in
# src/scheme/reverse.blood (same codepoint tables and branch order);
# validated against WORD_REV for the original 184 roots below.
# ------------------------------------------------------------------

CONS = {
    0x0995: "k", 0x0996: "kh", 0x0997: "g", 0x0998: "gh", 0x0999: "Ng",
    0x099A: "c", 0x099B: "ch", 0x099C: "j", 0x099D: "jh", 0x099E: "NG",
    0x099F: "T", 0x09A0: "Th", 0x09A1: "D", 0x09A2: "Dh", 0x09A3: "N",
    0x09A4: "t", 0x09A5: "th", 0x09A6: "d", 0x09A7: "dh", 0x09A8: "n",
    0x09AA: "p", 0x09AB: "ph", 0x09AC: "b", 0x09AD: "bh", 0x09AE: "m",
    0x09AF: "z", 0x09B0: "r", 0x09B2: "l", 0x09B6: "sh", 0x09B7: "Sh",
    0x09B8: "s", 0x09B9: "h", 0x09DC: "R", 0x09DD: "Rh", 0x09DF: "y",
}
VOW = {
    0x0985: "o", 0x0986: "a", 0x0987: "i", 0x0988: "I", 0x0989: "u",
    0x098A: "U", 0x098B: "rri", 0x098F: "e", 0x0990: "OI", 0x0993: "O",
    0x0994: "OU",
}
KAR = {
    0x09BE: "a", 0x09BF: "i", 0x09C0: "I", 0x09C1: "u", 0x09C2: "U",
    0x09C3: "rri", 0x09C7: "e", 0x09C8: "OI", 0x09CB: "o", 0x09CC: "OU",
    0x09D7: "OU",
}


def is_cons_cp(cp):
    return (
        (0x0995 <= cp <= 0x09A8)
        or (0x09AA <= cp <= 0x09B0)
        or cp == 0x09B2
        or (0x09B6 <= cp <= 0x09B9)
        or cp in (0x09DC, 0x09DD, 0x09DF)
    )


def bangla_to_phonetic(s):
    pts = [ord(c) for c in s]
    out = []
    i, n = 0, len(pts)

    def kar_at(j):
        return KAR.get(pts[j], "") if j < n else ""

    while i < n:
        cp = pts[i]
        # ক্ষ / জ্ঞ conjuncts.
        if cp == 0x0995 and i + 2 < n and pts[i + 1] == 0x09CD and pts[i + 2] == 0x09B7:
            out.append("kkh"); i += 3
            k1 = kar_at(i)
            if k1:
                out.append(k1); i += 1
            elif i < n and is_cons_cp(pts[i]):
                out.append("o")
            continue
        if cp == 0x099C and i + 2 < n and pts[i + 1] == 0x09CD and pts[i + 2] == 0x099E:
            out.append("gg"); i += 3
            k1 = kar_at(i)
            if k1:
                out.append(k1); i += 1
            elif i < n and is_cons_cp(pts[i]):
                out.append("o")
            continue
        cons = CONS.get(cp, "")
        if cons:
            if i + 1 < n and pts[i + 1] == 0x09BC:
                if cp == 0x09A1: cons = "R"
                elif cp == 0x09A2: cons = "Rh"
                elif cp == 0x09AF: cons = "y"
                elif cp == 0x099C: cons = "J"
                i += 1
            out.append(cons)
            nxt = pts[i + 1] if i + 1 < n else 0
            k3 = KAR.get(nxt, "")
            if k3:
                out.append(k3); i += 2
            elif nxt == 0x09CD:
                after = pts[i + 2] if i + 2 < n else 0
                if after == 0x09AF:  # য-ফলা
                    out.append("y"); i += 3
                    k2 = kar_at(i)
                    if k2:
                        out.append(k2); i += 1
                    elif i >= n or not is_cons_cp(pts[i]):
                        out.append("o")
                elif after == 0x09AC:  # ব-ফলা
                    out.append("w"); i += 3
                    k2 = kar_at(i)
                    if k2:
                        out.append(k2); i += 1
                    elif i >= n or is_cons_cp(pts[i]):
                        out.append("o")
                else:
                    i += 2
            elif is_cons_cp(nxt):
                out.append("o"); i += 1
            else:
                if i > 0 and pts[i - 1] == 0x09CD and (nxt == 0 or nxt == 32):
                    out.append("o")
                i += 1
            continue
        v = VOW.get(cp, "")
        if v:
            out.append(v); i += 1; continue
        k4 = KAR.get(cp, "")
        if k4:
            out.append(k4); i += 1; continue
        if cp == 0x0982: out.append("ng")
        elif cp == 0x0983: out.append(":")
        elif cp == 0x0981: out.append("^")
        elif cp == 0x09CE: out.append("t``")
        elif cp == 0x09F3: out.append("$")
        elif cp == 0x0964: out.append(".")
        elif 0x09E6 <= cp <= 0x09EF: out.append(chr(48 + cp - 0x09E6))
        elif cp == 0x09CD: pass
        else: out.append(chr(cp))
        i += 1
    return "".join(out)


# ------------------------------------------------------------------
# Normalisation + junk filter
# ------------------------------------------------------------------

NUKTA_COMPOSE = [
    ("ড়", "ড়"),  # ড + ় -> ড়
    ("ঢ়", "ঢ়"),  # ঢ + ় -> ঢ়
    ("য়", "য়"),  # য + ় -> য়
]


def normalize_word(w):
    w = unicodedata.normalize("NFC", w)
    for src, dst in NUKTA_COMPOSE:
        w = w.replace(src, dst)
    return w


def is_letter_cp(cp):
    return (
        0x0985 <= cp <= 0x098C
        or 0x098F <= cp <= 0x0990
        or 0x0993 <= cp <= 0x09A8
        or 0x09AA <= cp <= 0x09B0
        or cp == 0x09B2
        or 0x09B6 <= cp <= 0x09B9
        or cp in (0x09DC, 0x09DD, 0x09DF, 0x09E0, 0x09E1, 0x09CE)
    )


def acceptable(w):
    if not w or len(w) > MAX_CP:
        return False
    # First codepoint must be a letter or a Bangla digit:
    # drops sign/kar/hasanta-leading fragments (ঃঅনুবাদ,
    # ্‌যাংক...) while keeping digit-leading words (২য়).
    first = ord(w[0])
    if not (is_letter_cp(first) or 0x09E6 <= first <= 0x09EF):
        return False
    letters = 0
    for c in w:
        cp = ord(c)
        if cp in (0x200C, 0x200D):
            continue
        if not (0x0980 <= cp <= 0x09FF):
            return False
        if is_letter_cp(cp):
            letters += 1
    return letters >= 1


def clean(words):
    kept = []
    dropped = 0
    for w in words:
        nw = normalize_word(w.strip())
        if acceptable(nw):
            kept.append(nw)
        else:
            dropped += 1
    return kept, dropped


# ------------------------------------------------------------------
# Loading
# ------------------------------------------------------------------

def parse_blood_str_array(src, name):
    m = re.search(rf"priv const {name}:.*?=\s*\[(.*?)\n\]", src, re.S)
    if not m:
        raise SystemExit(f"cannot find {name} in lexicon.blood")
    return re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))


def load_sources(data_dir):
    up_raw = open(f"{data_dir}/upodesh-words.txt", encoding="utf-8").read().splitlines()
    go_raw = []
    for line in open(f"{data_dir}/google-lexicon.tsv", encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        go_raw.append(line.split("\t")[0])
    bn_counts = collections.Counter()
    for line in open(f"{data_dir}/bn_50k.txt", encoding="utf-8"):
        parts = line.strip().split()
        if len(parts) == 2:
            try:
                bn_counts[parts[0]] += int(parts[1])
            except ValueError:
                pass
    up, up_drop = clean(up_raw)
    go, go_drop = clean(go_raw)
    bn_words, bn_drop = clean(list(bn_counts.keys()))
    # Re-key bn counts onto normalised words (summing collisions).
    bn_norm_counts = collections.Counter()
    raw_by_norm = {}
    for raw, cnt in bn_counts.items():
        raw_by_norm.setdefault(normalize_word(raw.strip()), []).append(raw)
    for norm, raws in raw_by_norm.items():
        if acceptable(norm):
            bn_norm_counts[norm] = sum(bn_counts[r] for r in raws)
    stats = {
        "upodesh_raw": len(up_raw), "upodesh_kept": len(set(up)),
        "upodesh_dropped": up_drop,
        "google_raw": len(go_raw), "google_kept": len(set(go)),
        "google_dropped": go_drop,
        "bn50k_raw": len(bn_counts), "bn50k_kept": len(bn_norm_counts),
        "bn50k_dropped": bn_drop,
    }
    return set(up), set(go), bn_norm_counts, stats


#Tier mapping: original roots 9; bn_50k counts on a log ladder;
#words in both upodesh+google 3; single-source 2.
TIER_THRESHOLDS = [(10000, 9), (3000, 8), (800, 7), (250, 6),
                   (80, 5), (25, 4), (8, 3), (3, 2), (1, 1)]


def tier_of(w, orig, up, go, bn_counts):
    if w in orig:
        return 9
    c = bn_counts.get(w, 0)
    if c:
        for thr, tier in TIER_THRESHOLDS:
            if c >= thr:
                return tier
        return 1
    if w in up and w in go:
        return 3
    return 2


def blood_escape(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\t":
            out.append("\\t")
        elif c == "\r":
            out.append("\\r")
        else:
            out.append(c)
    return "".join(out)


def emit_u64_array(f, name, values, per_line=12):
    f.write(f"priv const {name}: [u64; {len(values)}] = [\n")
    for i in range(0, len(values), per_line):
        chunk = values[i:i + per_line]
        f.write("    " + " ".join(f"{v}," for v in chunk) + "\n")
    f.write("]\n\n")


def emit_blob_array(f, name, blobs):
    f.write(f"priv const {name}: [str; {len(blobs)}] = [\n")
    for b in blobs:
        f.write(f'    "{blood_escape(b)}",\n')
    f.write("]\n\n")


# Blob strings are packed into group files of at most this many
# escaped bytes, so no single generated file dwarfs the rest of
# the package (v0.5.0; v0.4.0 shipped one 8.7 MB dict_data.blood).
# Packing is greedy in bucket order and fully deterministic.
MAX_GROUP_BYTES = 768 * 1024


def pack_groups(blobs):
    """Yield (start, end) bucket ranges packed under MAX_GROUP_BYTES."""
    groups = []
    start = 0
    size = 0
    for i, b in enumerate(blobs):
        n = len(blood_escape(b).encode("utf-8")) + 32
        if size and size + n > MAX_GROUP_BYTES:
            groups.append((start, i))
            start, size = i, 0
        size += n
    if blobs:
        groups.append((start, len(blobs)))
    return groups


def emit_grouped_blobs(data_dir, facade_f, array_name, const_prefix,
                       file_prefix, blobs, header_lines):
    """Write blob group files; emit the facade name table.

    Each blob b becomes `priv const {const_prefix}{i:02d}: str`;
    group file g holds a consecutive range, named
    {file_prefix}_{g:02d}.blood. Stale group files from an
    earlier, larger packing are removed first.
    """
    import glob as _glob
    import os as _os
    for stale in _glob.glob(_os.path.join(data_dir, file_prefix + "_*.blood")):
        _os.remove(stale)
    groups = pack_groups(blobs)
    for g, (lo, hi) in enumerate(groups):
        path = _os.path.join(data_dir, f"{file_prefix}_{g:02d}.blood")
        with open(path, "w", encoding="utf-8") as f:
            for line in header_lines:
                f.write(f"/// {line}\n" if line else "///\n")
            f.write("namespace okhor\n\n")
            for i in range(lo, hi):
                f.write(f'priv const {const_prefix}{i:02d}: str = '
                        f'"{blood_escape(blobs[i])}"\n\n')
    facade_f.write(f"priv const {array_name}: [str; {len(blobs)}] = [\n")
    for i in range(len(blobs)):
        facade_f.write(f"    {const_prefix}{i:02d},\n")
    facade_f.write("]\n\n")
    return groups


def build_buckets(items):
    """items: sorted list of (key, payload_str). Group by key[0]."""
    buckets = []
    for key, payload in items:
        if not buckets or buckets[-1][0] != key:
            buckets.append([key, []])
        buckets[-1][1].append(payload)
    return buckets


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--src-dir", default="src")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    dict_src = open(f"{args.src_dir}/lexicon/lexicon.blood", encoding="utf-8").read()
    orig_words = parse_blood_str_array(dict_src, "WORDS")
    orig_revs = parse_blood_str_array(dict_src, "WORD_REV")
    # The Python reverse port must match src/scheme/reverse.blood exactly
    # on the original roots before we trust it for the full union.
    for w, expected in zip(orig_words, orig_revs):
        got = bangla_to_phonetic(w)
        if got != expected:
            raise SystemExit(
                f"reverse port mismatch on {w!r}: got {got!r}, WORD_REV {expected!r}")
    orig = {normalize_word(w) for w in orig_words}
    if len(orig) != len(orig_words):
        raise SystemExit("original roots collide under normalisation")

    up, go, bn_counts, stats = load_sources(args.data_dir)
    union = up | go | set(bn_counts) | orig
    tiers = {w: tier_of(w, orig, up, go, bn_counts) for w in union}
    if args.limit:
        ranked = sorted(union, key=lambda w: (-tiers[w], w))[:args.limit]
        union = set(ranked) | orig
    words = sorted(union)
    index_of = {w: i for i, w in enumerate(words)}

    # --- Bangla buckets (by first codepoint) ---
    first_cps = []
    bangla_blobs = []
    weight_blobs = []
    bucket_start = [0]
    block_offsets = []
    bucket_block_start = [0]
    groups = build_buckets([(w[0], w) for w in words])
    for first_char, group_words in groups:
        first_cps.append(ord(first_char))
        blob_parts = []
        pos = 0
        for j, w in enumerate(group_words):
            if j % BLOCK == 0:
                block_offsets.append(pos)
            encoded = w + "\n"
            blob_parts.append(encoded)
            pos += len(encoded.encode("utf-8"))
        bangla_blobs.append("".join(blob_parts))
        weight_blobs.append("".join(str(tiers[w]) for w in group_words))
        bucket_start.append(bucket_start[-1] + len(group_words))
        bucket_block_start.append(bucket_block_start[-1]
                                   + (len(group_words) + BLOCK - 1) // BLOCK)

    # --- Reverse buckets (by first rev byte) ---
    rev_entries = []
    for w in words:
        r = bangla_to_phonetic(w)
        if r:
            rev_entries.append((r, w))
    rev_entries.sort(key=lambda rw: (rw[0].encode("utf-8"), index_of[rw[1]]))
    rev_first_bytes = []
    rev_blobs = []
    rev_bucket_start = [0]
    rev_block_offsets = []
    rev_bucket_block_start = [0]
    rev_groups = build_buckets(
        [(r.encode("utf-8")[0], r) for r, _w in rev_entries])
    # Rebuild payloads aligned with groups (build_buckets lost idx):
    rev_by_first = collections.defaultdict(list)
    for r, w in rev_entries:
        rev_by_first[r.encode("utf-8")[0]].append((r, w))
    for first_byte in sorted(rev_by_first):
        entries = rev_by_first[first_byte]
        rev_first_bytes.append(first_byte)
        blob_parts = []
        pos = 0
        for j, (r, w) in enumerate(entries):
            if j % BLOCK == 0:
                rev_block_offsets.append(pos)
            encoded = f"{r}|{index_of[w]:06d}\n"
            blob_parts.append(encoded)
            pos += len(encoded.encode("utf-8"))
        rev_blobs.append("".join(blob_parts))
        rev_bucket_start.append(rev_bucket_start[-1] + len(entries))
        rev_bucket_block_start.append(
            rev_bucket_block_start[-1] + (len(entries) + BLOCK - 1) // BLOCK)

    n = len(words)
    dict_header = f'''/// GENERATED by tools/generate_dictionary.py -- do not edit by hand.
/// Rebuild: python3 tools/generate_dictionary.py
///
/// The full Okhor dictionary (v0.5.0): {n} unique Bangla words
/// unioned from every available permissively-licensed source:
///   * data/upodesh-words.txt  OpenBangla/upodesh (MIT,
///     Copyright 2025 OpenBangla) -- see data/upodesh-LICENSE.
///   * data/google-lexicon.tsv google/language-resources bn
///     lexicon (CC BY 4.0, Google) -- attribution in NOTICE;
///     word = first TSV column.
///   * data/bn_50k.txt         hermitdave/FrequencyWords bn
///     (CC BY-SA 4.0) -- used ONLY for frequency tiers in
///     src/data/weights_data.blood; its words are ordinary Bangla
///     words also present in the lists above / union, and no
///     count data is stored in this file.
///   * the original 184 Okhor roots from src/lexicon/lexicon.blood.
/// Words are NFC-normalised with nukta composition, junk-filtered
/// (non-Bangla chars, no letter, >24 codepoints) and deduplicated.
/// Full per-source counts and checksums: data/README.md + NOTICE.
///
/// Representation: words in codepoint order, bucketed by first
/// codepoint; each bucket is one blob of newline-terminated words
/// with a block-offset index every {BLOCK} words. The reverse
/// index stores "rev|NNNNNN" entries (rev = bangla_to_phonetic,
/// NNNNNN = global word index) bucketed by first rev byte, same
/// block scheme. Blob strings live in the size-packed group
/// files beside this facade (dict_blob_NN / rev_blob_NN);
/// accessors live in src/lexicon/lexicon.blood.
namespace okhor

'''
    weights_header = f'''/// GENERATED by tools/generate_dictionary.py -- do not edit by hand.
/// Rebuild: python3 tools/generate_dictionary.py
///
/// LICENSE FENCING: the tier digits in this file (and in its
/// weight_blob_NN group files) are derived from
/// hermitdave/FrequencyWords bn_50k.txt (2018, OPUS
/// OpenSubtitles), which is CC BY-SA 4.0. Only this data is
/// CC BY-SA 4.0; the rest of Okhor is MIT (see NOTICE).
/// Attribution: Hermit Dave / OPUS OpenSubtitles contributors;
/// counts mapped to log-scale tiers 0-9 (see tools/).
///
/// One digit char per dictionary word, aligned with the buckets
/// in src/data/dict_data.blood: WEIGHT_BLOBS[b][i] is the tier of the
/// i-th word of Bangla bucket b. Tier 9 = original Okhor roots
/// and the most frequent bn_50k words; 0 is unused by the
/// generator; words absent from bn_50k sit at tiers 2-3.
namespace okhor

'''
    import os as _os
    data_dir = _os.path.join(args.src_dir, "data")
    _os.makedirs(data_dir, exist_ok=True)
    dict_group_header = [
        "GENERATED by tools/generate_dictionary.py -- do not edit by hand.",
        "Rebuild: python3 tools/generate_dictionary.py",
        "",
    ]
    weight_group_header = dict_group_header + [
        "LICENSE FENCING: these tier digits are CC BY-SA 4.0 data",
        "(hermitdave/FrequencyWords bn_50k; see weights_data.blood + NOTICE).",
        "",
    ]
    with open(f"{data_dir}/dict_data.blood", "w", encoding="utf-8") as f:
        f.write(dict_header)
        emit_grouped_blobs(data_dir, f, "DICT_BLOBS", "DICT_BLOB",
                           "dict_blob", bangla_blobs,
                           dict_group_header + [
                               f"DICT_BLOB buckets are packed here in order;",
                               f"see dict_data.blood for the index arrays.",
                               "",
                           ])
        emit_u64_array(f, "DICT_FIRST_CP", first_cps)
        emit_u64_array(f, "DICT_BUCKET_START", bucket_start)
        emit_u64_array(f, "DICT_BLOCK_OFFSETS", block_offsets)
        emit_u64_array(f, "DICT_BUCKET_BLOCK_START", bucket_block_start)
        emit_grouped_blobs(data_dir, f, "REV_BLOBS", "REV_BLOB",
                           "rev_blob", rev_blobs,
                           dict_group_header + [
                               f"REV_BLOB buckets are packed here in order;",
                               f"see dict_data.blood for the index arrays.",
                               "",
                           ])
        emit_u64_array(f, "REV_FIRST_BYTE", rev_first_bytes)
        emit_u64_array(f, "REV_BUCKET_START", rev_bucket_start)
        emit_u64_array(f, "REV_BLOCK_OFFSETS", rev_block_offsets)
        emit_u64_array(f, "REV_BUCKET_BLOCK_START", rev_bucket_block_start)
        f.write(f"priv const DICT_COUNT: u64 = {n}\n\n")
        f.write(f"priv const REV_COUNT: u64 = {rev_bucket_start[-1]}\n\n")
        orig_globals = sorted(index_of[w] for w in orig if w in index_of)
        emit_u64_array(f, "DICT_ORIG_GLOBALS", orig_globals)
    with open(f"{data_dir}/weights_data.blood", "w", encoding="utf-8") as f:
        f.write(weights_header)
        emit_grouped_blobs(data_dir, f, "WEIGHT_BLOBS", "WEIGHT_BLOB",
                           "weight_blob", weight_blobs,
                           weight_group_header)

    tier_counts = collections.Counter(tiers[w] for w in words)
    report = {
        "raw": stats,
        "union": n,
        "emit_words": len(words),
        "tiers": {str(k): tier_counts[k] for k in sorted(tier_counts)},
        "bangla_buckets": len(bangla_blobs),
        "rev_buckets": len(rev_blobs),
        "rev_entries": rev_bucket_start[-1],
        "words_only_in_one_source": {
            "upodesh": len(up - go - set(bn_counts)),
            "google": len(go - up - set(bn_counts)),
            "bn50k": len(set(bn_counts) - up - go),
        },
        "dict_blob_bytes": sum(len(b.encode("utf-8")) for b in bangla_blobs),
        "rev_blob_bytes": sum(len(b.encode("utf-8")) for b in rev_blobs),
    }
    print(json.dumps(report, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
