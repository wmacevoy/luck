# Datasheet — the streams

Drafted by Claude Opus 5.5, 2026-12-08. Every stream is generated in `ml/rng/run.py` from a seed;
nothing is downloaded or stored. The column that matters is **random bits per word**: the 2016 runs
assumed it (FINDINGS), and every reading here states it.

## Columns

One column per stream: the word.

| Stream | Source (locked environment) | Seeded by | Word | Random bits per word | Knowable at |
| ------ | --------------------------- | --------- | ---- | -------------------- | ----------- |
| PCG64, PCG64DXSM, Philox, SFC64 | numpy `BitGenerator.random_raw` | the seed, through numpy's `SeedSequence` | uint64 | 64 | generation |
| MT19937 | numpy `MT19937.random_raw` | the seed, through `SeedSequence` | uint64 holding 32 | **32** (the top 32 bits are always 0) | generation |
| numpy floats | `Generator.random()` × 2^53 | as its bit generator | uint64 | 53: the top 53 bits of one word (64-bit generators) or of two (MT19937) | generation |
| Python `random` | `random.Random(seed).getrandbits(32 k)`, little-endian | the seed | uint32 | 32 | generation |
| SHAKE-256 | `hashlib.shake_256(b"luck/ml/rng" + seed + counter)` | the seed (8 bytes, little-endian) and a block counter | uint64 | 64 | generation |
| MT19937 legacy | `np.random.RandomState(seed + i).randint(0, 2**32, dtype=uint32)`, i = 0..63, one word from each in turn | legacy seeding, as `np.random.seed(i)`, which takes 32 bits: the base is the seed mod (2^32 − 64) | uint32 | 32 | generation |
| PCG64, sequential seeds | `PCG64(seed + i).random_raw`, i = 0..63, interleaved | `SeedSequence(seed + i)`, as `default_rng(i)` | uint64 | 64 | generation |

- **Units, sentinels:** none; every value is an integer in [0, 2^bits).
- **Knowable at:** every word at the moment it is generated; nothing is predicted ahead of time.
- **Byte order:** little-endian is assumed only where bytes become words (Python `random`,
  SHAKE-256); `maxluck.bit_reverse` does not depend on it.
- **Version:** numpy and scipy as resolved in `pixi.lock`; its hash is in every ledger line.
