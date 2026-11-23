#!/bin/sh
# Run fontspector without make (same as `make check`). From the repository root:
#   sh check.sh              # googlefonts profile
#   sh check.sh universal    # vendor-neutral profile
# FONTSPECTOR overrides the binary (default: the 1.9.1 build in the sister project arbor-mono).
PROFILE=${1:-googlefonts}
FONTSPECTOR=${FONTSPECTOR:-$HOME/arbor-mono/out/tools/extract/fontspector-1.9.1-x86_64-pc-windows-gnu/fontspector.exe}
cd "$(dirname "$0")"
# google/fonts keeps the family in ofl/arbormono; dirname_matches_nameid_1 expects that name.
rm -rf build/fontspector && mkdir -p build/fontspector/arbormono
cp fonts/ttf/*.ttf build/fontspector/arbormono/
"$FONTSPECTOR" -p "$PROFILE" -l warn --full-lists --succinct \
  --html "build/fontspector/report-$PROFILE.html" \
  --ghmarkdown "build/fontspector/report-$PROFILE.md" \
  build/fontspector/arbormono/*.ttf > build/fontspector/stdout.txt 2>&1
status=$?
grep -E ' FAIL ' build/fontspector/stdout.txt | sort -u
tail -5 "build/fontspector/report-$PROFILE.md"
echo "Reports: build/fontspector/report-$PROFILE.html and .md"
exit $status
