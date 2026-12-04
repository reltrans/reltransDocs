TARGET = $(shell uname)
ifeq ($(TARGET),Linux)
	SHARED_EXT := so
else
# ($(TARGET),Darwin)
	SHARED_EXT := dylib
endif

SPHINXOPTS    ?=
SPHINXBUILD   ?= sphinx-build
SOURCEDIR     = source
BUILDDIR      = build
CACHEDIR      = cache

RELTRANSDIR ?= $(CACHEDIR)/reltrans
LIBRELTRANS ?= $(RELTRANSDIR)/build/lib/pyreltrans/libreltrans.$(SHARED_EXT)
RELTRANS_TABLES ?= $(RELTRANSDIR)/cache/tables
NDSPECDIR ?= $(CACHEDIR)/ndspec

# Put it first so that "make" without argument is like "make help".
help:
	@$(SPHINXBUILD) -M help "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)

.PHONY: help Makefile

# Catch-all target: route all unknown targets to Sphinx using the new
# "make mode" option.
%: Makefile $(LIBRELTRANS) $(RELTRANSDIR)/cache/instrument-files $(CACHEDIR)/ndspec
	@$(SPHINXBUILD) -M $@ "$(SOURCEDIR)" "$(BUILDDIR)" $(SPHINXOPTS) $(O)

$(LIBRELTRANS): $(RELTRANSDIR)
	$(shell unset HEADAS)
	( cd $(RELTRANSDIR) && \
		python3 ./dist-package.py )
	pip install $(RELTRANSDIR)

$(CACHEDIR)/reltrans:
	mkdir -p $(CACHEDIR)
	git clone --depth=1 https://github.com/reltrans/reltrans $(CACHEDIR)/reltrans

.PHONY: get-ndspec
get-nDspec: $(CACHEDIR)/ndspec

$(CACHEDIR)/ndspec:
	git clone https://github.com/nDspec/nDspec.git $(CACHEDIR)/ndspec

.PHONY: fetch-tables
fetch-tables: $(RELTRANSDIR)/cache/tables

$(RELTRANSDIR)/cache/tables: $(RELTRANSDIR)
	( cd $(RELTRANSDIR) && \
		make fetch-tables )

.PHONY: fetch-instrument-files
fetch-instrument-files: $(RELTRANSDIR)/cache/instrument-files

$(RELTRANSDIR)/cache/instrument-files: $(RELTRANSDIR)
	( cd $(RELTRANSDIR) && \
		make instrument-files )

.PHONY: clean clean-all
clean:
	rm -rf $(BUILDDIR)
clean-all: clean
	rm -rf $(CACHEDIR)
