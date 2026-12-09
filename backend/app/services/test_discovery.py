import uuid
from pathlib import Path
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.test_case import TestCase
from app.adapters.pytest_adapter import PytestAdapter
from app.adapters.jest_adapter import JestAdapter
from app.adapters.vitest_adapter import VitestAdapter

class TestDiscoveryService:
    @staticmethod
    def get_adapter(framework: str):
        if framework == "pytest":
            return PytestAdapter()
        elif framework == "jest":
            return JestAdapter()
        elif framework == "vitest":
            return VitestAdapter()
        return None

    @classmethod
    def discover_tests(cls, project: Project, db: Session) -> tuple[list[TestCase], list[str], str]:
        """
        Discovers test files and test cases statically.
        Saves test cases to PostgreSQL.
        Returns (test_cases_list, test_files_list, status_message).
        """
        project_dir = Path(project.extracted_path)
        adapter = cls.get_adapter(project.detected_framework)

        if not adapter:
            return [], [], f"Framework '{project.detected_framework}' is not supported for automatic discovery."

        # Discover test files
        test_files = adapter.discover_test_files(project_dir)

        if not test_files:
            return [], [], "No existing test cases were found in this project. Please add test cases and upload the project again."

        # Discover individual test cases statically
        raw_test_cases = []
        if isinstance(adapter, PytestAdapter):
            raw_test_cases = adapter.discover_test_cases_from_ast(project_dir)
        elif isinstance(adapter, (JestAdapter, VitestAdapter)):
            raw_test_cases = adapter.discover_test_cases_statically(project_dir)

        if not raw_test_cases:
            # Fallback to test file level if AST/regex found no individual tests
            raw_test_cases = [(f"{f}::suite", f) for f in test_files]

        saved_cases = []
        # Query existing cases in DB to prevent duplicates
        existing_cases = {
            (tc.test_name, tc.test_file): tc 
            for tc in db.query(TestCase).filter(TestCase.project_id == project.id).all()
        }

        for test_name, test_file in raw_test_cases:
            key = (test_name, test_file)
            if key in existing_cases:
                saved_cases.append(existing_cases[key])
            else:
                tc = TestCase(
                    id=str(uuid.uuid4()),
                    project_id=project.id,
                    test_name=test_name,
                    test_file=test_file,
                    framework=project.detected_framework
                )
                db.add(tc)
                saved_cases.append(tc)

        db.commit()
        for tc in saved_cases:
            db.refresh(tc)

        message = f"Successfully discovered {len(saved_cases)} test cases across {len(test_files)} test files."
        return saved_cases, test_files, message
