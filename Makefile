BROTLI := $(shell pkg-config --cflags --libs libbrotlienc 2>/dev/null || echo -lbrotlienc)
engine/spark: engine/spark.c
	$(CC) -O3 -march=native -w -o $@ $< $(BROTLI) -lm
test: engine/spark
	python3 tests/test_engine.py
# everything, about 2 min: the scores against plain drawing and known answers, H1, the analysis on made-up data, the family-line tool
test-all: test
	for t in odds h1 analyze pick predict ancestry; do python3 tests/test_$$t.py || exit 1; done
.PHONY: test test-all
