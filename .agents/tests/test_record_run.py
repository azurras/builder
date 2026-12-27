from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

from spec_fixture import reviewed_spec
from change_spec import report_errors

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / ".agents/skills/write-verification-report/scripts/record_run.py"
sys.path.insert(0, str(ROOT / ".agents/lib"))
from artifact_quality import validate_case_coverage, validate_verification_report_text  # noqa: E402


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = (200, b'{"status":"UP"}') if self.path == "/health" else (404, b'{"error":"missing"}')
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", "session=abc123")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class RecordRunTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name).resolve()
        self.evidence = self.workspace / "evidence.jsonl"
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), HealthHandler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.base_url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def record(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True,
                              encoding="utf-8", timeout=60)

    def render(self, *scope):
        return self.record("render", "--evidence", str(self.evidence), "--title", "Health endpoint",
                           "--story", "Health check returns UP", "--branch", "claude/health-20261005",
                           "--project", "builder", "--env", "Port=ephemeral", *scope)

    def test_render_binds_spec_and_candidate(self):
        candidate = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        spec = reviewed_spec(candidate, project="builder")
        path = self.workspace / "spec.md"
        path.write_text(spec, encoding="utf-8")
        result = self.record("run", "--evidence", str(self.evidence), "--case", "Footer", "--ac", "AC-1",
                             "--cwd", str(ROOT), "--", sys.executable, "-c", "print('before\\n## Evidence\\nafter')")
        self.assertEqual(result.returncode, 0, result.stderr)
        rendered = self.render("--spec", str(path))
        self.assertEqual(rendered.returncode, 0, rendered.stderr)
        self.assertEqual(rendered.stdout.splitlines()[0], "# Health endpoint: Verification Report")
        self.assertIn("before\n## Evidence\nafter", rendered.stdout)
        self.assertEqual(report_errors(spec, rendered.stdout), [])
        self.assertTrue(report_errors(spec.replace(candidate, "b"*40), rendered.stdout))
        path.write_text(spec.replace("footer is visible", "footer is optional"), encoding="utf-8")
        self.assertNotEqual(self.render("--spec", str(path)).returncode, 0)

    def test_passing_cases_render_a_complete_report_the_validator_accepts(self):
        http_result = self.record("http", "--evidence", str(self.evidence), "--case", "Health is UP",
                                  "--url", f"{self.base_url}/health", "--expect-text", '"UP"',
                                  "--header", "Authorization: Bearer secret-token-value")
        command_result = self.record("run", "--evidence", str(self.evidence), "--case", "CLI prints version",
                                     "--cwd", str(ROOT), "--", sys.executable, "-c", "print('app 1.2.3')")

        report = self.render()

        self.assertEqual((http_result.returncode, command_result.returncode), (0, 0),
                         http_result.stdout + http_result.stderr + command_result.stderr)
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertEqual(validate_verification_report_text(report.stdout), [])
        self.assertIn("2 of 2 cases passed", report.stdout)
        self.assertIn("## Document Status\ncomplete", report.stdout)
        self.assertIn("app 1.2.3", report.stdout)
        self.assertIn('{"status":"UP"}', report.stdout)
        self.assertNotIn("secret-token-value", self.evidence.read_text(encoding="utf-8"))
        self.assertNotIn("abc123", self.evidence.read_text(encoding="utf-8"))

    def test_failed_case_exits_one_and_renders_a_draft_naming_the_failure(self):
        missing = self.record("http", "--evidence", str(self.evidence), "--case", "Missing page",
                              "--url", f"{self.base_url}/missing", "--expect-status", "200")
        crashed = self.record("run", "--evidence", str(self.evidence), "--case", "Crashing command",
                              "--", sys.executable, "-c", "import sys; sys.exit(3)")

        report = self.render()

        self.assertEqual((missing.returncode, crashed.returncode), (1, 1))
        self.assertIn("0 of 2 cases passed", report.stdout)
        self.assertIn("## Document Status\ndraft", report.stdout)
        self.assertIn("Case 1 (Missing page) failed: expected status 200.", report.stdout)
        self.assertIn("exit code: 3", report.stdout)

    def test_unreachable_server_is_recorded_as_a_failure(self):
        self.server.shutdown()
        self.server.server_close()

        result = self.record("http", "--evidence", str(self.evidence), "--case", "Server down",
                             "--url", f"{self.base_url}/health", "--timeout-seconds", "5")

        self.assertEqual(result.returncode, 1)
        self.assertIn("no response", self.evidence.read_text(encoding="utf-8"))

    def test_bad_input_and_empty_evidence_exit_two(self):
        self.assertEqual(self.record("run", "--evidence", str(self.evidence), "--case", "Nothing").returncode, 2)
        self.assertEqual(self.record("http", "--evidence", str(self.evidence), "--case", "x",
                                     "--url", "ftp://example").returncode, 2)
        self.evidence.write_text("", encoding="utf-8")
        self.assertEqual(self.render().returncode, 2)

    def test_ac_tags_render_into_report_and_satisfy_case_coverage(self):
        http_result = self.record("http", "--evidence", str(self.evidence), "--case", "Health is UP",
                                  "--ac", "ac-1", "--ac", "AC-1", "--url", f"{self.base_url}/health",
                                  "--expect-text", '"UP"')
        command_result = self.record("run", "--evidence", str(self.evidence), "--case", "CLI prints version",
                                     "--ac", "AC-2", "--cwd", str(ROOT), "--", sys.executable, "-c",
                                     "print('app 1.2.3')")

        report = self.render()

        self.assertEqual((http_result.returncode, command_result.returncode), (0, 0))
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertIn("Health is UP [AC-1]", report.stdout)
        self.assertIn("**CLI prints version** [AC-2]", report.stdout)
        self.assertEqual(validate_verification_report_text(report.stdout), [])
        self.assertEqual(validate_case_coverage(report.stdout, ["AC-1", "AC-2"]), [])

    def test_report_commands_reject_retired_plan_option(self):
        invalid = self.render("--plan", "old.md")
        validator = subprocess.run(
            [sys.executable, "-B", str(SCRIPT.with_name("validate_verification_report.py")), "--plan", "old.md"],
            input="", capture_output=True, text=True, timeout=60,
        )
        for command in (invalid, validator):
            self.assertEqual(command.returncode, 2)
            self.assertIn("unrecognized arguments: --plan", command.stderr)
            self.assertEqual(command.stdout, "")

    def test_validator_accepts_explicit_dash_and_fails_fast_without_report_arg(self):
        candidate = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        spec = reviewed_spec(candidate, project="builder")
        spec_path = self.workspace / "spec.md"
        spec_path.write_text(spec, encoding="utf-8")
        self.record("run", "--evidence", str(self.evidence), "--case", "Footer", "--ac", "AC-1",
                    "--cwd", str(ROOT), "--", sys.executable, "-c", "print('ok')")
        rendered = self.render("--spec", str(spec_path))
        self.assertEqual(rendered.returncode, 0, rendered.stderr)

        validator = SCRIPT.with_name("validate_verification_report.py")
        valid_stdin = subprocess.run(
            [sys.executable, "-B", str(validator), "--spec", str(spec_path), "-"],
            input=rendered.stdout.encode("utf-8"),
            capture_output=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(valid_stdin.returncode, 0, valid_stdin.stdout.decode("utf-8", "replace"))

        process = subprocess.Popen(
            [sys.executable, "-B", str(validator), "--spec", str(spec_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            exit_code = process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
            self.fail("validate_verification_report.py hung on open stdin when report arg was omitted")
        finally:
            stderr_text = ""
            if process.stdin is not None:
                process.stdin.close()
            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                stderr_text = process.stderr.read().decode("utf-8", "replace")
                process.stderr.close()
        self.assertEqual(exit_code, 2, stderr_text)
        self.assertIn("Provide at least one report file path", stderr_text)

    def test_scoped_render_requires_recorded_coverage(self):
        self.record("http", "--evidence", str(self.evidence), "--case", "Readiness", "--ac", "AC-1",
                    "--url", f"{self.base_url}/health", "--expect-status", "200")
        self.assertEqual(0, self.render("--criteria-count", "1").returncode)
        missing = self.render("--criteria-count", "2")
        self.assertEqual(2, missing.returncode)
        self.assertIn("missing coverage for AC-2", missing.stderr)
        self.assertEqual("", missing.stdout)

    def test_case_name_cannot_substitute_for_recorded_tags(self):
        self.record("http", "--evidence", str(self.evidence), "--case", "Readiness [AC-1]",
                    "--url", f"{self.base_url}/health", "--expect-status", "200")
        self.assertEqual(2, self.render("--criteria-count", "1").returncode)

    def test_invalid_ac_exits_two_without_writing_evidence(self):
        result = self.record("run", "--evidence", str(self.evidence), "--case", "Bad criterion",
                             "--ac", "REQ-1", "--", sys.executable, "-c", "print('should not run')")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--ac must match AC-<number>", result.stderr)
        self.assertFalse(self.evidence.exists())

    def test_render_accepts_legacy_jsonl_without_criteria_field(self):
        legacy_line = (
            '{"case": "Legacy check", "kind": "command", "started_at": "2026-10-05T10:00:00+00:00", '
            '"elapsed_ms": 12, "sent": "app --version", "received": "exit code: 0\\n--- stdout ---\\n1.0", '
            '"passed": true, "expectation": "exit code 0", "working_directory": ".", "candidate_commit": "abc1234"}\n'
        )
        self.evidence.write_text(legacy_line, encoding="utf-8")

        report = self.render()

        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertEqual(report.stdout.splitlines()[0], "# Health endpoint: Verification Report")
        self.assertIn("Legacy check", report.stdout)
        self.assertEqual(validate_verification_report_text(report.stdout), [])


if __name__ == "__main__":
    unittest.main()
