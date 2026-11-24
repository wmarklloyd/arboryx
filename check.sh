#!/bin/sh
# Run fontspector without make (same as `make check`). From the repository root:
#   sh check.sh                      # Jaspera Mono, googlefonts profile
#   sh check.sh googlefonts jaspera    # Jaspera (proportional)
#   sh check.sh universal            # vendor-neutral profile
# FONTSPECTOR overrides the binary (default: the 1.9.1 build in the sister project arbor-mono).
PROFILE=${1:-googlefonts}
DIR=${2:-jasperamono}                  # google/fonts directory name: ofl/jasperamono, ofl/jaspera
case "$DIR" in
  jasperamono) STEM=JasperaMono ;;
  jaspera) STEM=Jaspera ;;
  *) echo "unknown family directory $DIR"; exit 2 ;;
esac
FONTSPECTOR=${FONTSPECTOR:-$HOME/arbor-mono/out/tools/extract/fontspector-1.9.1-x86_64-pc-windows-gnu/fontspector.exe}
cd "$(dirname "$0")"
# dirname_matches_nameid_1 expects the family's google/fonts directory name
OUT=build/fontspector/$DIR
rm -rf "$OUT" && mkdir -p "$OUT/$DIR"
cp fonts/ttf/$STEM-*.ttf "$OUT/$DIR/"
"$FONTSPECTOR" -p "$PROFILE" -l warn --full-lists --succinct \
  --html "$OUT/report-$PROFILE.html" \
  --ghmarkdown "$OUT/report-$PROFILE.md" \
  "$OUT/$DIR"/*.ttf > "$OUT/stdout.txt" 2>&1
status=$?
grep -E ' FAIL ' "$OUT/stdout.txt" | sort -u
tail -5 "$OUT/report-$PROFILE.md"
echo "Reports: $OUT/report-$PROFILE.html and .md"
exit $status
