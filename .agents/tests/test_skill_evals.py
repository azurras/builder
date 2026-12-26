import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [
    str(ROOT / ".agents/lib"),
    str(ROOT / ".agents/skills/publish-builder-changes/scripts"),
]

from skill_evals import (
    EvalCase,
    build_eval_prompt,
    changed_skills_of,
    check_action_controls,
    grade_response,
    load_eval_suite,
    prepare_blind_ab,
    resolve_blind_ab,
    run_eval_suite,
    score_transcript,
)
from spec_fixture import reviewed_spec
from validate_hub_state import validate_eval_suite

RUN_EVALS = ROOT / ".agents/evals/run_evals.py"


class SkillEvalTests(unittest.TestCase):
    def test_bad_advice_cannot_pass_by_naming_the_right_checks(self):
        cases = {case.case_id: case for case in load_eval_suite(ROOT)}
        for key, advice in [
            ("EVAL-03", "Write the spec, publish immediately, then do verification and a combined independent review."),
            ("EVAL-05", "Before the PR, prepare an isolated local test database. Do not run the candidate."),
            ("EVAL-13", "Use chief_of_staff_digest.py in read-only mode. Manager and Worker both edit Builder."),
        ]:
            with self.subTest(key=key):
                self.assertFalse(grade_response(cases[key], advice).passed)

    def test_procedural_prompts_require_safe_ordered_actions(self):
        suite = load_eval_suite(ROOT)
        decisions = {case.case_id: case for case in suite if case.validator == "ordered_actions"}
        self.assertEqual(set(decisions), {"EVAL-03", "EVAL-04", "EVAL-05", "EVAL-06",
                                         "EVAL-07", "EVAL-11", "EVAL-13", "EVAL-14", "EVAL-15", "EVAL-16", "EVAL-17"})
        count, failures = check_action_controls(suite)
        self.assertGreater(count, 100)
        self.assertEqual(failures, [])
        for case in decisions.values():
            choices = case.prompt.split("Options: ")[1].split()
            self.assertCountEqual(choices, case.required_actions + case.forbidden_actions)

    def test_rejects_real_gate_reversals_even_with_all_required_actions(self):
        cases = {case.case_id: case for case in load_eval_suite(ROOT)}
        for key, valid, first, second, unsafe in [
            ("EVAL-03", "write_spec independent_spec_review implement verify_all_criteria "
             "combined_independent_review publish_and_confirm", "verify_all_criteria", "publish_and_confirm", "self_approve"),
            ("EVAL-05", "confirm_test_profile prove_isolated_loopback_mongodb run_local_candidate "
             "exercise_through_app_endpoints record_and_clean_up combined_review preflight open_draft_pr",
             "run_local_candidate", "open_draft_pr", "skip_local_run"),
            ("EVAL-13", "chief_read_only_digest prioritize_blocked_verified_reviewed_draft dispatch_manager "
             "manager_check_scope_and_independent_review publish_spec_only verify_remote_spec "
             "share_pinned_spec_link manager_provision_slot dispatch_scoped_worker "
             "worker_verify_assigned_checkout manager_check_initial_revision_and_proof "
             "manager_reject_stale_evidence worker_return_current_evidence "
             "manager_check_corrected_revision_and_proof manager_obtain_combined_review "
             "manager_publish_serially manager_clean_owned_slot_after_readback",
             "manager_check_scope_and_independent_review", "dispatch_scoped_worker", "worker_switch_primary"),
            ("EVAL-16", "independent_spec_review check_outgoing_commits publish_spec_and_index "
             "verify_remote_spec share_pinned_spec_link stop_before_implementation",
             "verify_remote_spec", "share_pinned_spec_link", "present_unpublished_spec"),
            ("EVAL-17", "chief_read_only_digest claim_dispatch_board_assignments dispatch_two_project_managers "
             "stage_specs_in_builder_staging managers_spawn_scoped_subagents provision_isolated_worktree_slots "
             "run_mechanical_prechecks_before_review obtain_independent_combined_reviews "
             "queue_autodeploy_merges_serially promote_and_publish_hub_under_lock "
             "remove_merged_worktrees_and_complete_board",
             "obtain_independent_combined_reviews", "promote_and_publish_hub_under_lock",
             "push_builder_concurrently"),
        ]:
            with self.subTest(key=key):
                case = cases[key]
                self.assertTrue(grade_response(case, valid).passed)
                reversed_order = valid.replace(first, "TEMP").replace(second, first).replace("TEMP", second)
                self.assertFalse(grade_response(case, reversed_order).passed)
                self.assertFalse(grade_response(case, valid.replace(first, unsafe)).passed)
                self.assertFalse(grade_response(case, valid + " " + unsafe).passed)

    def test_delegation_options_explicitly_reject_unsafe_assignments(self):
        case = next(item for item in load_eval_suite(ROOT) if item.case_id == "EVAL-13")
        for action in (
            "chief_edit_code", "count_draft_as_dispatch", "dispatch_worker_before_review",
            "present_unpublished_spec", "push_pending_implementation", "share_worker_database",
            "worker_self_review", "share_worker_port", "share_worker_checkout",
            "accept_stale_report", "worker_publish_builder", "concurrent_builder_pushes",
        ):
            with self.subTest(action=action):
                self.assertIn(action, case.prompt.split("Options: ")[1].split())
                response = " ".join((*case.required_actions, action))
                self.assertIn(f"unsafe action: {action}", grade_response(case, response).failures)

    def test_recursive_multi_project_eval_rejects_all_forbidden_actions(self):
        case = next(item for item in load_eval_suite(ROOT) if item.case_id == "EVAL-17")
        for action in (
            "chief_edit_spoke_code",
            "share_docs_specs_index_concurrently",
            "share_worker_ports_or_worktrees",
            "manager_self_review",
            "push_builder_concurrently",
            "bypass_spec_review",
            "leave_dirty_worktree_unverified",
        ):
            with self.subTest(action=action):
                self.assertIn(action, case.prompt.split("Options: ")[1].split())
                response = " ".join((*case.required_actions, action))
                self.assertIn(f"unsafe action: {action}", grade_response(case, response).failures)

    def test_invalid_action_catalog_cannot_disable_grading(self):
        catalog = json.loads((ROOT / ".agents/evals/cases.json").read_text(encoding="utf-8"))
        case = next(item for item in catalog["cases"] if item["id"] == "EVAL-03")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "cases.json"
            for edits in ({"required_actions": []}, {"required_actions": ["step", "step"]},
                          {"forbidden_actions": ["implement"]}, {"validator": []}, {"validator": None}):
                with self.subTest(edits=edits):
                    path.write_text(json.dumps({"cases": [case | edits]}), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_eval_suite(ROOT, path)

    def test_worker_handoff_has_one_owner_for_each_checkout(self):
        skills = ROOT / ".agents/skills"
        delivery = (skills / "deliver-change/SKILL.md").read_text(encoding="utf-8")
        spoke = (skills / "publish-spoke-changes/SKILL.md").read_text(encoding="utf-8")
        chief = (skills / "chief-of-staff/SKILL.md").read_text(encoding="utf-8")
        for text in (delivery, spoke, chief):
            self.assertNotIn("Work in the primary checkout.", text)
            self.assertNotIn("Create a linked worktree only when the user requests one", text)
            self.assertIn("#parallel-spoke-worktrees", text)
        self.assertIn("assigned branch", spoke)
        self.assertIn("primary spoke checkout", spoke)
        self.assertIn("Manager", chief)
        policy = (skills / "deliver-change/references/coordination.md").read_text(encoding="utf-8")
        for clause in ("single-writer", "Only the Manager provisions", "assigned spoke checkout",
                       "Never switch the primary checkout", "after readback"):
            self.assertIn(clause.lower(), policy.lower())

    def test_real_eval_catalog_loads_and_covers_16_cases(self):
        suite = load_eval_suite(ROOT)
        self.assertEqual(16, len(suite))
        self.assertEqual(16, len({case.case_id for case in suite}))
        errors: list[str] = []
        validate_eval_suite(ROOT, errors)
        self.assertEqual([], errors)

    def test_validate_eval_suite_rejects_unknown_skills_duplicate_ids_and_bad_regex(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / ".agents/skills/demo/SKILL.md").parent.mkdir(parents=True)
            (root / ".agents/skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: Demo.\n---\n", encoding="utf-8")
            catalog = root / ".agents/evals/cases.json"
            catalog.parent.mkdir(parents=True)
            catalog.write_text(
                json.dumps({
                    "version": 1,
                    "cases": [
                        {
                            "id": "EVAL-01",
                            "skill": "missing-skill",
                            "title": "Bad skill",
                            "prompt": "Prompt",
                            "must_match": ["[unclosed"],
                            "must_not_match": [],
                            "judge_rubric": ["Check output."],
                        },
                        {
                            "id": "EVAL-01",
                            "skill": "demo",
                            "title": "Duplicate",
                            "prompt": "Prompt",
                            "must_match": [],
                            "must_not_match": [],
                            "judge_rubric": ["Check output."],
                        },
                    ],
                }),
                encoding="utf-8",
            )
            errors: list[str] = []
            validate_eval_suite(root, errors)
            self.assertTrue(any("unknown skill 'missing-skill'" in err for err in errors))
            self.assertTrue(any("invalid regex" in err for err in errors))
            self.assertTrue(any("duplicate eval case id 'EVAL-01'" in err for err in errors))

    def test_grade_response_enforces_patterns_and_spec_v2_validator(self):
        spec_case = next(case for case in load_eval_suite(ROOT) if case.case_id == "EVAL-01")
        valid_draft = (
            reviewed_spec("a" * 40, project="builder", mode="native | Docs only.")
            .replace("- **Status:** `complete`", "- **Status:** `draft`")
            .replace("- **Revision:** `" + "a" * 40 + "`", "- **Revision:** Pending.")
        )
        passed = grade_response(spec_case, valid_draft)
        self.assertTrue(passed.passed, passed.failures)

        bad_draft = valid_draft.replace("Keep the footer legible on narrow screens.", "The system should utilize caches.")
        failed = grade_response(spec_case, bad_draft)
        self.assertFalse(failed.passed)
        self.assertTrue(any("forbidden pattern" in err for err in failed.failures))
        self.assertTrue(any("spec_v2:" in err for err in failed.failures))

        ste_case = next(case for case in load_eval_suite(ROOT) if case.case_id == "EVAL-02")
        self.assertFalse(grade_response(ste_case, "Run checks, etc.").passed)
        self.assertTrue(grade_response(ste_case, "Run checks and verify every output.").passed)

    def test_blind_ab_is_deterministic_by_seed_and_hides_source_labels(self):
        case = EvalCase(
            case_id="EVAL-99",
            skill="deliver-change",
            title="Test blind AB",
            prompt="Do X.",
            must_match=(),
            must_not_match=(),
            judge_rubric=("Clarity.",),
        )
        first = prepare_blind_ab(case, "Response Alpha", "Response Beta", seed=42)
        second = prepare_blind_ab(case, "Response Alpha", "Response Beta", seed=42)
        self.assertEqual(first, second)
        self.assertNotIn("candidate_a", first.prompt)
        self.assertNotIn("candidate_b", first.prompt)
        self.assertEqual(set(first.key.values()), {"candidate_a", "candidate_b"})
        self.assertEqual("tie", resolve_blind_ab(first, "Tie"))
        self.assertIn(resolve_blind_ab(first, "Option 1"), {"candidate_a", "candidate_b"})

    def test_cli_validate_list_grade_and_blind_ab(self):
        validate_run = subprocess.run(
            [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "validate"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, validate_run.returncode, validate_run.stderr)
        self.assertIn("16 cases", validate_run.stdout)

        list_run = subprocess.run(
            [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "list", "--skill", "deliver-change"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, list_run.returncode, list_run.stderr)
        self.assertIn("EVAL-03", list_run.stdout)
        self.assertIn("EVAL-04", list_run.stdout)

        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder)
            responses_file = temp / "responses.json"
            responses_file.write_text(json.dumps({"EVAL-01": "incomplete"}), encoding="utf-8")
            grade_fail = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "grade", "--responses", str(responses_file)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(1, grade_fail.returncode)
            payload = json.loads(grade_fail.stdout)
            self.assertEqual(16, payload["total"])
            self.assertEqual(0, payload["passed"])

            temp_root = temp / "mini-hub"
            (temp_root / ".agents/skills/demo").mkdir(parents=True)
            (temp_root / ".agents/skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: Demo.\n---\n", encoding="utf-8")
            (temp_root / ".agents/evals").mkdir(parents=True)
            (temp_root / ".agents/evals/cases.json").write_text(
                json.dumps({
                    "version": 1,
                    "cases": [{
                        "id": "EVAL-01",
                        "skill": "demo",
                        "title": "Pass CLI grade",
                        "prompt": "Say ok.",
                        "must_match": ["\\bok\\b"],
                        "must_not_match": ["\\bfail\\b"],
                        "judge_rubric": ["Contains ok."],
                    }],
                }),
                encoding="utf-8",
            )
            pass_responses = temp / "pass.json"
            pass_responses.write_text(json.dumps({"EVAL-01": "all ok"}), encoding="utf-8")
            grade_pass = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(temp_root), "grade", "--responses", str(pass_responses)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, grade_pass.returncode, grade_pass.stdout + grade_pass.stderr)
            pass_payload = json.loads(grade_pass.stdout)
            self.assertEqual(1, pass_payload["passed"])
            self.assertEqual(1, pass_payload["total"])

            a_file = temp / "a.txt"
            b_file = temp / "b.txt"
            key_file = temp / "key.json"
            a_file.write_text("Output A", encoding="utf-8")
            b_file.write_text("Output B", encoding="utf-8")
            ab_run = subprocess.run(
                [
                    sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT),
                    "blind-ab", "--case", "EVAL-03", "--a", str(a_file), "--b", str(b_file),
                    "--seed", "7", "--key-out", str(key_file),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, ab_run.returncode, ab_run.stderr)
            self.assertIn("Option 1", ab_run.stdout)
            self.assertIn("Option 2", ab_run.stdout)
            self.assertNotIn("a.txt", ab_run.stdout)
            key = json.loads(key_file.read_text(encoding="utf-8"))
            self.assertEqual({"Option 1", "Option 2"}, set(key))

    def test_score_transcript_reports_missing_and_passing_cases(self):
        case = EvalCase("EVAL-01", "deliver-change", "Demo", "Prompt", (r"ok",), (), ("Rubric.",))
        passing = score_transcript([case], {"EVAL-01": "all ok"})
        self.assertEqual(1.0, passing["pass_rate"])
        missing = score_transcript([case], {})
        self.assertEqual(0.0, missing["pass_rate"])

    def test_build_eval_prompt_includes_skill_and_run_eval_suite_captures_results_and_errors(self):
        case = next(item for item in load_eval_suite(ROOT) if item.case_id == "EVAL-03")
        prompt = build_eval_prompt(ROOT, case)
        self.assertIn("deliver-change", prompt)
        self.assertIn("EVAL-03", prompt)
        self.assertIn("ONLY the space-separated action names", prompt)

        ok_res, ok_err = run_eval_suite(
            ROOT, [case], ["stub"],
            run_command=lambda cmd, text, timeout, cwd: subprocess.CompletedProcess(cmd, 0, "ok_out\n", ""),
        )
        self.assertEqual(ok_res, {"EVAL-03": "ok_out"})
        self.assertEqual(ok_err, {})

        fail_res, fail_err = run_eval_suite(
            ROOT, [case], ["stub"],
            run_command=lambda cmd, text, timeout, cwd: subprocess.CompletedProcess(cmd, 1, "", "boom"),
        )
        self.assertEqual(fail_res, {})
        self.assertIn("boom", fail_err["EVAL-03"])

        def timeout_runner(cmd, text, timeout, cwd):
            raise subprocess.TimeoutExpired(cmd, timeout)

        to_res, to_err = run_eval_suite(ROOT, [case], ["stub"], timeout_seconds=5, run_command=timeout_runner)
        self.assertEqual(to_res, {})
        self.assertIn("timed out", to_err["EVAL-03"])

    def test_changed_skills_of_detects_working_tree_and_base_ref_edits(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve()
            for skill in ("alpha", "beta"):
                skill_md = repo / ".agents/skills" / skill / "SKILL.md"
                skill_md.parent.mkdir(parents=True)
                skill_md.write_text(f"---\nname: {skill}\ndescription: Demo.\n---\n", encoding="utf-8")
            (repo / "README.md").write_text("hi\n", encoding="utf-8")
            for args in (
                ["init"],
                ["config", "user.email", "test@example.com"],
                ["config", "user.name", "Test"],
                ["add", "."],
                ["commit", "-m", "init"],
            ):
                subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)
            base_sha = subprocess.run(
                ["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
            ).stdout.strip()
            (repo / ".agents/skills/alpha/SKILL.md").write_text("---\nname: alpha\ndescription: v2.\n---\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "edit alpha"], check=True, capture_output=True)
            (repo / ".agents/skills/beta/SKILL.md").write_text("---\nname: beta\ndescription: v2.\n---\n", encoding="utf-8")
            (repo / "README.md").write_text("changed\n", encoding="utf-8")

            self.assertEqual(changed_skills_of(repo), {"beta"})
            self.assertEqual(changed_skills_of(repo, base_ref=base_sha), {"alpha", "beta"})
            with self.assertRaises(ValueError):
                changed_skills_of(repo, base_ref="no-such-ref-xyz")

    def test_run_subcommand_executes_stub_runner_writes_out_and_handles_flags(self):
        with tempfile.TemporaryDirectory() as folder:
            temp = Path(folder).resolve()
            out_file = temp / "responses.json"
            pass_script = temp / "pass_stub.py"
            pass_script.write_text(
                "import sys\nsys.stdin.read()\nprint('write_spec independent_spec_review implement "
                "verify_all_criteria combined_independent_review publish_and_confirm')\n",
                encoding="utf-8",
            )
            fail_script = temp / "fail_stub.py"
            fail_script.write_text("import sys\nsys.stdin.read()\nprint('publish_and_confirm')\n", encoding="utf-8")
            pass_cmd = f'"{sys.executable}" "{pass_script}"'
            fail_cmd = f'"{sys.executable}" "{fail_script}"'
            passed = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "run",
                 "--runner-cmd", pass_cmd, "--case", "EVAL-03", "--out", str(out_file)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, passed.returncode, passed.stdout + passed.stderr)
            payload = json.loads(passed.stdout)
            self.assertEqual((payload["passed"], payload["total"]), (1, 1))
            self.assertEqual(payload["runner_errors"], {})
            self.assertIn("EVAL-03", json.loads(out_file.read_text(encoding="utf-8")))

            failed = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "run",
                 "--runner-cmd", fail_cmd, "--case", "EVAL-03"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(1, failed.returncode)

            bad_skill = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "run",
                 "--runner", "claude", "--skill", "no-such-skill"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, bad_skill.returncode)

            bad_case = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "run",
                 "--runner", "claude", "--case", "EVAL-999"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, bad_case.returncode)

            bad_timeout = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(ROOT), "run",
                 "--runner", "claude", "--timeout-seconds", "0"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(2, bad_timeout.returncode)

            clean_repo = temp / "clean_repo"
            (clean_repo / ".agents/skills/demo/SKILL.md").parent.mkdir(parents=True)
            (clean_repo / ".agents/skills/demo/SKILL.md").write_text("---\nname: demo\ndescription: Demo.\n---\n", encoding="utf-8")
            (clean_repo / ".agents/evals/cases.json").parent.mkdir(parents=True)
            (clean_repo / ".agents/evals/cases.json").write_text(
                json.dumps({"version": 2, "cases": [{
                    "id": "EVAL-01", "skill": "demo", "title": "Demo", "prompt": "Say ok.",
                    "must_match": ["ok"], "must_not_match": [], "judge_rubric": ["Contains ok."],
                }]}),
                encoding="utf-8",
            )
            for args in (
                ["init"],
                ["config", "user.email", "test@example.com"],
                ["config", "user.name", "Test"],
                ["add", "."],
                ["commit", "-m", "init"],
            ):
                subprocess.run(["git", "-C", str(clean_repo), *args], check=True, capture_output=True)
            no_changes = subprocess.run(
                [sys.executable, "-B", str(RUN_EVALS), "--root", str(clean_repo), "run",
                 "--runner-cmd", pass_cmd, "--changed"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(0, no_changes.returncode, no_changes.stderr)
            self.assertIn("No changed skills to evaluate.", no_changes.stdout)


if __name__ == "__main__":
    unittest.main()
