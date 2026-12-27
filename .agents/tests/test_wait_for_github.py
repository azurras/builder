from pathlib import Path
import json
import subprocess
import sys
import unittest
import urllib.error

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/skills/deliver-change/scripts"))
import wait_for_github  # noqa: E402

REPOSITORY = "example/site.dev"
HEAD_COMMIT = "49700a7c0ffee000000000000000000000000000"


def check_run(name, status="COMPLETED", conclusion="SUCCESS", run_id="111"):
    return {"__typename": "CheckRun", "name": name, "status": status, "conclusion": conclusion,
            "detailsUrl": f"https://github.com/{REPOSITORY}/actions/runs/{run_id}/job/9"}


def pull_request_view(*checks, state="OPEN", merge_commit=None):
    return {"state": state, "headRefOid": HEAD_COMMIT, "statusCheckRollup": list(checks),
            "mergeCommit": {"oid": merge_commit} if merge_commit else None}


class FakeGitHub:
    """Serves successive `gh pr view` snapshots and records every other gh call."""

    def __init__(self, *views, merge_returncode=0):
        self.views = list(views)
        self.merge_returncode = merge_returncode
        self.calls = []

    def __call__(self, arguments):
        self.calls.append(arguments)
        if arguments[:2] == ["pr", "view"]:
            view = self.views.pop(0) if len(self.views) > 1 else self.views[0]
            return subprocess.CompletedProcess(arguments, 0, json.dumps(view), "")
        if arguments[:2] == ["pr", "merge"]:
            refusal = getattr(self, "merge_refusal", "head moved")
            return subprocess.CompletedProcess(arguments, self.merge_returncode, "", refusal)
        return subprocess.CompletedProcess(arguments, 0, "", "")

    def calls_starting(self, *prefix):
        return [call for call in self.calls if call[:len(prefix)] == list(prefix)]


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def wait_for(fake_github, *, merge_method=None, timeout_seconds=600):
    clock = FakeClock()
    return wait_for_github.wait_for_pull_request(REPOSITORY, 7, merge_method=merge_method, expected_head=HEAD_COMMIT,
                                                 timeout_seconds=timeout_seconds, interval_seconds=60,
                                                 run_command=fake_github, sleep=clock.sleep, clock=clock)


