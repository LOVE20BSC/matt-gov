import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_doc_payloads


class DocPayloadsTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.docs = self.root / "docs"
        self.src = self.root / "src"
        self.docs.mkdir()
        self.src.mkdir()

    def write_src(self, text, name="Errors.sol"):
        (self.src / name).write_text(text)

    def write_doc(self, text, name="spec.md"):
        path = self.docs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def check(self):
        return check_doc_payloads.check([self.docs], [self.src])

    def messages(self):
        _, violations, _, _ = self.check()
        return [message for _, _, message in violations]

    def test_declared_payload_matches(self):
        self.write_src("interface IErrors { error TooLong(uint256 length, uint256 maxLength); }")
        self.write_doc("`TooLong(uint256 length, uint256 maxLength)` 与声明一致。")
        errors, violations, payload_refs, _ = self.check()
        self.assertEqual(len(errors), 1)
        self.assertEqual(violations, [])
        self.assertEqual(payload_refs, 1)

    def test_payload_mismatch_fails(self):
        self.write_src("interface IErrors { error TooLong(uint256 length, uint256 maxLength); }")
        self.write_doc("`TooLong(uint256 length, uint256 max)` 参数名漂移。")
        messages = self.messages()
        self.assertEqual(len(messages), 1)
        self.assertIn("does not match declaration", messages[0])

    def test_undeclared_inline_error_reference_fails(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("旧机制回滚 `VerifierNotRanked(uint256 verifierId, uint256 round)`。")
        messages = self.messages()
        self.assertEqual(len(messages), 1)
        self.assertIn("names no declared error or identifier", messages[0])

    def test_oz_and_historical_allowlist_passes(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc(
            "透传 OZ `ERC721NonexistentToken(0)`、`SafeERC20FailedOperation(address)`、"
            "内置 `Panic(0x11)` 与已删除的 `SenderNotDelegateOwner()` 不作协议错误引用。"
        )
        self.assertEqual(self.messages(), [])

    def test_fenced_code_block_is_not_scanned(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("```text\nZZNotARealError(1)\n```\n")
        self.assertEqual(self.messages(), [])

    def test_changes_and_adr_are_skipped(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("`ZZNotARealError(1)`\n", "specs/CHANGES-core.md")
        self.write_doc("`ZZNotARealError(1)`\n", "adr/0001-decision.md")
        self.assertEqual(self.messages(), [])

    def test_uppercase_getter_is_not_an_error_reference(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("`VOTE_ADDRESS()` 与 `GROUP_ACTION_EXECUTOR_ADDRESS()` 是冻结 getter。")
        self.assertEqual(self.messages(), [])

    def test_declared_non_error_identifiers_pass(self):
        self.write_src(
            "interface IErrors { error RealError(uint256 value); }\n"
            "struct GroupServiceCreationParams { address actionTokenAddress; }\n"
            "interface IGroupActionExecutor {}\n"
            "library GroupActionRewards {}\n"
            "interface IEvents { event GroupActionCreated(); }\n"
        )
        self.write_doc(
            "`GroupServiceCreationParams(...)`、`IGroupActionExecutor(...)`、`GroupActionRewards`、`GroupActionCreated`。"
        )
        self.assertEqual(self.messages(), [])

    def test_bare_names_without_parentheses_are_ignored(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("`VerifierNotRanked` 作为裸名不按引用检查。")
        self.assertEqual(self.messages(), [])

    def run_main(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return check_doc_payloads.main([str(self.docs), str(self.src)])

    def test_main_exit_code_reports_undeclared_reference(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("`ZZNotARealError(1)`\n")
        self.assertEqual(self.run_main(), 1)

    def test_main_exit_code_zero_when_clean(self):
        self.write_src("interface IErrors { error RealError(uint256 value); }")
        self.write_doc("`RealError(uint256 value)`\n")
        self.assertEqual(self.run_main(), 0)

    def test_default_scan_checks_moved_contract_specs(self):
        for directory in ("matt-gov/docs", "core/docs/specs", "action/docs/specs", "group-chat/docs/specs"):
            (self.root / directory).mkdir(parents=True)
        src = self.root / "action/src"
        src.mkdir()
        (src / "Errors.sol").write_text("interface IErrors { error RealError(uint256 value); }")
        spec = self.root / "action/docs/specs/executor.md"
        spec.write_text("`RealError(uint256 staleName)`\n")
        script = self.root / "matt-gov/script/check_doc_payloads.py"
        output = io.StringIO()
        with patch.object(check_doc_payloads, "__file__", str(script)), contextlib.redirect_stdout(output):
            self.assertEqual(check_doc_payloads.main([]), 1)
        self.assertIn("executor.md:1: RealError(uint256 staleName) does not match", output.getvalue())


if __name__ == "__main__":
    unittest.main()
