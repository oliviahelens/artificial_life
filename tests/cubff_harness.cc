// Runs cubff's own Evaluate() on 128-byte tapes from stdin. Build with -DCU='"subleq.cu"' -DLANG=Subleq -I<cubff>.
#include CU
int main(int argc, char **argv) {
  size_t steps = argc > 1 ? atoi(argv[1]) : 8 * 1024;
  uint8_t t[2 * kSingleTapeSize];
  while (fread(t, 1, sizeof t, stdin) == sizeof t) {
    LANG::Evaluate(t, steps, false);
    fwrite(t, 1, sizeof t, stdout);
  }
}
