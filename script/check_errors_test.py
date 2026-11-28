import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_errors


class ErrorCatalogTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.json_path = self.root / "errors.json"
        self.md_path = self.root / "errors.md"
        paths = patch.multiple(check_errors, ROOT=self.root, JSON_PATH=self.json_path, MD_PATH=self.md_path)
        paths.start()
        self.addCleanup(paths.stop)

        self.catalog = {
            "summary": {"declarations": 1, "unique_signatures": 1},
            "errors": [
                {
                    "repo": "core",
                    "signature": "RoundNotStarted()",
                    "selector": "0x22345678",
                    "interfaces": ["IPhaseErrors"],
                    "files": ["core/src/interfaces/IPhase.sol"],
                    "declarations": 1,
                    "revert_sites": ["core/src/Phase.sol:20", "core/src/Phase.sol:35"],
                }
            ],
        }
        self.json_path.write_text(json.dumps(self.catalog))
        self.md_path.write_text(check_errors.render_md(self.catalog))

    def test_unchanged_snapshot_passes_without_warning(self):
        violations = []
        self.assertEqual(check_errors.check_catalog(self.catalog, violations), [])
        self.assertEqual(violations, [])

    def test_moved_and_combined_revert_sites_only_warn(self):
        current = copy.deepcopy(self.catalog)
        current["errors"][0]["revert_sites"] = ["core/src/Phase.sol:28"]

        violations = []
        warnings = check_errors.check_catalog(current, violations)

        self.assertEqual(violations, [])
        self.assertEqual(len(warnings), 1)
        self.assertIn("1 catalog entries", warnings[0])

    def test_drift_in_signature_or_selector_fails(self):
        for field, value in (("signature", "RoundNotStarted(uint256)"), ("selector", "0x87654321")):
            with self.subTest(field=field):
                current = copy.deepcopy(self.catalog)
                current["errors"][0][field] = value
                violations = []
                self.assertEqual(check_errors.check_catalog(current, violations), [])
                self.assertTrue(any("declaration or selector drift" in violation for violation in violations))

    def test_markdown_must_match_saved_json(self):
        self.md_path.write_text("incorrect catalog")
        violations = []
        check_errors.check_catalog(self.catalog, violations)
        self.assertTrue(any("does not match" in violation for violation in violations))

    def test_invalid_json_fails(self):
        self.json_path.write_text("{")
        violations = []
        check_errors.check_catalog(self.catalog, violations)
        self.assertTrue(any("invalid JSON" in violation for violation in violations))

    def test_source_error_without_revert_is_still_a_violation(self):
        source = self.root / "core/src/interfaces"
        source.mkdir(parents=True)
        (source / "IPhase.sol").write_text("interface IPhaseErrors { error RoundNotStarted(); }\n")
        _, violations, _ = check_errors.collect()
        self.assertTrue(any("has no matching revert site" in violation for violation in violations))


if __name__ == "__main__":
    unittest.main()
