import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_naming


class NamingTest(unittest.TestCase):
    def violations(self, source, repo="core"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "Queries.sol"
            path.write_text(source)
            with patch.object(check_naming, "ROOT", root):
                return check_naming.check([check_naming.File(path, repo)])

    def test_predicate_prefix_applies_to_queries_only(self):
        violations = self.violations("""
            library Members {
                function registerMembership(uint256 memberId) external returns (bool firstMember) {}
                function clearMembership(uint256 memberId) public returns (bool) {}
                function membership(uint256 memberId) external view returns (bool joined) {}
                function eligible(uint256 memberId) public pure returns (bool) {}
                function hasMembership(uint256 memberId) external view returns (bool) {}
                function activated() external view returns (bool) {}
            }
        """)
        self.assertEqual(
            {(v["rule"], v["symbol"]) for v in violations},
            {("N04", "membership"), ("N04", "eligible")},
        )

    def test_by_key_accepts_parameter_struct_fields(self):
        self.assertEqual(self.violations("""
            struct GlobalPage { uint256 round; }
            library Queries {
                struct Page { uint256 requestedRound; }
                function entriesByRound(Page memory page) external {}
                function globalEntriesByRound(GlobalPage memory page) external {}
                function qualifiedEntriesByRound(Queries.Page memory page) external {}
                function directEntriesByRound(uint256 round) external {}
            }
        """), [])

    def test_by_key_rejects_unrelated_struct_fields(self):
        violations = self.violations("""
            struct Page { uint256 round; }
            library Other {
                struct Filter { uint256 round; }
            }
            library Queries {
                struct Page { uint256 offset; }
                struct Filter { uint256 limit; }
                function entriesByRound(Page memory page) external {}
                function filteredEntriesByRound(Filter memory filter) external {}
                function qualifiedEntriesByRound(Other.Filter memory filter) external {}
                function entriesBySenderId(uint256 targetSenderId) external {}
            }
        """)
        self.assertEqual(
            {(v["rule"], v["symbol"]) for v in violations},
            {("N05", "entriesByRound"), ("N05", "filteredEntriesByRound"), ("N05", "entriesBySenderId")},
        )

    def test_total_prefix_is_not_rejected_by_scope_keys(self):
        source = """
            interface IGroupActionExecutor {
                function totalGeneratedActionRewardByVerifierId(uint256 verifierId) external view returns (uint256);
                function totalGeneratedActionRewardAttributionByProviderId(uint256 providerId) external view returns (uint256);
                function totalGeneratedActionRewardByActionId(uint256 actionId, uint256 verifierId) external view returns (uint256);
                function totalProposalRewardByVerifierId(uint256 proposalId, uint256 verifierId) external view returns (uint256);
            }
            contract GroupActionExecutor {
                function totalGeneratedActionRewardByVerifierId(uint256 verifierId) external view returns (uint256) {}
                function totalWeightByVerifierId(uint256 verifierId) external view returns (uint256) {}
                function totalGeneratedActionRewardByActionId(uint256 actionId, uint256 verifierId) external view returns (uint256) {}
                function totalProposalRewardByVerifierId(uint256 proposalId, uint256 verifierId) external view returns (uint256) {}
            }
        """
        self.assertEqual(self.violations(source, repo="action"), [])


if __name__ == "__main__":
    unittest.main()
