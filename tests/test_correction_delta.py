from __future__ import annotations

import contextlib
import hashlib
import io
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_source_pack as guard

from test_publication_guard import SAFE_SVG, allowlist_fixture, git, init_repo, write


BASE_SHA = "a" * 40
HEAD_SHA = "b" * 40


def _refresh_record_hashes(
    manifest_bytes: bytes,
    files: dict[str, bytes],
    record_text: str,
) -> tuple[bytes, dict[str, bytes]]:
    manifest = json.loads(manifest_bytes)
    record_path = guard.ASSET_RECORDS_PATH
    encoded = record_text.encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()
    for entry in manifest["entries"]:
        entry["metadata_review"]["sha256"] = digest
        entry["authorization"]["sha256"] = digest
    updated = dict(files)
    updated[record_path] = encoded
    return json.dumps(manifest).encode("utf-8"), updated


def _replace_record(
    manifest_bytes: bytes,
    files: dict[str, bytes],
    *,
    record_type: str,
    transform,
) -> tuple[bytes, dict[str, bytes]]:
    record_path = guard.ASSET_RECORDS_PATH
    text = files[record_path].decode("utf-8")
    heading = "asset-metadata-review" if record_type == "metadata_review" else "asset-publication-authorization"
    pattern = re.compile(rf"(?ms)(^## {heading}-[^\n]+\n```json\n)(.*?)(\n```)")
    match = pattern.search(text)
    if match is None:
        raise AssertionError("synthetic asset record is missing")
    raw = match.group(2)
    record = json.loads(raw)
    replacement = transform(record, raw)
    changed = text[: match.start(2)] + replacement + text[match.end(2) :]
    return _refresh_record_hashes(manifest_bytes, files, changed)


def _valid_pr(
    *,
    author: str = "contributor",
    state: str = "open",
    draft: bool = False,
    base_sha: str = BASE_SHA,
    head_sha: str = HEAD_SHA,
) -> dict[str, object]:
    return {
        "state": state,
        "draft": draft,
        "user": {"login": author},
        "base": {"ref": "main", "sha": base_sha},
        "head": {"sha": head_sha},
    }


def _checkpoint_transition(*, pull_request: object = None, changed: bool = True) -> list[str]:
    previous = b"historical checkpoint\n"
    candidate = b"candidate checkpoint\n" if changed else previous
    delta_path = "docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md"
    order_path = "docs/website/work-orders/WEB-IMP-999.md"
    delta = (
        "Estado: PROPOSTO\n"
        "Promotion status: CANDIDATE\n"
        f"Previous checkpoint SHA-256: {hashlib.sha256(previous).hexdigest()}\n"
        f"Candidate checkpoint SHA-256: {hashlib.sha256(candidate).hexdigest()}\n"
        f"Work Order: {order_path}\n"
    ).encode("utf-8")
    base_files = {"docs/website/CHECKPOINT.md": previous}
    head_files = {
        "docs/website/CHECKPOINT.md": candidate,
        delta_path: delta,
            order_path: b"# Synthetic versioned Work Order\n",
    }
    paths = {"docs/website/CHECKPOINT.md", delta_path} if changed else {delta_path}
    return guard.validate_checkpoint_transition(
        base_files,
        head_files,
        paths,
        expected_base_sha=BASE_SHA,
        expected_head_sha=HEAD_SHA,
        pull_request=pull_request,
    )


