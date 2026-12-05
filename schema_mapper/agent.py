import re
from collections import defaultdict
from typing import Any, Mapping, Sequence


class SchemaMappingAgent:
    """Map dataset columns using user-defined aliases."""

    def __init__(
        self,
        aliases: Mapping[str, Sequence[str]],
        exact_confidence: float = 0.99,
        partial_confidence: float = 0.78,
        unknown_confidence: float = 0.45,
        review_threshold: float = 0.80,
    ):
        self.aliases = aliases
        self.exact_confidence = exact_confidence
        self.partial_confidence = partial_confidence
        self.unknown_confidence = unknown_confidence
        self.review_threshold = review_threshold

        self._validate_confidences()
        self._build_alias_index()

    @staticmethod
    def normalize(value: Any) -> str:
        """Normalize a column name for matching."""
        return re.sub(
            r"[^a-z0-9]+", "_", str(value).strip().lower()
        ).strip("_")

    def _validate_confidences(self):
        scores = (
            self.exact_confidence,
            self.partial_confidence,
            self.unknown_confidence,
            self.review_threshold,
        )
        if any(not 0 <= score <= 1 for score in scores):
            raise ValueError("Confidence values must be between 0 and 1.")
        if self.exact_confidence < self.partial_confidence:
            raise ValueError(
                "Exact confidence must be greater than or equal to partial confidence."
            )

    def _build_alias_index(self):
        self.alias_index = defaultdict(set)

        for canonical, names in self.aliases.items():
            if isinstance(names, str) or not isinstance(names, Sequence):
                raise TypeError(
                    f"Aliases for {canonical!r} must be a list or sequence of strings."
                )

            for name in (canonical, *names):
                normalized = self.normalize(name)
                if normalized:
                    self.alias_index[normalized].add(canonical)

    def _find_matches(self, column: str):
        key = self.normalize(column)
        if not key:
            return key, set(), "unknown"

        exact_matches = self.alias_index.get(key, set())
        if exact_matches:
            return key, exact_matches, "exact"

        partial_matches = set()
        for alias, canonical_names in self.alias_index.items():
            if len(alias) > 2 and alias in key:
                partial_matches.update(canonical_names)

        if partial_matches:
            return key, partial_matches, "partial"

        return key, set(), "unknown"

    def map_column(self, column: str) -> dict:
        """Map one column and return its suggestion and review metadata."""
        key, matches, match_type = self._find_matches(column)

        if match_type == "unknown":
            return {
                "source_column": column,
                "suggested_column": key or str(column),
                "confidence": self.unknown_confidence,
                "match_type": "unknown",
                "review_required": True,
                "candidates": [],
            }

        if len(matches) > 1:
            return {
                "source_column": column,
                "suggested_column": None,
                "confidence": 0.0,
                "match_type": "ambiguous",
                "review_required": True,
                "candidates": sorted(matches),
            }

        target = next(iter(matches))
        confidence = (
            self.exact_confidence
            if match_type == "exact"
            else self.partial_confidence
        )

        return {
            "source_column": column,
            "suggested_column": target,
            "confidence": confidence,
            "match_type": match_type,
            "review_required": confidence < self.review_threshold,
            "candidates": [target],
        }

    def map_schema(self, columns) -> list[dict]:
        """Map a collection of dataset column names."""
        return [self.map_column(column) for column in columns]