class PullRequestWaitTests(unittest.TestCase):
    def test_green_replacement_must_not_inherit_review(self):
        pending = pull_request_view(check_run("ci", status="IN_PROGRESS"))
        changed = dict(pull_request_view(check_run("ci")), headRefOid="e" * 40)
        merged = dict(changed, state="MERGED", mergeCommit={"oid": "f" * 40})
        behind = dict(pending, mergeStateStatus="BEHIND")
        for views in ((pending, changed, merged), (changed, merged), (merged,), (behind, changed, merged)):
            with self.subTest(views=views):
                github = FakeGitHub(*views)
                outcome = wait_for(github, merge_method="squash")
                self.assertEqual(1, outcome.exit_code)
                self.assertIn("reverify", outcome.message)
                self.assertEqual([], github.calls_starting("pr", "merge"))

    def test_green_checks_merge_the_observed_head_then_report_the_merge(self):
        fake_github = FakeGitHub(pull_request_view(check_run("build", status="IN_PROGRESS", conclusion="")),
                                 pull_request_view(check_run("build")),
                                 pull_request_view(check_run("build"), state="MERGED", merge_commit="abc1234"))

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertIn("merged as abc1234", outcome.message)
        self.assertEqual(fake_github.calls_starting("pr", "merge"),
                         [["pr", "merge", "7", "--repo", REPOSITORY, "--squash", "--match-head-commit", HEAD_COMMIT]])

    def test_without_merge_green_checks_finish_without_merging(self):
        fake_github = FakeGitHub(pull_request_view(check_run("build"), check_run("Analyze (java)")))

        outcome = wait_for(fake_github)

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertIn("not merged", outcome.message)
        self.assertEqual(fake_github.calls_starting("pr", "merge"), [])

    def test_failed_check_is_named_and_never_merged(self):
        fake_github = FakeGitHub(pull_request_view(check_run("build", conclusion="FAILURE"), check_run("lint")))

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 1)
        self.assertIn("failing checks: build", outcome.message)
        self.assertEqual(fake_github.calls_starting("pr", "merge"), [])

    def test_infrastructure_cancellation_is_rerun_once_then_treated_as_failure(self):
        cancelled = pull_request_view(check_run("build", conclusion="STARTUP_FAILURE", run_id="555"))
        fake_github = FakeGitHub(cancelled, cancelled)

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(fake_github.calls_starting("run", "rerun"),
                         [["run", "rerun", "555", "--failed", "--repo", REPOSITORY]])
        self.assertEqual(outcome.exit_code, 1)
        self.assertIn("cancelled again after a re-run", outcome.message)

    def test_rerun_that_succeeds_lets_the_merge_proceed(self):
        fake_github = FakeGitHub(pull_request_view(check_run("build", conclusion="CANCELLED", run_id="555")),
                                 pull_request_view(check_run("build", status="QUEUED", conclusion="", run_id="555")),
                                 pull_request_view(check_run("build", run_id="555")),
                                 pull_request_view(check_run("build"), state="MERGED", merge_commit="abc1234"))

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertEqual(len(fake_github.calls_starting("run", "rerun")), 1)

    def test_pending_checks_time_out_with_exit_two(self):
        fake_github = FakeGitHub(pull_request_view(check_run("build", status="IN_PROGRESS", conclusion="")))

        outcome = wait_for(fake_github, timeout_seconds=300)

        self.assertEqual(outcome.exit_code, 2)
        self.assertIn("Timed out", outcome.message)
        self.assertEqual(len(fake_github.calls_starting("pr", "view")), 6)

    def test_refused_merge_and_closed_pull_request_fail(self):
        refused = wait_for(FakeGitHub(pull_request_view(check_run("build")), merge_returncode=1), merge_method="squash")
        closed = wait_for(FakeGitHub(pull_request_view(check_run("build"), state="CLOSED")))

        self.assertEqual((refused.exit_code, closed.exit_code), (1, 1))
        self.assertIn("head moved", refused.message)
        self.assertIn("closed without merging", closed.message)

    def test_pull_request_with_no_checks_yet_keeps_waiting(self):
        fake_github = FakeGitHub(pull_request_view())

        outcome = wait_for(fake_github, timeout_seconds=120)

        self.assertEqual(outcome.exit_code, 2)


class LiveWaitTests(unittest.TestCase):
    def test_live_text_waits_through_errors_until_the_expected_commit_is_served(self):
        responses = [urllib.error.URLError("refused"), '{"git":{"commit":"1111111"}}', '{"git":{"commit":"49700a7"}}']

        def fetch(url):
            response = responses.pop(0)
            if isinstance(response, Exception):
                raise response
            return response

        clock = FakeClock()
        outcome = wait_for_github.wait_for_live_text("https://site.example/actuator/info", "49700a7",
                                                     timeout_seconds=600, interval_seconds=30, fetch=fetch,
                                                     sleep=clock.sleep, clock=clock)

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertEqual(clock.now, 60)

    def test_live_text_times_out_naming_the_last_problem(self):
        clock = FakeClock()
        outcome = wait_for_github.wait_for_live_text("https://site.example/", "49700a7", timeout_seconds=60,
                                                     interval_seconds=30, fetch=lambda url: "old build",
                                                     sleep=clock.sleep, clock=clock)

        self.assertEqual(outcome.exit_code, 2)
        self.assertIn("did not contain 49700a7", outcome.message)


