#!/usr/bin/env python3
"""Check that error payloads and error names quoted in docs match `src`.

Rules from error-standards 3 (naming) and 4 (payload):

1. A doc may quote an error with its full field list, e.g.
   `DescriptionTooLong(uint256 length, uint256 maxLength)`. The types and the
   parameter names must match the declaration in `src` byte for byte.
2. Renaming a parameter is an ABI change (`inputs[].name`), so it must land on
   both sides in the same commit. This script is the gate for the doc side.
3. An inline-code reference of the form `CamelCase(...)` must name something
   the peer `src` trees declare: an error (payload checked by rule 1) or a
   non-error identifier (contract/interface/library/struct/enum/event/type/
   function). A reference that names none of them is reported as an undeclared
   protocol error — this is the rule that catches docs that keep quoting errors
   deleted from the code. OZ/standard names, Solidity builtins, naming-pattern
   exemplars and explicitly historical (deleted) names are allowlisted below.

Scope: payload refs that spell out `<type> <name>` pairs are checked everywhere;
name-existence refs are checked in inline code spans only (fenced code blocks,
`docs/specs/CHANGES-*.md` and `docs/adr/**` are historical records and are
skipped).

Usage:
    ./script/check_doc_payloads.py                 # Matt-Gov docs and peer contract specs
    ./script/check_doc_payloads.py docs ../core/src ../action/src

Exit code 0 when clean, 1 when a payload/parameter name differs or an inline
reference names no declared protocol identifier.
"""

import pathlib
import re
import sys

DEFAULT_SRC = ("core/src", "action/src", "group-chat/src")
DEFAULT_DOCS = ("matt-gov/docs", "core/docs/specs", "action/docs/specs", "group-chat/docs/specs")
SKIP_DOC_GLOBS = ("specs/CHANGES-*.md",)
SKIP_DOC_DIRS = {"adr"}

DECL = re.compile(r"\berror\s+(\w+)\s*\(([^)]*)\)")
# Every non-error declaration shape that may legitimately appear as a call in
# docs: type constructors/casts (`IPhase(...)`), library/struct references,
# event-like identifiers and uppercase getters/constants are handled separately.
TYPE_DECL = re.compile(r"\b(?:contract|interface|library|struct|enum|type)\s+(\w+)")
EVENT_DECL = re.compile(r"\bevent\s+(\w+)\s*\(")
FUNCTION_DECL = re.compile(r"\bfunction\s+(\w+)\s*\(")
REF = re.compile(r"\b([A-Z]\w+)\(([^()\n]*)\)")
INLINE_SPAN = re.compile(r"`([^`\n]+)`")
CALL_IN_SPAN = re.compile(r"(?<![A-Za-z0-9_.*])([A-Z][A-Za-z0-9_]*)\s*\(")
PAIR = re.compile(r"^([A-Za-z_][\w\[\]\.]*)\s+([a-z_]\w*)$")
UPPER_SNAKE = re.compile(r"^[A-Z][A-Z0-9_]*$")

# Names that are not protocol errors but appear in inline-code call form.
# Keep this list explicit: adding a name is a review decision, not a wildcard.
ALLOWLIST = {
    # OpenZeppelin / ERC standard errors and builtins, rethrown or translated by
    # the protocol; the namespace belongs to the dependency, not to our `src`.
    "ERC20InsufficientAllowance": "OZ ERC20 standard error",
    "ERC20InsufficientBalance": "OZ ERC20 standard error",
    "ERC20InvalidApprover": "OZ ERC20 standard error",
    "ERC20InvalidReceiver": "OZ ERC20 standard error",
    "ERC20InvalidSender": "OZ ERC20 standard error",
    "ERC20InvalidSpender": "OZ ERC20 standard error",
    "ERC721IncorrectOwner": "OZ ERC721 standard error",
    "ERC721InsufficientApproval": "OZ ERC721 standard error",
    "ERC721InvalidApprover": "OZ ERC721 standard error",
    "ERC721InvalidOperator": "OZ ERC721 standard error",
    "ERC721InvalidOwner": "OZ ERC721 standard error",
    "ERC721InvalidReceiver": "OZ ERC721 standard error",
    "ERC721InvalidSender": "OZ ERC721 standard error",
    "ERC721NonexistentToken": "OZ ERC721 standard error",
    "SafeERC20FailedOperation": "OZ SafeERC20 standard error",
    "ReentrancyGuardReentrantCall": "OZ ReentrancyGuard standard error",
    "Panic": "Solidity builtin Panic(uint256)",
    "Error": "Solidity builtin Error(string)",
    # Naming-pattern exemplars in the standards (not protocol declarations).
    "InvalidFeeSettlementRatio": "error-standards naming-table example",
    "NotContract": "`*NotContract` wildcard pattern in standards",
    # Ledger shorthands used in core stake formulas for totalGovPowerAdded /
    # totalGovPowerRemoved.
    "Added": "core stake ledger shorthand",
    "Removed": "core stake ledger shorthand",
    # Historical (deleted) names that the specs keep as negative declarations.
    "InvalidMemberId": "core stake spec: Stake does not declare it (negative list)",
    "SenderNotMemberOwner": "group-chat deleted delegation error (negative list)",
    "SenderNotDelegateOwner": "group-chat deleted delegation error (negative list)",
    "DelegateIsSelfGroup": "group-chat deleted delegation error (negative list)",
    "DelegateNotAcceptingNewDelegations": "group-chat deleted delegation error (negative list)",
}


