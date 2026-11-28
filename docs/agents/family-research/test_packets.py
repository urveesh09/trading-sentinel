"""Identity/coverage regressions; these do not pretend to judge research quality."""
import copy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from check_agents import check_configuration, validate_packets


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "proposal.md").write_text("saved causal proposal", encoding="utf-8")
        digest = sha256((self.root / "proposal.md").read_bytes()).hexdigest()
        family = dict(id="EN546", question="Shared risk?", mechanism="Bound all commitments",
                      nearest_prior=["EN201"], difference="One session boundary",
                      data_support="Synthetic commitments; not market evidence",
                      contrasts=["full", "half"], falsification="Overcommitment",
                      evidence=["synthetic risk ledger witness"])
        self.proposal = dict(document="proposal.md", document_sha256=digest,
                             wallet_rupees=30000, session_loss_rupees=10000,
                             risk_scope="shared_session", candidate_fixed_ticket_cap_rupees=None,
                             families=[family])
        self.review = dict(proposal_document_sha256=digest, qualified_profit=False,
                           families=[dict(id="EN546", verdict="PROCEED_PILOT",
                                          reason="Bounded commitment diagnostic",
                                          checked_evidence=["effective risk consumer"],
                                          unchecked=["market edge"], next_action="Run witness")])

    def check(self):
        proposal = self.root / "packet.json"
        review = self.root / "review.json"
        proposal.write_text(json.dumps(self.proposal), encoding="utf-8")
        review.write_text(json.dumps(self.review), encoding="utf-8")
        return validate_packets(proposal, review)

    def test_valid_pilot_does_not_claim_semantic_review(self):
        result = self.check()
        self.assertEqual(result["families"], 1)
        self.assertFalse(result["semantic_review"])

    def test_changed_document_invalidates_packet(self):
        (self.root / "proposal.md").write_text("changed rules", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Stale proposal"):
            self.check()

    def test_review_cannot_bind_old_hash(self):
        self.review["proposal_document_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "different proposal"):
            self.check()

    def test_review_cannot_omit_family(self):
        another = copy.deepcopy(self.proposal["families"][0])
        another["id"] = "EN547"
        self.proposal["families"].append(another)
        with self.assertRaisesRegex(ValueError, "omits"):
            self.check()

    def test_duplicate_ids_rejected(self):
        self.proposal["families"].append(copy.deepcopy(self.proposal["families"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.check()

    def test_legacy_ticket_cap_cannot_be_candidate_default(self):
        self.proposal["candidate_fixed_ticket_cap_rupees"] = 2500
        with self.assertRaisesRegex(ValueError, "ticket cap"):
            self.check()

    def test_per_source_risk_is_not_shared(self):
        self.proposal["risk_scope"] = "per_source"
        with self.assertRaisesRegex(ValueError, "shared"):
            self.check()

    def test_unknown_verdict_rejected(self):
        self.review["families"][0]["verdict"] = "GUARANTEED_SUCCESSOR"
        with self.assertRaisesRegex(ValueError, "Unknown verdict"):
            self.check()

    def test_profit_claim_rejected(self):
        self.review["qualified_profit"] = True
        with self.assertRaisesRegex(ValueError, "profit qualification"):
            self.check()

    def test_all_declared_dispositions_supported(self):
        for verdict in ("RETIRE", "DATA_BLOCKED", "ALIAS_REUSE", "SUPPORT_BLOCKED",
                        "PROCEED_RESEARCH", "REVISE"):
            self.review["families"][0]["verdict"] = verdict
            self.check()

    def test_install_refuses_conflict_before_writing_any_agent(self):
        cache = self.root / "models.json"
        cache.write_text(json.dumps({"models": [
            {"slug": model, "supported_reasoning_levels": [{"effort": "high"}]}
            for model in ("gpt-6.1-sol", "gpt-6.2-astra", "gpt-6.2-sol")]}), encoding="utf-8")
        personal = self.root / "agents"
        personal.mkdir()
        (personal / "family-verifier.toml").write_text("existing unrelated content")
        with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
            check_configuration(personal, cache, True)
        self.assertFalse((personal / "family-planner.toml").exists())
        self.assertEqual((personal / "family-verifier.toml").read_text(),
                         "existing unrelated content")

    def test_install_is_exact_idempotent_and_preserves_other_roles(self):
        cache = self.root / "models.json"
        cache.write_text(json.dumps({"models": [
            {"slug": model, "supported_reasoning_levels": [{"effort": "high"}]}
            for model in ("gpt-6.1-sol", "gpt-6.2-astra", "gpt-6.2-sol")]}), encoding="utf-8")
        personal = self.root / "agents"
        personal.mkdir()
        other = personal / "another-role.toml"
        other.write_text("do not change")
        first = check_configuration(personal, cache, True)
        second = check_configuration(personal, cache, True)
        self.assertEqual(first, second)
        self.assertTrue(all(row["personal_installed_exact"] for row in first))
        self.assertEqual(other.read_text(), "do not change")

    def test_model_without_high_effort_is_rejected_without_install(self):
        cache = self.root / "models.json"
        cache.write_text(json.dumps({"models": [
            {"slug": model, "supported_reasoning_levels": [{"effort": "low"}]}
            for model in ("gpt-6.1-sol", "gpt-6.2-astra", "gpt-6.2-sol")]}), encoding="utf-8")
        personal = self.root / "agents"
        with self.assertRaisesRegex(ValueError, "High effort unsupported"):
            check_configuration(personal, cache, True)
        self.assertFalse(personal.exists())


if __name__ == "__main__":
    unittest.main()
