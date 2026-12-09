import ast
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional
from app.adapters.base_adapter import BaseTestAdapter, ParsedTestResult

class PytestAdapter(BaseTestAdapter):
    @property
    def framework_name(self) -> str:
        return "pytest"

    def get_test_command(self, project_dir: Path, output_file: str = "report.xml") -> list[str]:
        # Uses python -m pytest with junitxml
        return [
            "python", "-m", "pytest",
            f"--junitxml={output_file}",
            "-v",
            "--tb=short"
        ]

    def discover_test_files(self, project_dir: Path) -> list[str]:
        """Discover all python test files relative to project_dir."""
        test_files = []
        exclude_dirs = {".venv", "venv", "__pycache__", ".git", ".pytest_cache", "site-packages", "node_modules"}
        
        for root, dirs, files in os.walk(project_dir):
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith(".")]
            for f in files:
                if (f.startswith("test_") or f.endswith("_test.py")) and f.endswith(".py"):
                    full_path = Path(root) / f
                    rel_path = full_path.relative_to(project_dir).as_posix()
                    test_files.append(rel_path)
        return sorted(test_files)

    def discover_test_cases_from_ast(self, project_dir: Path) -> list[tuple[str, str]]:
        """
        Statically discover test case names without executing code (security-first).
        Returns list of (test_name, test_file_relative_path).
        """
        discovered = []
        test_files = self.discover_test_files(project_dir)
        for rel_file in test_files:
            file_path = project_dir / rel_file
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                tree = ast.parse(content, filename=rel_file)
                for node in tree.body:
                    if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                        discovered.append((f"{rel_file}::{node.name}", rel_file))
                    elif isinstance(node, ast.ClassDef) and (node.name.startswith("Test") or node.name.endswith("Test")):
                        for item in node.body:
                            if isinstance(item, ast.FunctionDef) and item.name.startswith("test_"):
                                discovered.append((f"{rel_file}::{node.name}::{item.name}", rel_file))
            except Exception:
                # If AST parsing fails, fallback to file-level
                discovered.append((f"{rel_file}::all_tests", rel_file))
        return discovered

    def parse_report(self, report_path: Path, raw_stdout: str = "", raw_stderr: str = "") -> list[ParsedTestResult]:
        """Parse pytest JUnit XML report."""
        results: list[ParsedTestResult] = []
        
        if not report_path.exists():
            # If report is missing, maybe execution completely crashed
            error_msg = raw_stderr.strip() or raw_stdout.strip() or "Pytest failed to generate JUnit XML report."
            results.append(ParsedTestResult(
                test_name="TestSuiteExecutionError",
                test_file="global",
                status="error",
                duration=0.0,
                error_message=error_msg,
                stdout=raw_stdout,
                stderr=raw_stderr
            ))
            return results

        try:
            tree = ET.parse(report_path)
            root = tree.getroot()

            # Handle both <testsuites> and single <testsuite> root
            testcases = root.findall(".//testcase")
            if not testcases and root.tag == "testcase":
                testcases = [root]

            for tc in testcases:
                name = tc.get("name", "unknown_test")
                classname = tc.get("classname", "")
                file_attr = tc.get("file", "")
                
                # Build canonical test name
                if file_attr and classname:
                    test_name = f"{file_attr}::{name}"
                    test_file = file_attr
                elif classname:
                    test_name = f"{classname}::{name}"
                    test_file = classname.replace(".", "/") + ".py"
                else:
                    test_name = name
                    test_file = "test_unknown.py"

                try:
                    duration = float(tc.get("time", "0.0") or 0.0)
                except ValueError:
                    duration = 0.0

                failure = tc.find("failure")
                error = tc.find("error")
                skipped = tc.find("skipped")
                system_out = tc.find("system-out")
                system_err = tc.find("system-err")

                tc_stdout = (system_out.text if system_out is not None and system_out.text else "")
                tc_stderr = (system_err.text if system_err is not None and system_err.text else "")

                if failure is not None:
                    status = "failed"
                    error_message = failure.get("message") or (failure.text or "").strip()
                    if failure.text and failure.text.strip():
                        error_message = f"{error_message}\n{failure.text.strip()}".strip()
                elif error is not None:
                    status = "error"
                    error_message = error.get("message") or (error.text or "").strip()
                elif skipped is not None:
                    status = "skipped"
                    error_message = skipped.get("message") or "Test skipped"
                else:
                    status = "passed"
                    error_message = None

                results.append(ParsedTestResult(
                    test_name=test_name,
                    test_file=test_file,
                    status=status,
                    duration=duration,
                    error_message=error_message,
                    stdout=tc_stdout or raw_stdout,
                    stderr=tc_stderr or raw_stderr
                ))

        except ET.ParseError as e:
            results.append(ParsedTestResult(
                test_name="ReportXMLParseError",
                test_file="global",
                status="error",
                duration=0.0,
                error_message=f"Failed to parse JUnit XML report: {str(e)}",
                stdout=raw_stdout,
                stderr=raw_stderr
            ))

        return results
