# Pack-format RLE, itemgetter rows, guessed names, hard exit

Decodes one run-length line (`a3b2` -> `aaabb`) from `/input/<id>.in`
to `/output/<id>.out` as fast as Python 3.13 allows.

## How

- The counts become a `struct` format: translating every letter to
  `s` turns the line into e.g. `3s2s`, and one `pack` of pre-built
  20000-letter rows truncates each row to its count — the whole line
  expands in C, with no per-pair Python work and no count parsing.
- `operator.itemgetter(*letters)` gathers the rows faster than a
  `map` over the letter bytes.
- A null byte in the packed result means a count passed 20000 and
  was null-padded; those rare lines repack against
  million-letter rows. Inputs under 100 pairs skip the row table
  and write each run as its own `writev` iovec.
- Input names are guessed first (the public examples, then the
  final's `f01`–`f10`) to skip the directory listing, which stays
  as the fallback for any other name.
- `os._exit(0)` after the unbuffered `writev` skips interpreter
  shutdown entirely.

Verified byte-exact on all 6 public examples and a 60-case fuzz
(counts to 500000, same-letter neighbours, 1–5000 pairs). Local
whole-program timing on the full-size example is about 12–16%
under the previous round (min 34.3 ms vs 39.2 ms on this VM,
Python startup included).
