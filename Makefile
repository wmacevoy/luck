LATEXMK ?= latexmk
# Built PDFs go to pdfs/; intermediate files (aux, log, idx, ...) to tmp/<name>/.
PDF_DIR := $(CURDIR)/pdfs
TMP_DIR := $(CURDIR)/tmp
TECTONIC ?= tectonic
PYTHON ?= python3
CHECK_LOG := $(PYTHON) '$(CURDIR)/tools/check_log.py'
MAKEINDEX := $(PYTHON) '$(CURDIR)/tools/makeindex.py'

# ENGINE=tectonic (default; the pixi toolchain, also used by ./build-docker.sh)
# ENGINE=lualatex (latexmk + a local TeX Live, if you have one)
# Either way a source compiles from its own directory.
#
# $(call compile,<source.tex>,<name>) builds into $(TMP_DIR)/<name>/.
# tectonic runs bibtex itself but not makeindex, so when a document writes an
# index the recipe runs tools/makeindex.py and compiles once more; the second
# pass finds the .ind through tectonic's search path.
ENGINE ?= tectonic
ifeq ($(ENGINE),tectonic)
define compile
	cd '$(dir $(abspath $1))' && $(TECTONIC) -X compile --keep-logs --keep-intermediates \
	  -Z search-path='$(TMP_DIR)/$2' --outdir '$(TMP_DIR)/$2' '$(notdir $1)'
	@if [ -f '$(TMP_DIR)/$2/$(basename $(notdir $1)).idx' ]; then \
	  $(MAKEINDEX) '$(TMP_DIR)/$2/$(basename $(notdir $1)).idx' && \
	  cd '$(dir $(abspath $1))' && $(TECTONIC) -X compile --keep-logs --keep-intermediates \
	    -Z search-path='$(TMP_DIR)/$2' --outdir '$(TMP_DIR)/$2' '$(notdir $1)'; \
	fi
endef
else
compile = $(LATEXMK) -cd -lualatex -interaction=nonstopmode -halt-on-error \
	  -file-line-error -outdir='$(TMP_DIR)/$2' $1
endif

# $(call pdf_rule,<source.tex>,<name>): compile, then gate on the log and copy
# the PDF to $(PDF_DIR)/<name>.pdf only if nothing was silently lost.
define pdf_rule
	@mkdir -p '$(TMP_DIR)/$2' '$(PDF_DIR)'
	$(call compile,$1,$2)
	@$(CHECK_LOG) '$(TMP_DIR)/$2/$(basename $(notdir $1)).log' \
	  '$(TMP_DIR)/$2/$(basename $(notdir $1)).pdf' --copy-to '$(PDF_DIR)/$2.pdf'
endef

# Figures are vector PDFs in graphics/, drawn by python/figures.py with
# matplotlib from python/luck.py (and one generated table). They are tracked,
# byte-stable, and rebuilt here when either script changes.
FIGURES := $(addprefix graphics/,arrange.pdf normal1.pdf chi2-conj.pdf chi2.pdf \
           chi2est.pdf luck-normal.pdf normal-hist.pdf normal-table.tex compz.pdf \
           estluck.pdf stirling.pdf)

MAIN_SRC := main.tex $(filter-out main.tex slides.tex snart.tex summary.tex,$(wildcard *.tex)) \
            bibliography.bib $(FIGURES)
WILD_SRC := $(wildcard wild/*.tex)
BEGINNER_SRC := $(wildcard beginner/*.tex) beginner/ruler.pdf beginner/strip.pdf

.PHONY: all luck main wild beginner slides snart figures clean test test-python test-r

all: luck wild beginner

# "main" is the old name of the luck target.
luck main: $(PDF_DIR)/luck.pdf
wild: $(PDF_DIR)/wild.pdf
beginner: $(PDF_DIR)/beginner.pdf
slides: $(PDF_DIR)/slides.pdf
snart: $(PDF_DIR)/snart.pdf
figures: $(FIGURES)

$(FIGURES): python/figures.py python/luck.py
	$(PYTHON) python/figures.py $@

$(PDF_DIR)/luck.pdf: $(MAIN_SRC)
	$(call pdf_rule,main.tex,luck)

$(PDF_DIR)/wild.pdf: $(WILD_SRC)
	$(call pdf_rule,wild/main.tex,wild)

$(PDF_DIR)/beginner.pdf: $(BEGINNER_SRC)
	$(call pdf_rule,beginner/main.tex,beginner)

$(PDF_DIR)/slides.pdf: slides.tex graphics/normal-hist.pdf
	$(call pdf_rule,slides.tex,slides)

$(PDF_DIR)/snart.pdf: snart.tex graphics/stirling.pdf graphics/luck-normal.pdf
	$(call pdf_rule,snart.tex,snart)

clean:
	rm -rf '$(TMP_DIR)' '$(PDF_DIR)'

# --- code & tests (pixi run test: the "test" environment has numpy, scipy,
# sympy, R and testthat; the default environment has numpy, scipy, matplotlib) ---

test: test-python test-r

test-python:
	cd python && $(PYTHON) test_luck.py
	cd python && $(PYTHON) examples.py all > /dev/null
	cd python && $(PYTHON) shape.py > /dev/null
	cd python && $(PYTHON) test_luck_ties.py
	cd python && $(PYTHON) test_luck_extremes.py
	cd python && $(PYTHON) test_stages.py > /dev/null
	cd python && $(PYTHON) dice.py > /dev/null
	cd python && $(PYTHON) mortgage.py > /dev/null
	cd python && $(PYTHON) climate_joint.py --check
	$(PYTHON) ml/rng/test_maxluck.py
	$(PYTHON) beginner/check.py > /dev/null

test-r:
	cd R/tests/testthat && Rscript -e 'testthat::test_dir(".", stop_on_failure=TRUE, stop_on_warning=TRUE)'
