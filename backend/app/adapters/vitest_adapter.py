import json
import os
import re
from pathlib import Path
from app.adapters.base_adapter import BaseTestAdapter, ParsedTestResult

class VitestAdapter(BaseTestAdapter):
    @property
    def framework_name(self) -> str:
        return "vitest"

    def get_test_command(self, project_dir: Path, output_file: str = "vitest_report.json") -> list[str]:
        # Run vitest once in non-watch mode with json reporter
        return [
            "npx", "vitest", "run",
            "--reporter=json",
            f"--outputFile={output_file}"
        ]

    def discover_test_files(self, project_dir: Path) -> list[str]:
        """Discover Vitest test files (.test.ts, .spec.ts, .test.js, .spec.js)."""
        test_files = []
        exclude_dirs = {"node_modules", ".git", "dist", "build", ".next", ".cache"}
        test_pattern = re.compile(r"(\.test\.|\.spec\.)[jt]sx?$")

        for root, dirs, files in os.walk(project_dir):
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith(".")]
            for f in files:
                if test_pattern.search(f):
                    full_path = Path(root) / f
                    rel_path = full_path.relative_to(project_dir).as_posix()
                    test_files.append(rel_path)
        return sorted(test_files)

    def discover_test_cases_statically(self, project_dir: Path) -> list[tuple[str, str]]:
        """Statically find it('...') and test('...') titles."""
        discovered = []
        test_files = self.discover_test_files(project_dir)
        pattern = re.compile(r"""(?:it|test)\s*\(\s*['"`](.*?)['"`]""")

        for rel_file in test_files:
            file_path = project_dir / rel_file
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                matches = pattern.findall(content)
                if matches:
                    for title in matches:
                        discovered.append((f"{rel_file}::{title}", rel_file))
                else:
                    discovered.append((f"{rel_file}::suite", rel_file))
            except Exception:
                discovered.append((f"{rel_file}::suite", rel_file))
        return discovered

    def parse_report(self, report_path: Path, raw_stdout: str = "", raw_stderr: str = "") -> list[ParsedTestResult]:
        """Parse Vitest JSON output file."""
        results: list[ParsedTestResult] = []

        if not report_path.exists():
            error_msg = raw_stderr.strip() or raw_stdout.strip() or "Vitest failed to generate JSON test report."
            results.append(ParsedTestResult(
                test_name="VitestExecutionError",
                test_file="global",
                status="error",
                duration=0.0,
                error_message=error_msg,
                stdout=raw_stdout,
                stderr=raw_stderr
            ))
            return results

        try:
            content = report_path.read_text(encoding="utf-8", errors="replace")
            data = json.loads(content)
            test_results = data.get("testResults", [])

            for suite in test_results:
                suite_name = suite.get("name", "unknown_suite")
                rel_suite_file = Path(suite_name).name
                assertion_results = suite.get("assertionResults", [])

                if not assertion_results:
                    message = suite.get("message", "")
                    status = "failed" if suite.get("status") == "failed" else "passed"
                    results.append(ParsedTestResult(
                        test_name=f"{rel_suite_file}::suite",
                        test_file=rel_suite_file,
                        status=status,
                        duration=float(suite.get("duration", 0.0) or 0.0) / 1000.0,
                        error_message=message if message else None,
                        stdout=raw_stdout,
                        stderr=raw_stderr
                    ))
                    continue

                for test in assertion_results:
                    title = test.get("fullName") or test.get("title", "unnamed_test")
                    test_name = f"{rel_suite_file}::{title}"
                    status_raw = test.get("status", "failed")
                    if status_raw == "passed":
                        status = "passed"
                    elif status_raw in ("pending", "skipped", "todo"):
                        status = "skipped"
                    else:
                        status = "failed"

                    duration_ms = test.get("duration", 0.0) or 0.0
                    duration = float(duration_ms) / 1000.0

                    failure_messages = test.get("failureMessages", [])
                    error_message = "\n".join(failure_messages) if failure_messages else None

                    results.append(ParsedTestResult(
                        test_name=test_name,
                        test_file=rel_suite_file,
                        status=status,
                        duration=duration,
                        error_message=error_message,
                        stdout=raw_stdout,
                        stderr=raw_stderr
                    ))

        except Exception as e:
            results.append(ParsedTestResult(
                test_name="ReportJSONParseError",
                test_file="global",
                status="error",
                duration=0.0,
                error_message=f"Failed to parse Vitest report: {str(e)}",
                stdout=raw_stdout,
                stderr=raw_stderr
            ))

        return results
