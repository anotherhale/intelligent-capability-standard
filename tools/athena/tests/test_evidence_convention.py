"""Enforces the evidence-record convention documented in ATHENA-ORCHESTRATION.md.

Decision: ZEUS-20261210T0308Z-ccb2b2. Remediations: ATH-AC-84, ATH-AC-86.

Every ATHENA-authored evidence record must bind itself to two distinct commits:

- ``Artifact SHA (remediated/reviewed)``: the artifact the record is about.
- ``Evidence base commit``: the commit whose tree the record's tests and probes
  actually ran on.

Keeping the two separate is what makes a record honest when it is committed
together with, or after, the artifact it describes. A single field cannot state
both facts, and an auditor who trusts it can run the suite at the wrong commit.

Review and verification records are excluded: their verdicts belong to independent
children and must not be edited to satisfy a formatting rule.

Assurance transcription records (``-ATHENA-ASSURANCE-``) carry both headers but may
name the same commit twice. A transcript of independent verdicts bound to one SHA has
no second tree, so requiring distinct commits would force the record to invent one.
The exemption is narrow: every other covered record must still name two distinct
commits, and a negative control pins that.
"""

import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = REPO_ROOT / "docs" / "planning" / "athena-evidence"
CONVENTION_START = "2026-12-10T0445Z"

ARTIFACT_RE = re.compile(
    r"^Artifact SHA \(remediated/reviewed\): ([0-9a-f]{40})$", re.MULTILINE
)
EVIDENCE_RE = re.compile(r"^Evidence base commit: ([0-9a-f]{40})$", re.MULTILINE)
NAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}T\d{4}Z)-ATHENA-")
ASSURANCE_RE = re.compile(r"-ATHENA-ASSURANCE-")


def commit_exists(sha):
    """True when ``sha`` names a commit present in this repository."""
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "cat-file", "-e", f"{sha}^{{commit}}"],
        capture_output=True,
    )
    return result.returncode == 0


def check_record(text, sha_is_commit=commit_exists, allow_same_commit=False):
    """Return the problems with one record's SHA headers (empty when valid).

    Both headers must name commits that exist in this repository and, unless
    ``allow_same_commit`` is set for an assurance transcription, they must name
    different commits: a record that reuses one SHA for both cannot state what was
    reviewed separately from where its evidence was produced.
    """
    problems = []
    artifacts = ARTIFACT_RE.findall(text)
    evidence = EVIDENCE_RE.findall(text)
    if len(artifacts) != 1:
        problems.append(
            "expected exactly one 'Artifact SHA (remediated/reviewed)' header, "
            f"found {len(artifacts)}"
        )
    if len(evidence) != 1:
        problems.append(
            f"expected exactly one 'Evidence base commit' header, found {len(evidence)}"
        )
    if len(artifacts) == 1 and not sha_is_commit(artifacts[0]):
        problems.append(
            f"artifact SHA {artifacts[0]} is not a commit in this repository"
        )
    if len(evidence) == 1 and not sha_is_commit(evidence[0]):
        problems.append(
            f"evidence base commit {evidence[0]} is not a commit in this repository"
        )
    if (
        not allow_same_commit
        and len(artifacts) == 1
        and len(evidence) == 1
        and artifacts[0] == evidence[0]
    ):
        problems.append(
            "artifact SHA and evidence base commit must name distinct commits"
        )
    return problems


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

    def test_records_carry_both_headers_and_a_real_evidence_base(self):
        for path in self._covered_records():
            with self.subTest(record=path.name):
                problems = check_record(
                    path.read_text(encoding="utf-8"),
                    allow_same_commit=bool(ASSURANCE_RE.search(path.name)),
                )
                self.assertEqual(problems, [], f"{path.name}: {problems}")

    # Negative controls run the same check on synthetic text, so a broken check
    # cannot pass vacuously.
    def test_check_rejects_missing_artifact_header(self):
        text = "Evidence base commit: " + "a" * 40 + "\n"
        problems = check_record(text, lambda _: True)
        self.assertTrue(any("Artifact SHA" in p for p in problems), problems)

    def test_check_rejects_missing_evidence_header(self):
        text = "Artifact SHA (remediated/reviewed): " + "a" * 40 + "\n"
        problems = check_record(text, lambda _: True)
        self.assertTrue(any("Evidence base commit" in p for p in problems), problems)

    def test_check_rejects_unknown_evidence_base_commit(self):
        text = (
            "Artifact SHA (remediated/reviewed): " + "a" * 40 + "\n"
            "Evidence base commit: " + "b" * 40 + "\n"
        )
        problems = check_record(text, lambda sha: sha == "a" * 40)
        self.assertTrue(any("not a commit" in p for p in problems), problems)

    def test_check_rejects_unknown_artifact_sha(self):
        text = (
            "Artifact SHA (remediated/reviewed): " + "a" * 40 + "\n"
            "Evidence base commit: " + "b" * 40 + "\n"
        )
        problems = check_record(text, lambda sha: sha == "b" * 40)
        self.assertTrue(
            any("artifact SHA" in p and "not a commit" in p for p in problems),
            problems,
        )

    def test_check_accepts_same_commit_when_explicitly_allowed(self):
        sha = "a" * 40
        text = (
            "Artifact SHA (remediated/reviewed): " + sha + "\n"
            "Evidence base commit: " + sha + "\n"
        )
        self.assertEqual(check_record(text, lambda _: True, allow_same_commit=True), [])

    def test_only_assurance_records_are_exempt_from_distinct_commits(self):
        self.assertTrue(ASSURANCE_RE.search("2026-12-10T1058Z-ATHENA-ASSURANCE-ATH-AC-85.md"))
        self.assertFalse(
            ASSURANCE_RE.search("2026-12-10T1035Z-ATHENA-REMEDIATION-ATH-AC-92-93-94.md")
        )

    def test_check_rejects_identical_artifact_and_evidence(self):
        sha = "a" * 40
        text = (
            "Artifact SHA (remediated/reviewed): " + sha + "\n"
            "Evidence base commit: " + sha + "\n"
        )
        problems = check_record(text, lambda _: True)
        self.assertTrue(any("distinct" in p for p in problems), problems)

    def test_check_rejects_duplicate_artifact_headers(self):
        line = "Artifact SHA (remediated/reviewed): " + "a" * 40 + "\n"
        text = line + line + "Evidence base commit: " + "b" * 40 + "\n"
        problems = check_record(text, lambda _: True)
        self.assertTrue(any("Artifact SHA" in p for p in problems), problems)

    def test_check_accepts_a_valid_record(self):
        text = (
            "Artifact SHA (remediated/reviewed): " + "a" * 40 + "\n"
            "Evidence base commit: " + "b" * 40 + "\n"
        )
        self.assertEqual(check_record(text, lambda _: True), [])


if __name__ == "__main__":
    unittest.main()
