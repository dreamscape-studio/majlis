# Speed tools for Majlis (notes only, 2026-12-31)

No tree/build change from this lane. Tools live isolated in
`~/workspace/dreamscape-studio/tools/speed/` (uv 0.14.0, Ruff 0.17.8,
Ninja 1.13.2; zstd system; fast-anything 4.0.1 local).

- Python QA scripts: Ruff narrow E9,F, never blind --fix; uv for envs.
- Linux desktop build: CMake `-G Ninja -j2` when generated; measure first.
- dart test/analyze: fast-anything profiling candidate in private copy,
  never with signing secrets in env. Flutter/Gradle profiling NOT TESTED
  (no Flutter/Dart on this machine; measure in CI/Actions).
- Archives (disposition/report bundles): zstd -3, -19 cold, `zstd -t` verify.
- Every speedup claim: perf-proof gate (>=3 runs, control, output equal,
  peak RAM, reviewed diff). Lane spawning: speed-budget gate by MemAvailable.
