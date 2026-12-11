"""Deterministic routing tests for the guarded T0/T1 fast path."""
import unittest
from companyos.orchestration import Orchestrator

class FastPathRoutingTest(unittest.TestCase):
    def test_short_informational_requests_use_fast_path(self):
        for request in ("What is dependency injection?", "Define idempotency.",
                        "Explain eventual consistency.", "Summarize the CAP theorem.",
                        "Translate hello to German."):
            with self.subTest(request=request):
                self.assertTrue(Orchestrator._is_t0_t1_fast_path(request))

    def test_actionable_or_sensitive_requests_use_full_pipeline(self):
        for request in ("Explain how to deploy this service.",
                        "What is the safest way to delete a production database?",
                        "Implement authentication.", "Explain password rotation.",
                        "What is the best investment?", "Explain " + ("x" * 510),
                        "Research the market for this product."):
            with self.subTest(request=request):
                self.assertFalse(Orchestrator._is_t0_t1_fast_path(request))

if __name__ == "__main__":
    unittest.main()
