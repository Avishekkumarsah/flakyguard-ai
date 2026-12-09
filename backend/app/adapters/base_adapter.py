from abc import ABC, abstractmethod
from typing import NamedTuple, Optional
from pathlib import Path

class ParsedTestResult(NamedTuple):
    test_name: str
    test_file: str
    status: str  # passed, failed, error, skipped, interrupted
    duration: float
    error_message: Optional[str] = None
    stdout: Optional[str] = None
    stderr: Optional[str] = None

class BaseTestAdapter(ABC):
    @property
    @abstractmethod
    def framework_name(self) -> str:
        """Name of the framework (pytest, jest, vitest)."""
        pass

    @abstractmethod
    def get_test_command(self, project_dir: Path, output_file: str) -> list[str]:
        """Return the CLI command to execute tests and produce machine-readable report."""
        pass

    @abstractmethod
    def parse_report(self, report_path: Path, raw_stdout: str = "", raw_stderr: str = "") -> list[ParsedTestResult]:
        """Parse the test report file (XML/JSON) and return standardized test results."""
        pass

    @abstractmethod
    def discover_test_files(self, project_dir: Path) -> list[str]:
        """Discover all test file paths relative to project root."""
        pass
