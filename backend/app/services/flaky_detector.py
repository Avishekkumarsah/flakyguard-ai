import numpy as np
import pandas as pd
from typing import NamedTuple, Optional
from sklearn.ensemble import IsolationForest

class FlakyAnalysisResult(NamedTuple):
    classification: str
    failure_rate: float
    average_duration: float
    duration_variation: float  # standard deviation
    anomaly_score: float
    is_flaky: bool
    explanation: str

class FlakyDetector:
    MIN_RUNS_FOR_ANALYSIS = 3

    @staticmethod
    def analyze_test_executions(
        executions: list[dict],
        all_suite_features: Optional[list[dict]] = None
    ) -> FlakyAnalysisResult:
        """
        Analyzes the execution history of a single test case across session repetitions.
        
        executions: list of dicts with keys:
            - status: "passed", "failed", "interrupted", "error", "skipped"
            - duration: float (seconds)
            - error_message: str or None
        """
        total_runs = len(executions)

        if total_runs == 0:
            return FlakyAnalysisResult(
                classification="Not Executed",
                failure_rate=0.0,
                average_duration=0.0,
                duration_variation=0.0,
                anomaly_score=0.0,
                is_flaky=False,
                explanation="This test was not executed in the current session."
            )

        if total_runs < FlakyDetector.MIN_RUNS_FOR_ANALYSIS:
            passed = sum(1 for e in executions if e["status"] == "passed")
            failed = sum(1 for e in executions if e["status"] in ("failed", "error"))
            durations = [e["duration"] for e in executions if e["duration"] is not None]
            avg_d = float(np.mean(durations)) if durations else 0.0
            fail_rate = (failed / total_runs) if total_runs > 0 else 0.0

            return FlakyAnalysisResult(
                classification="Insufficient Data",
                failure_rate=fail_rate,
                average_duration=avg_d,
                duration_variation=0.0,
                anomaly_score=0.0,
                is_flaky=False,
                explanation="Insufficient execution history for reliable flaky-test analysis (minimum 3 runs required)."
            )

        # Count statuses
        passed_count = sum(1 for e in executions if e["status"] == "passed")
        failed_count = sum(1 for e in executions if e["status"] in ("failed", "error"))
        interrupted_count = sum(1 for e in executions if e["status"] == "interrupted")
        skipped_count = sum(1 for e in executions if e["status"] == "skipped")

        # Exclude interrupted executions from standard pass/fail calculations
        valid_runs = passed_count + failed_count
        failure_rate = (failed_count / valid_runs) if valid_runs > 0 else 0.0

        durations = [float(e["duration"]) for e in executions if e["duration"] is not None]
        if durations:
            avg_duration = float(np.mean(durations))
            duration_std = float(np.std(durations))
            max_duration = float(np.max(durations))
            min_duration = float(np.min(durations))
        else:
            avg_duration = 0.0
            duration_std = 0.0
            max_duration = 0.0
            min_duration = 0.0

        # Check for timeout errors
        timeout_count = sum(
            1 for e in executions 
            if e.get("error_message") and any(w in str(e["error_message"]).lower() for w in ["timeout", "timed out"])
        )
        timeout_freq = (timeout_count / total_runs) if total_runs > 0 else 0.0

        # Anomaly Detection using Isolation Forest
        anomaly_score = 0.0
        feature_vector = [
            failure_rate,
            avg_duration,
            duration_std,
            max_duration,
            min_duration,
            timeout_freq,
            (failed_count / total_runs)
        ]

        if all_suite_features and len(all_suite_features) >= 4:
            try:
                X = pd.DataFrame(all_suite_features).fillna(0.0).values
                clf = IsolationForest(contamination=0.15, random_state=42)
                clf.fit(X)
                # decision_function: lower score means more anomalous
                score = clf.decision_function([feature_vector])[0]
                # Normalize anomaly score between 0.0 (normal) and 1.0 (highly anomalous)
                anomaly_score = float(max(0.0, min(1.0, -score + 0.5)))
            except Exception:
                anomaly_score = 0.0
        else:
            # Heuristic anomaly score based on duration variance and inconsistency
            if avg_duration > 0 and (duration_std / avg_duration > 1.5):
                anomaly_score = min(0.9, (duration_std / avg_duration) * 0.3)
            elif 0.0 < failure_rate < 1.0:
                anomaly_score = 0.75

        # Transparent Classification Decision Rules
        if passed_count > 0 and failed_count > 0:
            classification = "Suspected Flaky Test"
            is_flaky = True
            explanation = (
                f"Inconsistent execution outcomes detected across {total_runs} runs: "
                f"{passed_count} Passed, {failed_count} Failed. "
                f"Failure rate: {failure_rate * 100:.1f}%. "
                f"Execution duration variation: ±{duration_std:.2f}s."
            )
        elif passed_count > 0 and failed_count == 0:
            classification = "Stable Passing Test"
            is_flaky = False
            explanation = (
                f"Consistently passed across all {passed_count} executed runs. "
                f"Average duration: {avg_duration:.3f}s (std: {duration_std:.3f}s)."
            )
        elif failed_count > 0 and passed_count == 0:
            classification = "Consistently Failing Test"
            is_flaky = False
            explanation = (
                f"Consistently failed in all {failed_count} executed runs. "
                f"This indicates a deterministic defect rather than flakiness."
            )
        else:
            classification = "Insufficient Data"
            is_flaky = False
            explanation = f"Insufficient valid executions (Interrupted: {interrupted_count}, Skipped: {skipped_count})."

        return FlakyAnalysisResult(
            classification=classification,
            failure_rate=failure_rate,
            average_duration=avg_duration,
            duration_variation=duration_std,
            anomaly_score=anomaly_score,
            is_flaky=is_flaky,
            explanation=explanation
        )
