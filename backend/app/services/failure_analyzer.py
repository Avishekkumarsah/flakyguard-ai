import re
from typing import NamedTuple, Optional

class FailureDiagnostic(NamedTuple):
    failure_type: str
    possible_reason: str
    suggested_investigation: str

class FailureAnalyzer:
    @staticmethod
    def analyze_failure(
        error_message: Optional[str],
        stdout: Optional[str] = "",
        stderr: Optional[str] = "",
        is_flaky: bool = False
    ) -> FailureDiagnostic:
        combined_text = f"{error_message or ''}\n{stderr or ''}\n{stdout or ''}".lower()

        if not combined_text.strip():
            return FailureDiagnostic(
                failure_type="Unknown Failure",
                possible_reason="Unable to identify the exact reason. Please inspect the execution logs.",
                suggested_investigation="Review the raw standard output and standard error logs for details."
            )

        # 1. Timeout
        if any(p in combined_text for p in ["timeout", "timed out", "timeoutexpired", "deadline exceeded"]):
            return FailureDiagnostic(
                failure_type="Timeout",
                possible_reason="The test exceeded the allotted execution time limit, potentially due to slow asynchronous operations, unresponsive external endpoints, or deadlocks.",
                suggested_investigation="Check whether the application or test awaits asynchronous tasks, page renders, or network calls with appropriate timeouts and retry limits."
            )

        # 2. Network-related failure
        if any(p in combined_text for p in [
            "connection refused", "connection reset", "econnrefused", "enotfound",
            "failed to establish a new connection", "socket.gaierror", "httpconnectionpool",
            "name or service not known"
        ]):
            return FailureDiagnostic(
                failure_type="Network-related failure",
                possible_reason="The test attempted to communicate with an external network endpoint or server that was unavailable or blocked.",
                suggested_investigation="Ensure external network requests are properly mocked or stubbed, as isolated test runners execute without public internet access."
            )

        # 3. Database connection failure
        if any(p in combined_text for p in [
            "could not connect to server", "database error", "operationalerror",
            "psycopg2.operationalerror", "connection to server at", "sequelizeconnectionerror",
            "mongooseserverselectionerror", "sqlite3.operationalerror"
        ]):
            return FailureDiagnostic(
                failure_type="Database connection failure",
                possible_reason="The test attempted to communicate with a database server that could not be reached or required credentials not available in the test environment.",
                suggested_investigation="Verify test database fixtures, mock database connections, or use an in-memory/isolated test fixture."
            )

        # 4. Missing dependency / module import error
        if any(p in combined_text for p in [
            "modulenotfounderror", "importerror", "cannot find module", "module_not_found",
            "no module named"
        ]):
            match = re.search(r"(?:no module named|cannot find module)\s+['\"]?([a-zA-Z0-9_\-\./]+)['\"]?", combined_text)
            missing_pkg = f" '{match.group(1)}'" if match else ""
            return FailureDiagnostic(
                failure_type="Missing dependency",
                possible_reason=f"A required module or package{missing_pkg} is not installed in the test environment.",
                suggested_investigation="Ensure all test dependencies are declared in requirements.txt or package.json."
            )

        # 5. File not found / Missing file error
        if any(p in combined_text for p in [
            "filenotfounderror", "no such file or directory", "enoent"
        ]):
            return FailureDiagnostic(
                failure_type="File-not-found error",
                possible_reason="The test attempted to access a file or path that does not exist in the isolated test workspace.",
                suggested_investigation="Verify that file paths in the tests are relative to the project root and do not assume absolute paths on developer workstations."
            )

        # 6. Assertion Failure
        if any(p in combined_text for p in [
            "assertionerror", "assert ", "expect(", "received:", "expected:"
        ]):
            reason = "The actual outcome of the application logic did not match the expected assertion."
            if is_flaky:
                reason += " Because this test passes on some runs and fails on others, it likely depends on non-deterministic state, race conditions, or unseeded random values."
            return FailureDiagnostic(
                failure_type="Assertion failure",
                possible_reason=reason,
                suggested_investigation="Check whether the test relies on execution order, timing delays, shared mutable state between tests, or unseeded random generators."
            )

        # 7. Environment configuration problem
        if any(p in combined_text for p in [
            "permission denied", "eacces", "env variable not found", "keyerror",
            "missing required environment variable"
        ]):
            return FailureDiagnostic(
                failure_type="Environment configuration problem",
                possible_reason="The test expects specific environment variables or file permissions that are missing.",
                suggested_investigation="Review the test setup for required .env variables or permissions and supply default fallback values."
            )

        # 8. Application Exception
        if any(p in combined_text for p in [
            "typeerror", "valueerror", "attributeerror", "zerodivisionerror",
            "nullpointerexception", "unhandled rejection", "referenceerror"
        ]):
            return FailureDiagnostic(
                failure_type="Application exception",
                possible_reason="An unhandled application exception or runtime error occurred during test execution.",
                suggested_investigation="Inspect the traceback to identify the exact line of application code raising the unhandled exception."
            )

        # Default fallback
        return FailureDiagnostic(
            failure_type="Unknown failure",
            possible_reason="Unable to identify the exact reason. Please inspect the execution logs.",
            suggested_investigation="Inspect the full stderr and stdout logs to diagnose this failure."
        )
