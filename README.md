# dist-vector-clock

Vector clock and dotted version vector (DVV) implementation for causal conflict detection between concurrent updates. A Python package for distributed systems, queues, and resilience that runs locally, with a test suite designed to pass completely offline.

## Problem

Wall-clock timestamps cannot tell concurrent from causal. Vector clocks encode causality: A-before-B, B-before-A, equal, or concurrent — exactly what conflict detection and read repair need.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Compare two clocks:

```bash
dist-vector-clock --a '{"n1":2}' --b '{"n2":1}' --json
```

3. Python API with tick/merge semantics:

```bash
python3 -c "from dist_vector_clock import VectorClock; print(VectorClock('n1').tick().to_dict())"
```

## Architecture

`VectorClock.compare` returns before/after/equal/concurrent pairwise; merge takes per-node maxima. `DotVersionVector` additionally tracks individual event dots so concurrent writes survive merges for later resolution.

## Usage

```python
from dist_vector_clock import VectorClock

a = VectorClock("n1").tick()
b = VectorClock("n2").tick()
print(a.compare(b))  # concurrent
```

CLI flags: required `--a JSON` and `--b JSON`, plus `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
