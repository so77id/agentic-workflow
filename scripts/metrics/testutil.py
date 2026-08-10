"""Shared test helpers (WP-M2 #23). Fixture loading was duplicated across the
three test modules (review finding ARQ-3)."""
import os

from aggregate import parse_marker_comments, aggregate

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def load_fixture_bodies():
    bodies = []
    for name in sorted(os.listdir(FIXTURES)):
        with open(os.path.join(FIXTURES, name), encoding="utf-8") as f:
            bodies.append(f.read())
    return bodies


def build_agg(generated_at="2026-08-15T00:00:00Z"):
    records, _ = parse_marker_comments(load_fixture_bodies())
    return aggregate(records, generated_at=generated_at)