class StrictAuthorizationRecordTests(unittest.TestCase):
    def test_status_suffix_comments_duplicate_anchor_and_json_keys_fail_closed(self) -> None:
        original_manifest, original_files, _ = allowlist_fixture()
        self.assertEqual(guard.validate_allowlist(original_manifest, original_files, ["public/icons/example.svg"]), [])

        mutations = {
            "status suffix": lambda record, _: json.dumps({**record, "status": "APPROVED_PENDING"}),
            "commented status": lambda record, raw: raw + "\n<!-- status: APPROVED -->",
            "duplicate JSON key": lambda record, raw: raw.replace(
                '"status":"APPROVED"', '"status":"REVOKED","status":"APPROVED"'
            ),
        }
        for label, transform in mutations.items():
            with self.subTest(label=label):
                manifest, files = _replace_record(
                    original_manifest,
                    original_files,
                    record_type="publication_authorization",
                    transform=transform,
                )
                self.assertTrue(guard.validate_allowlist(manifest, files, ["public/icons/example.svg"]))

        record_path = guard.ASSET_RECORDS_PATH
        duplicated = dict(original_files)
        duplicated[record_path] += b"\n## asset-publication-authorization-synthetic-001\n```json\n{}\n```\n"
        manifest = json.loads(original_manifest)
        digest = hashlib.sha256(duplicated[record_path]).hexdigest()
        manifest["entries"][0]["metadata_review"]["sha256"] = digest
        manifest["entries"][0]["authorization"]["sha256"] = digest
        self.assertTrue(
            guard.validate_allowlist(json.dumps(manifest).encode(), duplicated, ["public/icons/example.svg"])
        )

        conflicted = dict(original_files)
        original_record = conflicted[record_path].decode("utf-8")
        revoked_record = {
            "schema_version": 1,
            "record_type": "publication_authorization",
            "record_id": "synthetic-revoked-002",
            "asset_path": "public/icons/example.svg",
            "asset_sha256": json.loads(original_manifest)["entries"][0]["sha256"],
            "status": "REVOKED",
        }
        conflicted[record_path] = (
            original_record
            + "\n## asset-publication-authorization-synthetic-revoked-002\n```json\n"
            + json.dumps(revoked_record)
            + "\n```\n"
        ).encode()
        manifest = json.loads(original_manifest)
        digest = hashlib.sha256(conflicted[record_path]).hexdigest()
        manifest["entries"][0]["metadata_review"]["sha256"] = digest
        manifest["entries"][0]["authorization"]["sha256"] = digest
        self.assertTrue(
            guard.validate_allowlist(json.dumps(manifest).encode(), conflicted, ["public/icons/example.svg"])
        )

    def test_reference_suffix_and_asset_path_hash_binding_fail(self) -> None:
        manifest_bytes, files, _ = allowlist_fixture()
        manifest = json.loads(manifest_bytes)
        manifest["entries"][0]["authorization"]["reference"] += "-approved"
        self.assertTrue(guard.validate_allowlist(json.dumps(manifest).encode(), files, ["public/icons/example.svg"]))

        bad_manifest, bad_files = _replace_record(
            manifest_bytes,
            files,
            record_type="publication_authorization",
            transform=lambda record, _: json.dumps({**record, "asset_path": "public/icons/example.svg.backup"}),
        )
        self.assertTrue(guard.validate_allowlist(bad_manifest, bad_files, ["public/icons/example.svg"]))
        manifest = json.loads(manifest_bytes)
        manifest["entries"][0]["authorization"]["reference"] = (
            "docs/website/work-orders/WEB-IMP-999.md#asset-publication-authorization-synthetic-001"
        )
        self.assertTrue(guard.validate_allowlist(json.dumps(manifest).encode(), files, ["public/icons/example.svg"]))

    def test_safe_svg_value_grammar_rejects_css_percent_and_malformed_geometry(self) -> None:
        invalid = (
            SAFE_SVG.replace(b'viewBox="0 0 24 24"', b'viewBox="0 0 100% 24"'),
            SAFE_SVG.replace(b'stroke="#450B65"', b'stroke="purple"'),
            SAFE_SVG.replace(b'd="M2 2 L22 22"', b'd="M2 2 L22"'),
            SAFE_SVG.replace(b'd="M2 2 L22 22"', b'd="M2 2 L22 22; color:red"'),
            b'<svg xmlns="http://www.w3.org/2000/svg"><polyline points="1 2 3"/></svg>',
        )
        self.assertEqual(guard.validate_svg(SAFE_SVG), [])
        for candidate in invalid:
            with self.subTest(candidate=candidate[:80]):
                self.assertTrue(guard.validate_svg(candidate))

    def test_asset_records_are_canonical_and_revocation_elsewhere_fails_closed(self) -> None:
        manifest, files, asset_path = allowlist_fixture()
        revoked_record = {
            "schema_version": 1,
            "record_type": "publication_authorization",
            "record_id": "revoked-002",
            "asset_path": asset_path,
            "asset_sha256": json.loads(manifest)["entries"][0]["sha256"],
            "status": "REVOKED",
        }
        files["docs/website/work-orders/WEB-IMP-999.md"] = (
            "## asset-publication-authorization-revoked-002\n```json\n"
            + json.dumps(revoked_record)
            + "\n```\n"
        ).encode()
        errors = guard.validate_allowlist(manifest, files, [asset_path])
        self.assertTrue(any("canonical Decisions Ledger" in error for error in errors))

    def test_record_headings_inside_comments_and_fences_are_rejected(self) -> None:
        manifest, files, asset_path = allowlist_fixture()
        hidden_headings = (
            "<!--\n## asset-publication-authorization-hidden-003\n```json\n{}\n```\n-->\n",
            "```\n## asset-publication-authorization-hidden-003\n```\n",
            "### asset-publication-authorization-malformed-004\n",
        )
        for hidden in hidden_headings:
            with self.subTest(hidden=hidden[:24]):
                text = files[guard.ASSET_RECORDS_PATH].decode("utf-8") + "\n" + hidden
                changed_manifest, changed_files = _refresh_record_hashes(manifest, files, text)
                errors = guard.validate_allowlist(changed_manifest, changed_files, [asset_path])
                self.assertTrue(errors)


