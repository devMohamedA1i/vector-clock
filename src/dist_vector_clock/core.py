"""Vector clocks and dotted version vectors for causal ordering."""

from __future__ import annotations

import copy


class VectorClock:
    def __init__(self, node_id, clock=None):
        self.node_id = str(node_id)
        self.clock = dict(clock or {})
        self.clock.setdefault(self.node_id, 0)

    def tick(self):
        self.clock[self.node_id] = self.clock.get(self.node_id, 0) + 1
        return self.copy()

    def copy(self):
        return VectorClock(self.node_id, copy.deepcopy(self.clock))

    def merge(self, other):
        merged = dict(self.clock)
        for key, value in other.clock.items():
            merged[key] = max(merged.get(key, 0), value)
        merged[self.node_id] = max(merged.get(self.node_id, 0), self.clock.get(self.node_id, 0))
        return VectorClock(self.node_id, merged)

    def compare(self, other):
        keys = set(self.clock) | set(other.clock)
        less = any(self.clock.get(k, 0) < other.clock.get(k, 0) for k in keys)
        greater = any(self.clock.get(k, 0) > other.clock.get(k, 0) for k in keys)
        if less and greater:
            return "concurrent"
        if less:
            return "before"
        if greater:
            return "after"
        return "equal"

    def happens_before(self, other):
        return self.compare(other) == "before"

    def to_dict(self):
        return dict(self.clock)

    @classmethod
    def from_dict(cls, node_id, data):
        return cls(node_id, dict(data or {}))


class DotVersionVector:
    """DVV: a causal clock plus a set of (node, counter) event dots."""

    def __init__(self, node_id, clock=None, dots=None):
        self.node_id = str(node_id)
        self.clock = VectorClock(self.node_id, clock)
        self.dots = set(dots or [])

    def tick(self):
        self.clock.tick()
        counter = self.clock.clock[self.node_id]
        self.dots.add((self.node_id, counter))
        return self

    def copy(self):
        return DotVersionVector(self.node_id, copy.deepcopy(self.clock.clock), set(self.dots))

    def merge(self, other):
        merged_clock = self.clock.merge(other.clock)
        surviving = set()
        for dot in self.dots | other.dots:
            node, counter = dot
            in_self = dot in self.dots
            in_other = dot in other.dots
            if in_self and in_other:
                surviving.add(dot)
                continue
            owner_clock = other.clock if in_self else self.clock
            if counter > owner_clock.clock.get(node, 0):
                surviving.add(dot)
        return DotVersionVector(self.node_id, merged_clock.clock, surviving)

    def compare(self, other):
        return self.clock.compare(other.clock)

    def is_concurrent(self, other):
        return self.compare(other) == "concurrent"

    def dominates(self, other):
        return (
            self.compare(other) == "after"
            or not self.dots - other.dots
            and self.clock.compare(other.clock) in {"after", "equal"}
        )

    def to_dict(self):
        return {"clock": self.clock.to_dict(), "dots": sorted([list(d) for d in self.dots])}