class BehindBranchTests(unittest.TestCase):
    def test_green_behind_branch_merges_directly_without_updating(self):
        behind = dict(pull_request_view(check_run("build")), mergeStateStatus="BEHIND")
        fake_github = FakeGitHub(behind,
                                 pull_request_view(check_run("build"), state="MERGED", merge_commit="abc1234"))

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertEqual(fake_github.calls_starting("pr", "update-branch"), [])
        self.assertEqual(fake_github.calls_starting("pr", "merge"),
                         [["pr", "merge", "7", "--repo", REPOSITORY, "--squash", "--match-head-commit", HEAD_COMMIT]])
        self.assertEqual(outcome.merge_commit, "abc1234")

    def test_behind_merge_refusal_updates_once_and_halts_on_changed_head(self):
        behind = dict(pull_request_view(check_run("build")), mergeStateStatus="BEHIND")
        changed = dict(pull_request_view(check_run("build")), headRefOid="e" * 40)
        fake_github = FakeGitHub(behind, behind, changed, merge_returncode=1)
        fake_github.merge_refusal = "the head branch is not up to date with the base branch"

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 1, outcome.message)
        self.assertIn("reverify", outcome.message)
        self.assertEqual(fake_github.calls_starting("pr", "update-branch"),
                         [["pr", "update-branch", "7", "--repo", REPOSITORY]])
        self.assertEqual(len(fake_github.calls_starting("pr", "merge")), 1)


class OutOfDateMergeTests(unittest.TestCase):
    def test_a_merge_refused_as_out_of_date_updates_the_branch_and_keeps_waiting(self):
        green = pull_request_view(check_run("build"))
        fake_github = FakeGitHub(green, pull_request_view(check_run("build"), state="MERGED", merge_commit="abc1234"),
                                 merge_returncode=1)
        fake_github.merge_refusal = "the head branch is not up to date with the base branch"

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertEqual(len(fake_github.calls_starting("pr", "update-branch")), 1)

    def test_a_rule_refusal_on_a_pr_that_rereads_as_behind_updates_the_branch(self):
        green = pull_request_view(check_run("build"))
        behind = dict(pull_request_view(check_run("build")), mergeStateStatus="BEHIND")
        fake_github = FakeGitHub(green, behind, pull_request_view(check_run("build"), state="MERGED",
                                                                  merge_commit="abc1234"), merge_returncode=1)
        fake_github.merge_refusal = "Repository rule violations found. 5 of 5 required status checks are expected."

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertEqual(len(fake_github.calls_starting("pr", "update-branch")), 1)

    def test_a_rule_refusal_on_a_current_pr_still_fails(self):
        green = pull_request_view(check_run("build"))
        fake_github = FakeGitHub(green, merge_returncode=1)
        fake_github.merge_refusal = "Repository rule violations found. Review required."

        outcome = wait_for(fake_github, merge_method="squash")

        self.assertEqual(outcome.exit_code, 1)
        self.assertIn("Review required", outcome.message)


MAIN_HEAD = "a" * 40
NEXT_HEAD = "b" * 40
AUTO_DEPLOY = wait_for_github.AutoDeploy("https://site.example/actuator/info",
                                         wait_for_github.re.compile(r"-dev\.([0-9a-f]{40})"))


def info_body(commit):
    return json.dumps({"build": {"version": f"0.0.0-dev.{commit}"}})


def workflow_run(run_id, name="CI Build", *, workflow_id=10, status="completed", conclusion="failure",
                 run_attempt=1):
    return {"id": run_id, "workflow_id": workflow_id, "name": name, "status": status, "conclusion": conclusion,
            "run_attempt": run_attempt, "html_url": f"https://github.com/{REPOSITORY}/actions/runs/{run_id}"}


