#!/usr/bin/env bash
# Download the general-language reference lists into refs/ (not committed).
#   BCCWJ short-unit frequency list v1.0 (NINJAL): free for research and
#   education; not redistributed here, fetched at run time.
#   OpenSubtitles 2018 frequency lists (hermitdave/FrequencyWords, CC BY-SA 4.0).
# Usage: bash tools/keyness/fetch_refs.sh [refs]
set -u
OUT=${1:-refs}
mkdir -p "$OUT"

for l in en fr de; do
  [ -s "$OUT/${l}_full.txt" ] || curl -sSfL -o "$OUT/${l}_full.txt" \
    "https://raw.githubusercontent.com/hermitdave/FrequencyWords/master/content/2018/$l/${l}_full.txt" \
    || echo "could not fetch OpenSubtitles list for $l" >&2
done

if [ ! -s "$OUT/bccwj_suw.tsv" ]; then
  name=BCCWJ_frequencylist_suw_ver1_0.zip
  page=$(curl -sSL https://doi.org/10.15084/00003218 || true)
  url=$(printf '%s' "$page" | grep -o "https\?://[^\"' ]*${name}" | head -1)
  for u in "$url" \
           "https://repository.ninjal.ac.jp/record/3218/files/$name" \
           "https://repository.ninjal.ac.jp/records/3218/files/$name"; do
    [ -n "$u" ] || continue
    if curl -sSfL -o "$OUT/bccwj.zip" "$u" && unzip -tq "$OUT/bccwj.zip" >/dev/null 2>&1; then
      echo "BCCWJ from $u"
      break
    fi
    rm -f "$OUT/bccwj.zip"
  done
  if [ -s "$OUT/bccwj.zip" ]; then
    f=$(unzip -Z1 "$OUT/bccwj.zip" | grep -i 'suw.*\.\(tsv\|txt\)$' | head -1)
    unzip -p "$OUT/bccwj.zip" "$f" > "$OUT/bccwj_suw.tsv"
    echo "BCCWJ file $f, header:"; head -1 "$OUT/bccwj_suw.tsv"
  else
    echo "could not fetch BCCWJ" >&2
  fi
fi
ls -la "$OUT"