class CheckpointPromotionGateTests(unittest.TestCase):
    def test_unchanged_checkpoint_is_allowed_and_promotion_claim_is_not(self) -> None:
        # A proposed delta remains a valid record while the digital checkpoint is unchanged.
        delta = b"Estado: PROPOSTO\nPromotion status: PROPOSED\n"
        base = {"docs/website/CHECKPOINT.md": b"same\n"}
        head = {
            "docs/website/CHECKPOINT.md": b"same\n",
            "docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md": delta,
        }
        self.assertEqual(
            guard.validate_checkpoint_transition(
                base,
                head,
                {"docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md"},
                expected_base_sha=BASE_SHA,
                expected_head_sha=HEAD_SHA,
            ),
            [],
        )
        self.assertTrue(_checkpoint_transition(pull_request=_valid_pr(author="KayzenRoot"), changed=False))
        legacy_approval_claim = b"Promotion status: APPROVED_FOR_PROMOTION\n"
        self.assertTrue(
            guard.validate_checkpoint_transition(
                base,
                {**head, "docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md": legacy_approval_claim},
                {"docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md"},
                expected_base_sha=BASE_SHA,
                expected_head_sha=HEAD_SHA,
            )
        )

    def test_hash_consistent_checkpoint_candidate_passes_for_owner_authored_pr(self) -> None:
        # Structural CI checks hashes and the current PR head. Independent audit
        # and owner acceptance remain separate exact-head checks before merge.
        self.assertEqual(_checkpoint_transition(pull_request=_valid_pr(author="KayzenRoot")), [])
        self.assertTrue(_checkpoint_transition(pull_request=None))

    def test_checkpoint_candidate_rejects_stale_head_closed_or_draft_pr(self) -> None:
        stale = _checkpoint_transition(pull_request=_valid_pr(author="KayzenRoot", head_sha=BASE_SHA))
        self.assertTrue(any("head does not match" in error for error in stale))
        closed = _checkpoint_transition(pull_request=_valid_pr(author="KayzenRoot", state="closed"))
        self.assertTrue(any("open and non-draft" in error for error in closed))
        draft = _checkpoint_transition(pull_request=_valid_pr(author="KayzenRoot", draft=True))
        self.assertTrue(any("open and non-draft" in error for error in draft))
        stale_base = _checkpoint_transition(pull_request=_valid_pr(author="KayzenRoot", base_sha=HEAD_SHA))
        self.assertTrue(any("base does not match" in error for error in stale_base))

    def test_business_checkpoint_and_malformed_promotion_delta_fail_closed(self) -> None:
        previous = b"historical checkpoint\n"
        candidate = b"candidate checkpoint\n"
        delta_path = "docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md"
        order_path = "docs/website/work-orders/WEB-IMP-999.md"
        delta = (
            "Promotion status: CANDIDATE\n"
            f"Previous checkpoint SHA-256: {hashlib.sha256(previous).hexdigest()}\n"
            f"Candidate checkpoint SHA-256: {hashlib.sha256(candidate).hexdigest()}\n"
            f"Work Order: {order_path}\n"
            f"Work Order: {order_path}\n"
        ).encode()
        base = {"docs/website/CHECKPOINT.md": previous}
        head = {
            "docs/website/CHECKPOINT.md": candidate,
            delta_path: delta,
            order_path: b"# Work Order\n",
            "docs/00-project/CHECKPOINT.md": b"business checkpoint\n",
        }
        errors = guard.validate_checkpoint_transition(
            base,
            head,
            {"docs/website/CHECKPOINT.md", delta_path, "docs/00-project/CHECKPOINT.md"},
            expected_base_sha=BASE_SHA,
            expected_head_sha=HEAD_SHA,
            pull_request=_valid_pr(author="KayzenRoot"),
        )
        self.assertTrue(errors)
        self.assertTrue(any("business checkpoint" in error for error in errors))
        self.assertTrue(any("does not reference a versioned Work Order" in error for error in errors))

    def test_checkpoint_delta_and_work_order_ids_must_match(self) -> None:
        previous = b"historical checkpoint\n"
        candidate = b"candidate checkpoint\n"
        delta_path = "docs/website/CHECKPOINT_DELTA-WEB-IMP-999.md"
        order_path = "docs/website/work-orders/WEB-IMP-002.md"
        delta = (
            "Promotion status: CANDIDATE\n"
            f"Previous checkpoint SHA-256: {hashlib.sha256(previous).hexdigest()}\n"
            f"Candidate checkpoint SHA-256: {hashlib.sha256(candidate).hexdigest()}\n"
            f"Work Order: {order_path}\n"
        ).encode()
        errors = guard._checkpoint_delta_errors(
            delta_path,
            delta,
            previous,
            candidate,
            {order_path: b"# Synthetic Work Order\n"},
        )
        self.assertTrue(any("identifiers do not match" in error for error in errors))

    def test_allowlist_record_hash_is_integrity_only_and_transition_is_not_owner_approval(self) -> None:
        manifest, files, asset_path = allowlist_fixture()
        self.assertEqual(guard.validate_allowlist(manifest, files, [asset_path]), [])
        previous_manifest = b'{"version":1,"entries":[]}\n'
        base = {guard.ALLOWLIST_PATH: previous_manifest}
        head = {guard.ALLOWLIST_PATH: manifest, **files}
        errors = guard.validate_checkpoint_transition(
            base,
            head,
            {guard.ALLOWLIST_PATH, asset_path},
            expected_base_sha=BASE_SHA,
            expected_head_sha=HEAD_SHA,
            pull_request=_valid_pr(author="KayzenRoot"),
        )
        self.assertEqual(errors, [])

    def test_initial_empty_allowlist_and_intermediate_change_accept_owner_authored_pr_state(self) -> None:
        empty_manifest = b'{"version":1,"entries":[]}\n'
        self.assertEqual(guard.validate_allowlist(empty_manifest, {}, []), [])
        errors = guard.validate_checkpoint_transition(
            {},
            {guard.ALLOWLIST_PATH: empty_manifest},
            {guard.ALLOWLIST_PATH},
            expected_base_sha=BASE_SHA,
            expected_head_sha=HEAD_SHA,
            pull_request=_valid_pr(author="KayzenRoot"),
        )
        self.assertEqual(errors, [])
        missing_pr = guard.validate_checkpoint_transition(
            {},
            {guard.ALLOWLIST_PATH: empty_manifest},
            {guard.ALLOWLIST_PATH},
            expected_base_sha=BASE_SHA,
            expected_head_sha=HEAD_SHA,
        )
        self.assertTrue(any("state is missing or malformed" in error for error in missing_pr))

        import tempfile

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            init_repo(root)
            base = git(root, "rev-parse", "HEAD")
            write(root, guard.ALLOWLIST_PATH, b'{"version":1,"entries":[]}\n')
            git(root, "add", guard.ALLOWLIST_PATH)
            git(root, "commit", "-q", "-m", "synthetic allowlist addition")
            (root / Path(guard.ALLOWLIST_PATH)).unlink()
            git(root, "add", "-u")
            git(root, "commit", "-q", "-m", "synthetic allowlist removal")
            head = git(root, "rev-parse", "HEAD")

            self.assertEqual(git(root, "diff", "--name-only", base, head), "")
            changed_paths = guard._candidate_changed_paths(root, base, head)
            self.assertIn(guard.ALLOWLIST_PATH, changed_paths)
            self.assertTrue(guard._protected_transition(changed_paths))
            errors = guard.validate_checkpoint_transition(
                {},
                {},
                changed_paths,
                expected_base_sha=base,
                expected_head_sha=head,
                pull_request=_valid_pr(author="KayzenRoot", base_sha=base, head_sha=head),
            )
            self.assertEqual(errors, [])