class FakeProduction:
    """Serves the live commit and answers the GitHub API calls the deploy-aware modes make."""

    def __init__(self, live_commits, *, heads=(MAIN_HEAD,), compare_status="ahead", pull_requests=None,
                 workflow_runs=None, runs_returncode=0, rerun_returncode=0, rerun_stderr="rerun refused"):
        self.live_commits = list(live_commits)
        self.heads = list(heads)
        self.compare_status = compare_status
        self.pull_requests = pull_requests or {}
        self.workflow_runs = list(workflow_runs) if workflow_runs is not None else []
        self.runs_returncode = runs_returncode
        self.rerun_returncode = rerun_returncode
        self.rerun_stderr = rerun_stderr
        self.calls = []

    def fetch(self, url):
        commit = self.live_commits.pop(0) if len(self.live_commits) > 1 else self.live_commits[0]
        self.calls.append(["live", commit])
        return info_body(commit)

    def __call__(self, arguments):
        self.calls.append(arguments)
        if arguments[0] == "api" and "/commits/" in arguments[1]:
            head = self.heads.pop(0) if len(self.heads) > 1 else self.heads[0]
            return subprocess.CompletedProcess(arguments, 0, head + "\n", "")
        if arguments[0] == "api" and "/compare/" in arguments[1]:
            return subprocess.CompletedProcess(arguments, 0, self.compare_status + "\n", "")
        if arguments[0] == "api" and "/actions/runs" in arguments[1]:
            if self.runs_returncode:
                return subprocess.CompletedProcess(arguments, self.runs_returncode, "", "api error")
            if not self.workflow_runs:
                return subprocess.CompletedProcess(arguments, 0, "", "")
            snapshot = self.workflow_runs.pop(0) if len(self.workflow_runs) > 1 else self.workflow_runs[0]
            stdout = snapshot if isinstance(snapshot, str) else json.dumps({"workflow_runs": snapshot})
            return subprocess.CompletedProcess(arguments, 0, stdout, "")
        if arguments[:2] == ["run", "rerun"]:
            stderr = self.rerun_stderr if self.rerun_returncode else ""
            return subprocess.CompletedProcess(arguments, self.rerun_returncode, "", stderr)
        if arguments[:2] == ["pr", "view"]:
            views = self.pull_requests[arguments[2]]
            view = views.pop(0) if len(views) > 1 else views[0]
            return subprocess.CompletedProcess(arguments, 0, json.dumps(view), "")
        return subprocess.CompletedProcess(arguments, 0, "", "")


