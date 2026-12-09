import json
import os
from pathlib import Path
from typing import NamedTuple, Optional
from app.services.upload_service import to_extended_path

class AnalysisResult(NamedTuple):
    language: str
    framework: str
    is_supported: bool
    dependency_files: list[str]
    test_directories: list[str]
    available_test_commands: list[str]
    test_subpath: Optional[str]
    message: str

class ProjectAnalyzer:
    @staticmethod
    def _inspect_directory(target_dir: Path) -> dict:
        """Inspects a single directory for framework indicator files and test directories."""
        try:
            files = {f.name: f for f in target_dir.iterdir() if f.is_file()}
            dirs = {d.name: d for d in target_dir.iterdir() if d.is_dir()}
        except Exception:
            return {}

        has_pytest = (
            any(f in files for f in ["pytest.ini", "setup.cfg", "pyproject.toml"])
            or "tests" in dirs or "test" in dirs
        )
        if not has_pytest:
            # Check for any test_*.py files
            for root, _, fs in os.walk(to_extended_path(target_dir)):
                if any((f.startswith("test_") or f.endswith("_test.py")) and f.endswith(".py") for f in fs):
                    has_pytest = True
                    break

        pkg_json_file = files.get("package.json")
        pkg_data = {}
        if pkg_json_file:
            try:
                pkg_data = json.loads(pkg_json_file.read_text(encoding="utf-8", errors="replace"))
            except Exception:
                pass

        deps = {**pkg_data.get("dependencies", {}), **pkg_data.get("devDependencies", {})}
        scripts = pkg_data.get("scripts", {})

        has_vitest = any(f in files for f in ["vitest.config.ts", "vitest.config.js", "vitest.config.mjs"]) or "vitest" in deps or any("vitest" in s for s in scripts.values())
        has_jest = any(f in files for f in ["jest.config.js", "jest.config.ts", "jest.config.json", "jest.config.cjs"]) or "jest" in deps or any("jest" in s for s in scripts.values())

        return {
            "has_pytest": has_pytest,
            "has_vitest": has_vitest,
            "has_jest": has_jest,
            "files": files,
            "dirs": dirs,
            "pkg_data": pkg_data
        }

    @classmethod
    def analyze_project(cls, project_dir: Path) -> AnalysisResult:
        extended_dir = Path(to_extended_path(project_dir))
        if not extended_dir.exists():
            return AnalysisResult(
                language="unknown",
                framework="unknown",
                is_supported=False,
                dependency_files=[],
                test_directories=[],
                available_test_commands=[],
                test_subpath=None,
                message="Project directory does not exist."
            )

        # 1. First inspect root directory
        root_info = cls._inspect_directory(extended_dir)
        target_info = root_info
        test_subpath = None
        inspect_dir = extended_dir

        # 2. If root doesn't have a supported test framework, scan subdirectories (monorepo / fullstack)
        # Prioritize directories like 'backend', 'server', 'api' or any folder containing pytest/vitest/jest
        if not (root_info.get("has_pytest") or root_info.get("has_vitest") or root_info.get("has_jest")):
            subdirs = [d for d in extended_dir.iterdir() if d.is_dir() and not d.name.startswith(".")]
            # Sort subdirs so 'backend', 'server', 'api', 'tests' are checked first
            subdirs.sort(key=lambda d: 0 if d.name.lower() in ["backend", "server", "api", "tests"] else 1)

            for sd in subdirs:
                sd_info = cls._inspect_directory(sd)
                if sd_info.get("has_pytest") or sd_info.get("has_vitest") or sd_info.get("has_jest"):
                    target_info = sd_info
                    test_subpath = sd.name
                    inspect_dir = sd
                    break

        files = target_info.get("files", {})
        dirs = target_info.get("dirs", {})
        pkg_data = target_info.get("pkg_data", {})

        dependency_files = []
        test_directories = [d for d in ["tests", "test", "__tests__", "spec"] if d in dirs]
        available_test_commands = []
        detected_language = "unknown"
        detected_framework = "unknown"

        python_indicator_files = ["requirements.txt", "pyproject.toml", "setup.py", "setup.cfg", "pytest.ini"]
        for f in python_indicator_files:
            if f in files:
                rel = f"{test_subpath}/{f}" if test_subpath else f
                dependency_files.append(rel)

        if "package.json" in files:
            rel = f"{test_subpath}/package.json" if test_subpath else "package.json"
            dependency_files.append(rel)

        # Decide framework
        if target_info.get("has_pytest"):
            detected_language = "Python"
            detected_framework = "pytest"
            available_test_commands.append("pytest -v")
        elif target_info.get("has_vitest"):
            has_ts = "tsconfig.json" in files or any(f.endswith(".ts") for f in os.listdir(inspect_dir))
            detected_language = "TypeScript" if has_ts else "JavaScript"
            detected_framework = "vitest"
            available_test_commands.append("npx vitest run")
        elif target_info.get("has_jest"):
            has_ts = "tsconfig.json" in files or any(f.endswith(".ts") for f in os.listdir(inspect_dir))
            detected_language = "TypeScript" if has_ts else "JavaScript"
            detected_framework = "jest"
            available_test_commands.append("npx jest")
        elif "package.json" in files:
            detected_language = "JavaScript"
            detected_framework = "unsupported_js"

        is_supported = detected_framework in ["pytest", "jest", "vitest"]
        if is_supported:
            location_note = f" (in '{test_subpath}/' directory)" if test_subpath else ""
            message = f"{detected_language} project with {detected_framework.capitalize()} framework detected{location_note}."
        elif detected_language != "unknown":
            message = f"Detected {detected_language}, but testing framework '{detected_framework}' is not currently supported. Supported frameworks are Pytest, Jest, and Vitest."
        else:
            message = "Unable to identify project language or testing framework. Please upload a standard Python (Pytest), JavaScript (Jest), or TypeScript (Vitest) project."

        return AnalysisResult(
            language=detected_language,
            framework=detected_framework,
            is_supported=is_supported,
            dependency_files=dependency_files,
            test_directories=test_directories,
            available_test_commands=available_test_commands,
            test_subpath=test_subpath,
            message=message
        )
