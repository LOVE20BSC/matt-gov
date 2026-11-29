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
                }
            ],
        }
        self.json_path.write_text(json.dumps(self.catalog))
        self.md_path.write_text(check_errors.render_md(self.catalog))

    def test_unchanged_snapshot_passes_cleanly(self):
        violations = []
        self.assertIsNone(check_errors.check_catalog(self.catalog, violations))
        self.assertEqual(violations, [])

    def test_saved_catalog_that_still_records_revert_sites_fails(self):
        saved = copy.deepcopy(self.catalog)
        saved["errors"][0]["revert_sites"] = ["core/src/Phase.sol:99"]
        self.json_path.write_text(json.dumps(saved))

        violations = []
        check_errors.check_catalog(self.catalog, violations)
        self.assertTrue(any("still records revert sites" in v for v in violations))

    def test_drift_in_signature_or_selector_fails(self):
        for field, value in (("signature", "RoundNotStarted(uint256)"), ("selector", "0x87654321")):
            with self.subTest(field=field):
                current = copy.deepcopy(self.catalog)
                current["errors"][0][field] = value
                violations = []
                check_errors.check_catalog(current, violations)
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

    def test_generated_artifacts_carry_no_revert_sites(self):
        declarations = [
            {
                "repo": "core",
                "signature": "RoundNotStarted()",
                "interface": "IPhaseErrors",
                "file": "core/src/interfaces/IPhase.sol",
                "revert_sites": ["core/src/Phase.sol:20"],
            }
        ]
        with patch.object(check_errors, "selector_of", return_value="0x22345678"):
            catalog = check_errors.build_catalog(declarations)

        self.assertNotIn("revert_sites", catalog["errors"][0])
        markdown = check_errors.render_md(catalog)
        self.assertNotIn("revert sites", markdown)
        self.assertIn("--sites", markdown)

    def test_render_sites_merges_and_sorts_locations(self):
        declarations = [
            {"repo": "core", "signature": "RoundNotStarted()", "revert_sites": ["core/src/Phase.sol:35"]},
            {"repo": "core", "signature": "RoundNotStarted()", "revert_sites": ["core/src/Phase.sol:20"]},
            {"repo": "action", "signature": "ZeroAmount()", "revert_sites": ["action/src/A.sol:1"]},
        ]
        rendered = check_errors.render_sites(declarations)

        self.assertIn("| repo | signature | revert sites |", rendered)
        self.assertIn("`core/src/Phase.sol:20`, `core/src/Phase.sol:35`", rendered)
        self.assertLess(rendered.index("action"), rendered.index("core"))

    def test_source_error_without_revert_is_still_a_violation(self):
        source = self.root / "core/src/interfaces"
        source.mkdir(parents=True)
        (source / "IPhase.sol").write_text("interface IPhaseErrors { error RoundNotStarted(); }\n")
        _, violations, _ = check_errors.collect()
        self.assertTrue(any("has no matching revert site" in violation for violation in violations))


if __name__ == "__main__":
    unittest.main()
