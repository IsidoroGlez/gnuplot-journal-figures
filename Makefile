.PHONY: test test-fig test-palette palette examples clean

# all tests
test: test-fig test-palette

# every journal x column count: build the test figures and check the PDFs (a few minutes)
test-fig:
	sh tests/run_tests.sh

# palette checker (numpy only; matplotlib for the PNG test)
test-palette:
	python3 -m unittest discover -s tools/palette_check/tests

# regenerate core/palette.gpt after editing the palette in tools/palette_check/palette_check.py
palette:
	python3 tools/palette_check/palette_check.py --gpt core/palette.gpt

clean:
	rm -rf build

# build the examples for one journal:  make examples JOURNAL=aps   (PDFs in build/examples/<journal>/)
JOURNAL ?= nature
examples:
	sh examples/build.sh $(JOURNAL) build/examples/$(JOURNAL)
