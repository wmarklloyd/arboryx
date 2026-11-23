# Arbor Mono (project: monoserif)
PY ?= python3
SRC = sources
FONTS = fonts/ttf

.PHONY: all venv build regular bold specimen proof check clean

all: build specimen

venv:
	$(PY) -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

build:            ## both weights (~1 min each on 2 cores)
	cd $(SRC) && $(PY) buildx.py r b

regular:
	cd $(SRC) && $(PY) buildx.py r

bold:
	cd $(SRC) && $(PY) buildx.py b

specimen:         ## academic specimen -> specimens/
	cd $(SRC) && $(PY) academic_specimen.py

proof:            ## glyph-book pages for every block -> build/proof/
	mkdir -p build/proof
	for r in "0020 0180" "0180 0300" "0370 0400" "1E00 1F00" "2000 2400" "2500 2800"; do \
	  set -- $$r; $(PY) $(SRC)/book.py $(FONTS)/ArborMono-Regular.ttf build/proof/R-$$1.png $$1 $$2 40; \
	  $(PY) $(SRC)/book.py $(FONTS)/ArborMono-Bold.ttf build/proof/B-$$1.png $$1 $$2 40; done

check:            ## Google Fonts QA (needs fontspector: cargo install fontspector)
	fontspector --profile googlefonts $(FONTS)/*.ttf --html build/fontspector-report.html || true

clean:
	rm -rf build $(SRC)/__pycache__
