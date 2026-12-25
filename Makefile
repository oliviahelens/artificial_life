BROTLI := $(shell pkg-config --cflags --libs libbrotlienc 2>/dev/null || echo -lbrotlienc)
engine/spark: engine/spark.c
	$(CC) -O3 -march=native -w -o $@ $< $(BROTLI) -lm
test: engine/spark
	python3 tests/test_engine.py
.PHONY: test
