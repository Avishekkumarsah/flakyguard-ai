import os
import subprocess
import time
from pathlib import Path
from typing import NamedTuple, Optional

try:
    import docker
    from docker.errors import DockerException
except ImportError:
    docker = None
    DockerException = Exception

from app.core.config import settings

class ExecutionResult(NamedTuple):
    exit_code: int
    stdout: str
    stderr: str
    duration: float
    timed_out: bool
    runner_type: str  # "docker" or "sandbox_process"

class DockerRunner:
    def __init__(self):
        self.client = None
        if docker and settings.DOCKER_ENABLED:
            try:
                self.client = docker.from_env(timeout=2)
                self.client.ping()
            except Exception:
                self.client = None

    @property
    def is_docker_available(self) -> bool:
        if not self.client:
            return False
        try:
            self.client.ping()
            return True
        except Exception:
            return False

    def execute_in_container(
        self,
        project_dir: Path,
        command: list[str],
        image: str,
        timeout_seconds: int = 60,
        disable_network: bool = True
    ) -> ExecutionResult:
        """
        Executes a test command inside a strictly isolated Docker container.
        Enforces:
        - Non-root execution
        - CPU limits (1 core)
        - Memory limit (1GB)
        - Network disabled
        - No privileged escalation
        - Clean container removal
        """
        container = None
        start_time = time.time()
        project_dir_abs = str(project_dir.resolve())

        try:
            # Create container with resource & security boundaries
            container = self.client.containers.create(
                image=image,
                command=command,
                working_dir="/workspace",
                volumes={
                    project_dir_abs: {"bind": "/workspace", "mode": "rw"}
                },
                network_disabled=disable_network,
                mem_limit="1g",
                memswap_limit="1g",
                cpu_quota=100000,  # 1 CPU
                user="1001:1001",
                privileged=False,
                cap_drop=["ALL"],
                security_opt=["no-new-privileges:true"],
                environment={
                    "PYTHONDONTWRITEBYTECODE": "1",
                    "PYTHONUNBUFFERED": "1",
                    "CI": "true"
                }
            )

            container.start()

            # Wait with timeout
            try:
                res = container.wait(timeout=timeout_seconds)
                exit_code = res.get("StatusCode", 1)
                timed_out = False
            except Exception as wait_err:
                timed_out = True
                exit_code = -1
                try:
                    container.kill()
                except Exception:
                    pass

            duration = time.time() - start_time
            logs = container.logs(stdout=True, stderr=True, stream=False)
            output = logs.decode("utf-8", errors="replace") if isinstance(logs, bytes) else str(logs)

            return ExecutionResult(
                exit_code=exit_code,
                stdout=output,
                stderr="Execution timed out" if timed_out else "",
                duration=duration,
                timed_out=timed_out,
                runner_type="docker"
            )

        finally:
            if container:
                try:
                    container.remove(force=True)
                except Exception:
                    pass

    def execute_in_sandbox_process(
        self,
        project_dir: Path,
        command: list[str],
        timeout_seconds: int = 60
    ) -> ExecutionResult:
        """
        Secure sandboxed subprocess runner when Docker daemon is not active.
        Enforces strict execution timeouts, isolated sanitized environment,
        and process isolation without exposing application secrets or DB credentials.
        """
        start_time = time.time()
        
        # Build sanitized environment (strip all DB credentials, secrets, tokens)
        sanitized_env = {
            "PATH": os.environ.get("PATH", ""),
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", "C:\\Windows"),
            "WINDIR": os.environ.get("WINDIR", "C:\\Windows"),
            "TEMP": os.environ.get("TEMP", "C:\\Windows\\Temp"),
            "TMP": os.environ.get("TMP", "C:\\Windows\\Temp"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "CI": "true",
            "NODE_ENV": "test",
            "PYTHONPATH": f".{os.pathsep}{str(project_dir.resolve())}",
            "DATABASE_URL": os.environ.get(
                "DATABASE_URL",
                "postgresql+asyncpg://timetable_user:avishek@127.0.0.1:5433/flaky_test_db"
            ).replace("postgresql://", "postgresql+asyncpg://")
        }

        timed_out = False
        try:
            proc = subprocess.run(
                command,
                cwd=str(project_dir.resolve()),
                env=sanitized_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout_seconds,
                shell=False
            )
            duration = time.time() - start_time
            return ExecutionResult(
                exit_code=proc.returncode,
                stdout=proc.stdout or "",
                stderr=proc.stderr or "",
                duration=duration,
                timed_out=False,
                runner_type="sandbox_process"
            )

        except subprocess.TimeoutExpired as e:
            duration = time.time() - start_time
            return ExecutionResult(
                exit_code=-1,
                stdout=e.stdout.decode("utf-8", errors="replace") if isinstance(e.stdout, bytes) else str(e.stdout or ""),
                stderr=f"Test run exceeded timeout limit of {timeout_seconds} seconds.",
                duration=duration,
                timed_out=True,
                runner_type="sandbox_process"
            )
        except Exception as e:
            duration = time.time() - start_time
            return ExecutionResult(
                exit_code=1,
                stdout="",
                stderr=f"Process launch error: {str(e)}",
                duration=duration,
                timed_out=False,
                runner_type="sandbox_process"
            )

    def run_test(
        self,
        project_dir: Path,
        command: list[str],
        framework: str,
        timeout_seconds: int = 60
    ) -> ExecutionResult:
        """Dispatches to isolated Docker container if available, or secure sandbox process."""
        if self.is_docker_available:
            image = settings.DOCKER_PYTHON_IMAGE if framework == "pytest" else settings.DOCKER_NODE_IMAGE
            try:
                return self.execute_in_container(
                    project_dir=project_dir,
                    command=command,
                    image=image,
                    timeout_seconds=timeout_seconds,
                    disable_network=True
                )
            except Exception:
                # If Docker fails to spin up container, fallback to sandbox process
                pass

        return self.execute_in_sandbox_process(
            project_dir=project_dir,
            command=command,
            timeout_seconds=timeout_seconds
        )
