# Arboryx Mono (project: arboryx)
PY ?= python3
SRC = sources
FONTS = fonts/ttf

.PHONY: all venv build companions install-companions regular bold italic hint hintqa specimen proof check clean

# fonts/ttf holds the released fonts. The Bold, Italic and Bold Italic there come from
# sources/companions/; the older distance-field builder (buildx.py) writes to build/fields-ttf/.
all: companions specimen

companions:       ## released Bold/Italic/Bold Italic of both families -> build/companions, compared with fonts/ttf
	$(PY) $(SRC)/companions/build.py

install-companions:  ## the same, then copy any that differ into fonts/ttf (owner-approved builds only)
	$(PY) $(SRC)/companions/build.py --install

venv:
	$(PY) -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

build:            ## distance-field builder, Arboryx Mono, all four styles -> build/fields-ttf (hinted)
	cd $(SRC) && $(PY) buildx.py

hint:             ## re-hint build/fields-ttf from build/fields-unhinted (regenerates sources/hinting/)
	cd $(SRC) && $(PY) hint.py

hintqa:           ## pedantic bytecode check + Regular/Bold pixel alignment
	cd $(SRC) && $(PY) hintqa.py pedantic && $(PY) hintqa.py align

regular:
	cd $(SRC) && $(PY) buildx.py r

bold:
	cd $(SRC) && $(PY) buildx.py b

italic:           ## Italic and Bold Italic
	cd $(SRC) && $(PY) buildx.py i bi

specimen:         ## academic specimen -> specimens/
	cd $(SRC) && $(PY) academic_specimen.py

proof:            ## glyph-book pages for every block -> build/proof/
	mkdir -p build/proof
	for r in "0020 0180" "0180 0300" "0370 0400" "1E00 1F00" "2000 2400" "2500 2800"; do \
	  set -- $$r; $(PY) $(SRC)/book.py $(FONTS)/ArboryxMono-Regular.ttf build/proof/R-$$1.png $$1 $$2 40; \
	  $(PY) $(SRC)/book.py $(FONTS)/ArboryxMono-Bold.ttf build/proof/B-$$1.png $$1 $$2 40; done

# fontspector: `cargo install --locked fontspector`, or point FONTSPECTOR at a release binary.
# Default: the 1.9.1 Windows binary in the sister project (arbor-mono).
FONTSPECTOR ?= $(HOME)/arbor-mono/out/tools/extract/fontspector-1.9.1-x86_64-pc-windows-gnu/fontspector.exe

# Fonts are checked from build/fontspector/arboryxmono/, the directory name google/fonts would use
# (ofl/arboryxmono), so dirname_matches_nameid_1 passes.
check:            ## Google Fonts QA -> build/fontspector/report-googlefonts.{html,md}
	rm -rf build/fontspector && mkdir -p build/fontspector/arboryxmono
	cp $(FONTS)/*.ttf build/fontspector/arboryxmono/
	"$(FONTSPECTOR)" -p googlefonts -l warn --full-lists --succinct \
	  --html build/fontspector/report-googlefonts.html \
	  --ghmarkdown build/fontspector/report-googlefonts.md \
	  build/fontspector/arboryxmono/*.ttf || true

clean:
	rm -rf build $(SRC)/__pycache__
