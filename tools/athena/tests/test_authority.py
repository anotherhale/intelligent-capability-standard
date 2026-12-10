import tempfile
import unittest
from pathlib import Path

from athena.authority import (
    CLAIM_CLASSES,
    AuthorityGuard,
    Authorization,
)
from athena.errors import AuthorityViolation
from athena.tests import make_config


class MergeAuthorityTests(unittest.TestCase):
    def test_no_standing_merge_authority_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp))
        guard = AuthorityGuard(config)
        with self.assertRaises(AuthorityViolation):
            guard.assert_merge_allowed(None)

    def test_merge_denied_even_with_authorization_when_od10_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp))
        guard = AuthorityGuard(config)
        authorization = Authorization(
            authority_id="owner-1",
            granted_by="repository owner",
            scope=("merge",),
            complete=True,
            reference="owner comment 2026-12-08",
        )
        with self.assertRaises(AuthorityViolation):
            guard.assert_merge_allowed(authorization)

    def test_merge_denied_when_authorization_is_incomplete(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp), merge_authority=True)
        guard = AuthorityGuard(config)
        authorization = Authorization(
            authority_id="owner-1",
            granted_by="repository owner",
            scope=("merge",),
            complete=False,
        )
        with self.assertRaises(AuthorityViolation):
            guard.assert_merge_allowed(authorization)

    def test_merge_allowed_only_with_explicit_owner_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = make_config(Path(tmp), merge_authority=True)
        guard = AuthorityGuard(config)
        authorization = Authorization(
            authority_id="owner-1",
            granted_by="repository owner",
            scope=("merge",),
            complete=True,
            reference="owner decision OD-11",
        )
        guard.assert_merge_allowed(authorization)


class ProtectedPathTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config = make_config(Path(self.tmp.name))
        self.guard = AuthorityGuard(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def test_constitution_is_outside_autonomous_authority(self):
        with self.assertRaises(AuthorityViolation):
            self.guard.assert_paths_allowed(["docs/constitution/IEC-CONSTITUTION.md"])

    def test_branch_protection_and_workflows_are_protected(self):
        for path in (".github/workflows/ci.yml", "CODEOWNERS", ".athena/config.json"):
            with self.assertRaises(AuthorityViolation):
                self.guard.assert_paths_allowed([path])

    def test_ordinary_source_paths_are_allowed(self):
        self.guard.assert_paths_allowed(
            ["tools/athena/uow.py", "docs/planning/ATHENA-ORCHESTRATION.md"]
        )

    def test_athena_durable_state_is_not_a_normative_artifact(self):
        self.guard.assert_paths_allowed([".athena/state/CURRENT.json"])

    def test_dot_prefixed_and_traversal_paths_are_denied(self):
        for path in (
            "./docs/specifications/ICS-1.md",
            "docs/./specifications/ICS-1.md",
            "tools/../schemas/capability.schema.json",
            "docs//specifications/ICS-1.md",
        ):
            with self.assertRaises(AuthorityViolation):
                self.guard.assert_paths_allowed([path])

    def test_absolute_paths_under_protected_dirs_are_denied(self):
        protected = self.config.repo_root / "docs" / "specifications" / "ICS-1.md"
        with self.assertRaises(AuthorityViolation):
            self.guard.assert_paths_allowed([str(protected)])

    def test_protected_path_matching_is_case_insensitive(self):
        for path in (
            "Docs/ADR/0001-example.md",
            "DOCS/SPECIFICATIONS/ICS-1.md",
            "Schemas/capability.schema.json",
        ):
            with self.assertRaises(AuthorityViolation, msg=path):
                self.guard.assert_paths_allowed([path])

    def test_relative_paths_are_resolved_against_the_repository_root(self):
        # THEMIS F10: a traversal relative path normalised to "../docs/adr" and
        # evaded the prefix screen instead of being rejected.
        for path in (
            "../docs/adr/0001-example.md",
            "tools/../../schemas/capability.schema.json",
            "../../etc/passwd",
        ):
            with self.subTest(path=path):
                with self.assertRaises(AuthorityViolation):
                    self.guard.assert_paths_allowed([path])

    def test_normative_artifact_directories_are_protected(self):
        for path in (
            "docs/ontology/capability-ontology.md",
            "docs/taxonomy/dimensions.md",
            "conformance/levels.json",
            "catalog/entries/capability.json",
            "schemas/capability.schema.json",
            "docs/planning/OWNER-DECISIONS.md",
        ):
            with self.assertRaises(AuthorityViolation):
                self.guard.assert_paths_allowed([path])



class IndependentReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.guard = AuthorityGuard(make_config(Path(self.tmp.name)))

    def tearDown(self):
        self.tmp.cleanup()

    def test_implementer_cannot_approve_own_work(self):
        with self.assertRaises(AuthorityViolation):
            self.guard.assert_independent_review(
                "hephaestus-engineering",
                "hephaestus-engineering",
                "abc123",
                "abc123",
            )

    def test_only_themis_reviews(self):
        with self.assertRaises(AuthorityViolation):
            self.guard.assert_independent_review(
                "hephaestus-engineering", "apollo-verification", "abc123", "abc123"
            )

    def test_changed_artifact_invalidates_review(self):
        with self.assertRaises(AuthorityViolation):
            self.guard.assert_independent_review(
                "hephaestus-engineering", "themis-independent-pr-review", "abc123", "def456"
            )

    def test_valid_review_is_accepted(self):
        self.guard.assert_independent_review(
            "hephaestus-engineering", "themis-independent-pr-review", "abc123", "abc123"
        )

    def test_iterable_implementers_are_honoured(self):
        self.guard.assert_independent_review(
            ["hephaestus-engineering", "metis-planning"],
            "themis-independent-pr-review",
            "abc123",
            "abc123",
        )
        with self.assertRaises(AuthorityViolation):
            self.guard.assert_independent_review(
                ["hephaestus-engineering", "themis-independent-pr-review"],
                "themis-independent-pr-review",
                "abc123",
                "abc123",
            )


class ClaimClassTests(unittest.TestCase):
    def test_claim_classes_are_distinct(self):
        expected = {
            "RECOMMENDATION",
            "RESEARCH_FINDING",
            "IMPLEMENTATION_PROPOSAL",
            "OWNER_DECISION",
            "VERIFIED_IMPLEMENTATION",
            "AUTHORIZED_INTEGRATION",
        }
        self.assertEqual(set(CLAIM_CLASSES), expected)


if __name__ == "__main__":
    unittest.main()
