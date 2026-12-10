"""Enforces the evidence-record convention documented in ATHENA-ORCHESTRATION.md.

Decision: ZEUS-20261210T0308Z-ccb2b2. Remediation: ATH-AC-84.

ATHENA-authored evidence records produced from the convention's adoption onward must
bind themselves to the exact artifact SHA their evidence was produced against, so an
auditor reading one record alone can locate the artifact it describes. Review and
verification records are excluded: their verdicts belong to independent children and
must not be edited to satisfy a formatting rule.
"""

import re
import unittest
from pathlib import Path

EVIDENCE_DIR = (
    Path(__file__).resolve().parents[3] / "docs" / "planning" / "athena-evidence"
)
CONVENTION_START = "2026-12-10T0445Z"
HEADER_RE = re.compile(
    r"^Artifact SHA \(evidence produced against\): ([0-9a-f]{40})$", re.MULTILINE
)
NAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{4}Z)-ATHENA-")


class AthenaEvidenceHeaderTests(unittest.TestCase):
    def _covered_records(self):
        for path in sorted(EVIDENCE_DIR.glob("*.md")):
            match = NAME_RE.match(path.name)
            if match and match.group(1) >= CONVENTION_START:
                yield path

    def test_evidence_directory_exists(self):
        self.assertTrue(EVIDENCE_DIR.is_dir(), f"missing {EVIDENCE_DIR}")

    def test_covered_records_exist(self):
        self.assertTrue(
            list(self._covered_records()),
            "expected at least one ATHENA evidence record under the convention",
        )

    def test_athena_records_carry_artifact_sha_header(self):
        for path in self._covered_records():
            with self.subTest(record=path.name):
                self.assertRegex(
                    path.read_text(encoding="utf-8"),
                    HEADER_RE,
                    f"{path.name} lacks an 'Artifact SHA (evidence produced against)' header",
                )

    def test_header_carries_exactly_one_full_lowercase_sha(self):
        for path in self._covered_records():
            with self.subTest(record=path.name):
                values = HEADER_RE.findall(path.read_text(encoding="utf-8"))
                self.assertEqual(
                    len(values), 1, f"{path.name} must carry exactly one header"
                )
                self.assertEqual(len(values[0]), 40)
                self.assertEqual(values[0], values[0].lower())


if __name__ == "__main__":
    unittest.main()