class DeployedWaitTests(unittest.TestCase):
    def deployed(self, production, commit, timeout_seconds=600):
        clock = FakeClock()
        return wait_for_github.wait_for_deployed_commit(REPOSITORY, AUTO_DEPLOY, commit,
                                                        timeout_seconds=timeout_seconds, interval_seconds=60,
                                                        run_command=production, fetch=production.fetch,
                                                        sleep=clock.sleep, clock=clock)

    def test_exact_live_commit_needs_no_compare(self):
        production = FakeProduction([MAIN_HEAD])

        outcome = self.deployed(production, MAIN_HEAD[:7])

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertFalse([call for call in production.calls if call[0] == "api"])

    def test_a_later_live_commit_that_contains_the_merge_counts_as_live(self):
        production = FakeProduction([NEXT_HEAD], compare_status="ahead")

        outcome = self.deployed(production, MAIN_HEAD)

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertIn(["api", f"repos/{REPOSITORY}/compare/{MAIN_HEAD}...{NEXT_HEAD}", "--jq", ".status"],
                      production.calls)
        self.assertFalse([call for call in production.calls if call[0] == "api" and "/actions/runs" in call[1]])

    def test_an_older_live_commit_times_out_naming_what_production_serves(self):
        production = FakeProduction([NEXT_HEAD], compare_status="behind")

        outcome = self.deployed(production, MAIN_HEAD, timeout_seconds=120)

        self.assertEqual(outcome.exit_code, 2)
        self.assertIn(f"production still serves {NEXT_HEAD[:7]}", outcome.message)

    def test_failed_post_merge_workflow_is_rerun_once_and_recovers(self):
        production = FakeProduction(
            [NEXT_HEAD, NEXT_HEAD, MAIN_HEAD],
            compare_status="behind",
            workflow_runs=[
                [workflow_run(507, conclusion="failure")],
                [workflow_run(507, status="in_progress", conclusion=None, run_attempt=2)],
            ],
        )

        outcome = self.deployed(production, MAIN_HEAD)

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertEqual(
            [call for call in production.calls if call[:2] == ["run", "rerun"]],
            [["run", "rerun", "507", "--failed", "--repo", REPOSITORY]],
        )

    def test_failed_post_merge_workflow_fails_fast_when_rerun_fails_again(self):
        failed = [workflow_run(507, conclusion="failure")]
        production = FakeProduction([NEXT_HEAD], compare_status="behind", workflow_runs=[failed, failed])

        outcome = self.deployed(production, MAIN_HEAD)

        self.assertEqual(outcome.exit_code, 1)
        self.assertIn("CI Build", outcome.message)
        self.assertIn("507", outcome.message)
        self.assertIn("FAILURE", outcome.message)
        self.assertIn(f"https://github.com/{REPOSITORY}/actions/runs/507", outcome.message)
        self.assertEqual(len([call for call in production.calls if call[:2] == ["run", "rerun"]]), 1)

    def test_failed_post_merge_workflow_fails_fast_when_rerun_is_refused(self):
        production = FakeProduction(
            [NEXT_HEAD],
            compare_status="behind",
            workflow_runs=[[workflow_run(507, conclusion="failure")]],
            rerun_returncode=1,
            rerun_stderr="HTTP 403 forbidden",
        )

        outcome = self.deployed(production, MAIN_HEAD)

        self.assertEqual(outcome.exit_code, 1)
        self.assertIn("CI Build", outcome.message)
        self.assertIn("507", outcome.message)
        self.assertIn("HTTP 403 forbidden", outcome.message)
        self.assertIn(f"https://github.com/{REPOSITORY}/actions/runs/507", outcome.message)

    def test_newer_workflow_run_supersedes_older_retried_failure(self):
        production = FakeProduction(
            [NEXT_HEAD, MAIN_HEAD],
            compare_status="behind",
            workflow_runs=[[
                workflow_run(100, conclusion="failure", run_attempt=2),
                workflow_run(200, status="in_progress", conclusion=None, run_attempt=1),
            ]],
        )

        outcome = self.deployed(production, MAIN_HEAD)

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        self.assertFalse([call for call in production.calls if call[:2] == ["run", "rerun"]])

    def test_runs_api_errors_and_bad_json_fall_back_to_live_timeout(self):
        for kwargs in ({"runs_returncode": 1}, {"workflow_runs": ["not json"]}):
            with self.subTest(kwargs=kwargs):
                production = FakeProduction([NEXT_HEAD], compare_status="behind", **kwargs)
                outcome = self.deployed(production, MAIN_HEAD, timeout_seconds=60)
                self.assertEqual(outcome.exit_code, 2)
                self.assertIn(f"production still serves {NEXT_HEAD[:7]}", outcome.message)


