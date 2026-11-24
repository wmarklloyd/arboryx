# Jaspera Mono (project: monoserif)
PY ?= python3
SRC = sources
FONTS = fonts/ttf

.PHONY: all venv build regular bold italic hint hintqa specimen proof check clean

all: build specimen

venv:
	$(PY) -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

build:            ## all four styles (~2 min each on 2 cores), then hinting (hint.py)
	cd $(SRC) && $(PY) buildx.py

hint:             ## re-hint fonts/ttf from build/unhinted (regenerates sources/hinting/)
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
	  set -- $$r; $(PY) $(SRC)/book.py $(FONTS)/JasperaMono-Regular.ttf build/proof/R-$$1.png $$1 $$2 40; \
	  $(PY) $(SRC)/book.py $(FONTS)/JasperaMono-Bold.ttf build/proof/B-$$1.png $$1 $$2 40; done

# fontspector: `cargo install --locked fontspector`, or point FONTSPECTOR at a release binary.
# Default: the 1.9.1 Windows binary in the sister project (arbor-mono).
FONTSPECTOR ?= $(HOME)/arbor-mono/out/tools/extract/fontspector-1.9.1-x86_64-pc-windows-gnu/fontspector.exe

# Fonts are checked from build/fontspector/jasperamono/, the directory name google/fonts would use
# (ofl/jasperamono), so dirname_matches_nameid_1 passes.
check:            ## Google Fonts QA -> build/fontspector/report-googlefonts.{html,md}
	rm -rf build/fontspector && mkdir -p build/fontspector/jasperamono
	cp $(FONTS)/*.ttf build/fontspector/jasperamono/
	"$(FONTSPECTOR)" -p googlefonts -l warn --full-lists --succinct \
	  --html build/fontspector/report-googlefonts.html \
	  --ghmarkdown build/fontspector/report-googlefonts.md \
	  build/fontspector/jasperamono/*.ttf || true

clean:
	rm -rf build $(SRC)/__pycache__