def params(body):
    """Parse `uint256 length, uint256 maxLength` into (type, name) pairs."""
    out = []
    for item in body.split(","):
        item = item.strip()
        if not item:
            continue
        match = PAIR.match(item)
        if not match:
            return None
        out.append((match.group(1), match.group(2)))
    return tuple(out)


def declarations(roots):
    """Return (error_declarations, known_identifier_names) from peer `src`."""
    found = {}
    known = set()
    for root in roots:
        for path in sorted(pathlib.Path(root).rglob("*.sol")):
            if "lib" in path.parts:
                continue
            text = path.read_text()
            for match in DECL.finditer(text):
                shape = params(match.group(2))
                if shape is None:
                    continue
                found.setdefault(match.group(1), set()).add(shape)
                known.add(match.group(1))
            for pattern in (TYPE_DECL, EVENT_DECL, FUNCTION_DECL):
                known.update(pattern.findall(text))
    return found, known


def skipped(path, docs_root):
    if SKIP_DOC_DIRS & set(path.relative_to(docs_root).parts[:-1]):
        return True
    return any(path.match(glob) for glob in SKIP_DOC_GLOBS)


def inline_candidates(line):
    """Yield `Name(` candidates found in inline code spans on one line."""
    for span in INLINE_SPAN.finditer(line):
        for match in CALL_IN_SPAN.finditer(span.group(1)):
            yield match.group(1)


def check_doc(path, docs_root, errors, known):
    """Return (violations, payload_refs_checked, inline_names_checked)."""
    violations = []
    payload_refs = 0
    names = 0
    if skipped(path, docs_root):
        return violations, payload_refs, names
    in_fence = False
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        # Payload rule: full `<type> <name>` lists are checked wherever they
        # appear, including outside inline spans.
        for match in REF.finditer(line):
            name = match.group(1)
            if name not in errors:
                continue
            shape = params(match.group(2))
            if shape is None:
                continue
            payload_refs += 1
            if shape not in errors[name]:
                expected = " | ".join(
                    f"{name}({', '.join(f'{t} {n}' for t, n in one)})" for one in sorted(errors[name])
                )
                quoted = f"{name}({', '.join(f'{t} {n}' for t, n in shape)})"
                violations.append((path, number, f"{quoted} does not match declaration: {expected}"))
        if in_fence:
            continue
        # Existence rule: every inline `CamelCase(...)` must name a declared
        # protocol identifier, an allowlisted dependency/historical name, or an
        # uppercase getter/constant (never an error name).
        for name in inline_candidates(line):
            if len(name) <= 1 or UPPER_SNAKE.match(name):
                continue
            names += 1
            if name in errors or name in known or name in ALLOWLIST:
                continue
            violations.append(
                (
                    path,
                    number,
                    f"`{name}(...)` names no declared error or identifier in peer src "
                    "(and is not in the dependency/historical allowlist)",
                )
            )
    return violations, payload_refs, names


def check(docs_roots, roots):
    errors, known = declarations(roots)
    if not errors:
        raise SystemExit(f"no error declarations found under {', '.join(str(root) for root in roots)}")
    violations = []
    payload_refs = 0
    names = 0
    for docs_root in map(pathlib.Path, docs_roots):
        if not docs_root.is_dir():
            raise SystemExit(f"missing documentation directory: {docs_root}")
        for path in sorted(docs_root.rglob("*.md")):
            found, refs, inline = check_doc(path, docs_root, errors, known)
            payload_refs += refs
            names += inline
            violations.extend(found)
    return errors, violations, payload_refs, names


def main(argv):
    workspace = pathlib.Path(__file__).resolve().parent.parent.parent
    roots = [workspace / one for one in DEFAULT_SRC]
    if argv and not argv[0].startswith("-"):
        docs_roots = [pathlib.Path(argv[0])]
        roots = argv[1:] or roots
    else:
        docs_roots = [workspace / one for one in DEFAULT_DOCS]

    errors, violations, payload_refs, names = check(docs_roots, roots)

    for path, number, message in violations:
        print(f"{path}:{number}: {message}")
    print(
        f"errors declared: {len(errors)}, payload refs checked: {payload_refs}, "
        f"payload mismatches: {len([v for v in violations if 'does not match' in v[2]])}, "
        f"inline names checked: {names}, undeclared references: "
        f"{len([v for v in violations if 'names no declared' in v[2]])}"
    )
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