class MergeQueueTests(unittest.TestCase):
    def test_rejects_unpinned_merges_before_contacting_github(self):
        github = FakeGitHub()
        for invalid in (None, "", HEAD_COMMIT[:7], "x" * 40):
            outcome = wait_for_github.wait_for_pull_request(
                REPOSITORY, 7, merge_method="squash", expected_head=invalid,
                timeout_seconds=10, interval_seconds=5, run_command=github)
            self.assertEqual(2, outcome.exit_code)
        for heads in ([], [HEAD_COMMIT], [HEAD_COMMIT, "bad"]):
            outcome = wait_for_github.merge_queue(
                REPOSITORY, "main", AUTO_DEPLOY, [7, 8], merge_method="squash", expected_heads=heads,
                timeout_seconds=10, interval_seconds=5, run_command=github)
            self.assertEqual(2, outcome.exit_code)
        self.assertEqual([], github.calls)

    def test_queue_stops_at_changed_head(self):
        green = pull_request_view(check_run("build"))
        production = FakeProduction([MAIN_HEAD], pull_requests={"7": [green]})
        clock = FakeClock()
        outcome = wait_for_github.merge_queue(
            REPOSITORY, "main", AUTO_DEPLOY, [7, 8], merge_method="squash",
            expected_heads=[NEXT_HEAD, HEAD_COMMIT], timeout_seconds=60, interval_seconds=5,
            run_command=production, fetch=production.fetch, sleep=clock.sleep, clock=clock)
        self.assertEqual(1, outcome.exit_code)
        self.assertIn("reverify", outcome.message)
        self.assertFalse(any(call[:2] == ["pr", "merge"] for call in production.calls))

    def test_each_pr_waits_for_production_to_serve_the_previous_merge(self):
        green = dict(pull_request_view(check_run("build")), mergeStateStatus="CLEAN")
        production = FakeProduction(
            ["0" * 40, MAIN_HEAD, MAIN_HEAD, MAIN_HEAD, NEXT_HEAD, NEXT_HEAD],
            heads=(MAIN_HEAD, MAIN_HEAD, NEXT_HEAD, NEXT_HEAD, NEXT_HEAD),
            pull_requests={"7": [green, pull_request_view(check_run("build"), state="MERGED", merge_commit=NEXT_HEAD)],
                           "8": [green, pull_request_view(check_run("build"), state="MERGED", merge_commit="c" * 40)]})
        production.compare_status = "identical"
        clock = FakeClock()

        outcome = wait_for_github.merge_queue(REPOSITORY, "main", AUTO_DEPLOY, [7, 8], merge_method="squash",
                                              expected_heads=[HEAD_COMMIT, HEAD_COMMIT],
                                              timeout_seconds=900, interval_seconds=60, run_command=production,
                                              fetch=production.fetch, sleep=clock.sleep, clock=clock)

        self.assertEqual(outcome.exit_code, 0, outcome.message)
        merges = [index for index, call in enumerate(production.calls) if call[:2] == ["pr", "merge"]]
        self.assertEqual([production.calls[index][2] for index in merges], ["7", "8"])
        live_before_second_merge = [call[1] for call in production.calls[:merges[1]] if call[0] == "live"]
        self.assertEqual(live_before_second_merge[-1], NEXT_HEAD)
        self.assertEqual(outcome.merge_commit, "c" * 40)

    def test_a_failed_pr_stops_the_queue_before_later_prs(self):
        failed = pull_request_view(check_run("build", conclusion="FAILURE"))
        production = FakeProduction([MAIN_HEAD], pull_requests={"7": [failed], "8": [failed]})
        clock = FakeClock()

        outcome = wait_for_github.merge_queue(REPOSITORY, "main", AUTO_DEPLOY, [7, 8], merge_method="squash",
                                              expected_heads=[HEAD_COMMIT, HEAD_COMMIT],
                                              timeout_seconds=900, interval_seconds=60, run_command=production,
                                              fetch=production.fetch, sleep=clock.sleep, clock=clock)

        self.assertEqual(outcome.exit_code, 1)
        self.assertFalse([call for call in production.calls if call[:3] == ["pr", "view", "8"]])

    def test_queue_fails_fast_when_default_branch_workflow_fails_again(self):
        failed = [workflow_run(909, name="Deploy", conclusion="failure")]
        production = FakeProduction(["0" * 40], heads=(MAIN_HEAD,), workflow_runs=[failed, failed])
        clock = FakeClock()

        outcome = wait_for_github.merge_queue(REPOSITORY, "main", AUTO_DEPLOY, [7], merge_method="squash",
                                              expected_heads=[HEAD_COMMIT], timeout_seconds=900, interval_seconds=60,
                                              run_command=production, fetch=production.fetch,
                                              sleep=clock.sleep, clock=clock)

        self.assertEqual(outcome.exit_code, 1)
        self.assertIn("PR #7 was not released", outcome.message)
        self.assertIn("Deploy", outcome.message)
        self.assertIn("909", outcome.message)
        self.assertFalse([call for call in production.calls if call[:2] == ["pr", "merge"]])


class GitHubRepositoryTests(unittest.TestCase):
    def test_registered_remotes_resolve_to_owner_and_name(self):
        self.assertEqual(wait_for_github.github_repository_of("https://github.com/azurras/site.dev.git"),
                         "azurras/site.dev")
        self.assertEqual(wait_for_github.github_repository_of("git@github.com:azurras/site.dev.git"),
                         "azurras/site.dev")
        with self.assertRaises(ValueError):
            wait_for_github.github_repository_of("https://gitlab.com/azurras/site.dev.git")


if __name__ == "__main__":
    unittest.main()
