#!/usr/bin/env python3
"""Run offline regression tests and emit JSON plus Markdown evidence."""
from __future__ import annotations
import argparse, json, sys, unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from creative_loop import final_gate, funnel_resolution, compare_dna


def dna(jtbd="stay dry", hook="Stay dry"):
    return {"creative_id": "c", "funnel": "TOFU", "awareness": "problem_aware", "primary_jtbd": jtbd, "maslow": "safety", "persuasion": "authority", "behavioural_principle": "loss_aversion", "proof_type": "demonstration", "message_angle": "problem", "visual_pattern": "hero", "cta_role": "explore", "hook": hook}

def identity(status="sufficient"):
    return {"product_identity_id": "p-1", "source_page_url": "https://example.test/p", "canonical_product_url": "https://example.test/p", "product_title": "Product", "reference_assets": [{"source_url": "https://example.test/a.png", "approved": True}], "evidence_status": status}

def brief(): return {"approved": True, "product_identity_id": "p-1", "creative_dna": dna(), "claim_evidence": ["https://example.test/p"]}
def gen(attempt="c-1-attempt-01"): return {"attempt_id": attempt, "output_path": "outputs/c-1-attempt-01.png"}
def report(verdict="pass", confidence=.9, critical=None): return {"verdict": verdict, "confidence": confidence, "critical_mismatches": critical or [], "repairability": "prompt_repairable"}

class Regression(unittest.TestCase):
    def test_funnel_resolution(self): self.assertEqual(funnel_resolution("purchase", offer_present=True)["funnel_stage"], "BOFU")
    def test_awareness_is_not_funnel(self): self.assertEqual(dna()["awareness"], "problem_aware")
    def test_duplicate_hook(self): self.assertTrue(compare_dna(dna(hook="keep dry today"), dna(jtbd="new job", hook="keep dry today"))["duplicate"])
    def test_duplicate_jtbd(self): self.assertIn("duplicate_primary_jtbd", compare_dna(dna(), dna())["reasons"])
    def test_product_missing(self): self.assertEqual(final_gate(brief(), identity("insufficient"), gen(), report())["status"], "blocked_product_identity")
    def test_wrong_model(self): self.assertEqual(final_gate(brief(), identity(), gen(), report(critical=["wrong_product_identity"]))["status"], "blocked_verification")
    def test_wrong_colour(self): self.assertEqual(final_gate(brief(), identity(), gen(), report(critical=["wrong_variant_colour"]))["status"], "blocked_verification")
    def test_altered_silhouette(self): self.assertEqual(final_gate(brief(), identity(), gen(), report(critical=["altered_silhouette"]))["status"], "blocked_verification")
    def test_wrong_logo(self): self.assertEqual(final_gate(brief(), identity(), gen(), report(critical=["wrong_logo"]))["status"], "blocked_verification")
    def test_correct_product(self): self.assertEqual(final_gate(brief(), identity(), gen(), report())["status"], "approved")
    def test_unsupported_reference(self): self.assertFalse(final_gate(brief(), identity(), gen(), report(), backend_supports_reference=False)["live_ready"])
    def test_verifier_unavailable(self): self.assertEqual(final_gate(brief(), identity(), gen(), report("manual_review"))["status"], "approved_with_manual_check")
    def test_retry_exhaustion(self): self.assertEqual(final_gate(brief(), identity(), gen(), report("fail", .2), attempt_count=3)["status"], "failed_max_retries")
    def test_claim_failure(self): self.assertEqual(final_gate(brief(), identity(), gen(), report(critical=["unsupported_claim"]))["status"], "blocked_policy")

def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--output", default="test-results"); args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Regression); result = unittest.TextTestRunner(verbosity=2).run(suite)
    out = ROOT / args.output; out.mkdir(parents=True, exist_ok=True)
    payload = {"generated_at": datetime.now(timezone.utc).isoformat(), "passed": result.testsRun - len(result.failures) - len(result.errors), "failed": len(result.failures) + len(result.errors), "skipped": len(result.skipped), "success": result.wasSuccessful()}
    (out / "report.json").write_text(json.dumps(payload, indent=2) + "\n")
    (out / "report.md").write_text("# Regression Test Report\n\n| Passed | Failed | Skipped | Result |\n|---:|---:|---:|---|\n| {passed} | {failed} | {skipped} | {success} |\n".format(**payload))
    raise SystemExit(0 if result.wasSuccessful() else 1)
if __name__ == "__main__": main()
