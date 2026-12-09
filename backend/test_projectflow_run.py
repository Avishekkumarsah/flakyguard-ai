import os
import time
import requests

PORT = int(os.getenv("BACKEND_PORT", 8001))
BASE = f"http://127.0.0.1:{PORT}/api"

def run_projectflow():
    projects = requests.get(f"{BASE}/projects").json()
    pf = next(p for p in projects if p["project_name"] == "projectflow")
    print(f"Project: {pf['id']} | {pf['detected_language']} | {pf['detected_framework']} | {pf['total_test_cases']} tests")

    r_run = requests.post(f"{BASE}/projects/{pf['id']}/test-runs", json={"repetition_count": 5})
    assert r_run.status_code == 200, f"Failed to start run: {r_run.text}"
    run_id = r_run.json()["id"]
    print("Initiated session:", run_id)

    for i in range(30):
        time.sleep(1)
        status_data = requests.get(f"{BASE}/test-runs/{run_id}").json()
        print(f"[{i+1}] status={status_data['session_status']}, progress={status_data['completed_tests']}/{status_data['total_tests']} ({status_data['progress_percentage']}%)")
        if status_data["session_status"] in ("completed", "failed"):
            break

    assert status_data["session_status"] == "completed", f"Session ended with status: {status_data}"

    r_analysis = requests.get(f"{BASE}/test-runs/{run_id}/analysis")
    assert r_analysis.status_code == 200
    res = r_analysis.json()
    print("Analysis summary:", {k: res[k] for k in ["total_test_cases", "stable_count", "flaky_count", "consistently_failing_count"]})
    for a in res["analyses"]:
        print(f" * {a['test_name']}: {a['classification']} (passed={a['passed_runs']}, failed={a['failed_runs']}) reason={a['possible_reason']}")

    print("\nPROJECTFLOW REPEATED RUN AND FLAKY ANALYSIS SUCCEEDED 100%!")

if __name__ == "__main__":
    run_projectflow()