class GenericGovernanceAndEvidenceTests(unittest.TestCase):
    def test_work_order_context_lock_has_fourteen_base_fingerprints(self) -> None:
        base = "7a458a493a0e02afc91d0a4a4bf6a85fd17a2e71"
        work_order = (ROOT / "docs/website/work-orders/WEB-IMP-001.md").read_text(encoding="utf-8")
        rows = re.findall(r"(?m)^\| ([^|]+) \| ([a-f0-9]{40}) \|$", work_order)
        self.assertEqual(len(rows), 14)
        for path, expected in rows:
            actual = subprocess.check_output(
                ["git", "rev-parse", f"{base}:{path}"],
                cwd=ROOT,
                text=True,
            ).strip()
            self.assertEqual(actual, expected, path)

    def test_actual_publication_allowlist_remains_empty(self) -> None:
        manifest = json.loads((ROOT / guard.ALLOWLIST_PATH).read_text(encoding="utf-8"))
        self.assertEqual(manifest, {"version": 1, "entries": []})

    def test_readme_links_to_generic_index_with_next_work_order(self) -> None:
        readme = (
            "# Public repository\nRegistros históricos permanecem distintos. Work Order versionado aplicável define escopo.\n"
            "[Work Orders do produto digital](docs/website/work-orders/README.md)\n"
        )
        index_path = "docs/website/work-orders/README.md"
        index = "# Index\n[WEB-IMP-002](WEB-IMP-002.md)\n"
        files = {
            "README.md": readme.encode(),
            index_path: index.encode(),
            "docs/website/work-orders/WEB-IMP-002.md": b"# Future order\n",
        }
        self.assertEqual(
            guard.validate_readme_scope(
                {"README.md": readme, index_path: index}, files
            ),
            [],
        )
        self.assertTrue(guard.validate_readme_scope({"README.md": readme}, files))
        no_history = readme.replace("Registros históricos", "Escopo atual")
        self.assertTrue(guard.validate_readme_scope({"README.md": no_history, index_path: index}, files))

    def test_governance_reconciliation_and_squash_rollback_wording_are_enforced(self) -> None:
        actual_paths = (
            "AGENTS.md",
            "README.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "docs/website/README.md",
            "docs/website/SECURITY.md",
            "docs/website/PUBLICATION_POLICY.md",
        )
        texts = {path: (ROOT / path).read_text(encoding="utf-8") for path in actual_paths}
        self.assertEqual(guard.validate_governance_language(texts), [])
        texts["AGENTS.md"] += "\nEste repositório contém somente documentação.\n"
        self.assertTrue(guard.validate_governance_language(texts))

        delta = (ROOT / "docs/website/CHECKPOINT_DELTA-WEB-IMP-001.md").read_text(encoding="utf-8")
        self.assertEqual(guard.validate_squash_rollback_policy(delta), [])
        obsolete = re.sub(
            r"(?ms)^## Rollback\n.*\Z",
            "## Rollback\nReverter o commit desta PR por commit de revert revisado.\n",
            delta,
        )
        self.assertTrue(guard.validate_squash_rollback_policy(obsolete))

    def test_workflow_runs_independent_checks_before_the_transition_gate(self) -> None:
        workflow = (ROOT / guard.WORKFLOW_PATH).read_text(encoding="utf-8")
        self.assertEqual(guard.validate_workflow(workflow), [])
        gate_marker = "      - name: Verify checkpoint and publication transition gate"
        gate_position = workflow.index(gate_marker)
        gate_block = workflow[gate_position:].rstrip() + "\n"
        without_gate = workflow[:gate_position].rstrip() + "\n"
        whitespace_position = without_gate.index("      - name: Check whitespace errors (pull request)")
        invalid_order = (
            without_gate[:whitespace_position]
            + gate_block
            + "\n"
            + without_gate[whitespace_position:]
        )
        self.assertTrue(guard.validate_workflow(invalid_order))

    def test_legacy_work_order_gate_command_is_a_non_authorizing_compatibility_alias(self) -> None:
        output = io.StringIO()
        with patch.object(guard, "scan_transition_gate", return_value=[]):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                exit_code = guard.main(["--review-gate", f"{BASE_SHA}..{HEAD_SHA}", "6"])
        self.assertEqual(exit_code, 0)
        self.assertIn("TRANSITION GATE: PASS", output.getvalue())

    def test_error_output_redacts_syntactically_safe_private_path(self) -> None:
        private_path = "docs/people/person-name-9172/fixture.py"
        output = io.StringIO()
        with patch.object(guard, "scan_worktree", return_value=[guard._file_error(private_path, "synthetic failure")]):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                exit_code = guard.main([])
        self.assertEqual(exit_code, 1)
        self.assertIn("<path redacted>", output.getvalue())
        self.assertNotIn(private_path, output.getvalue())
        self.assertNotIn("person-name-9172", output.getvalue())


if __name__ == "__main__":
    unittest.main()
