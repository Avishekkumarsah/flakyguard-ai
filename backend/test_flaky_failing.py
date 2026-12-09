import time
import requests

def test_flaky_and_failing():
    print("\n=== Testing Flaky Project ===")
    with open("sample_projects/sample_flaky.zip", "rb") as f:
        r = requests.post("http://127.0.0.1:8000/api/projects/upload", files={"file": ("sample_flaky.zip", f, "application/zip")})
    assert r.status_code == 200
    flaky_proj = r.json()
    flaky_id = flaky_proj["id"]
    print("Uploaded flaky project:", flaky_id)

    # 10 repetitions for flaky detection
    r_run = requests.post(f"http://127.0.0.1:8000/api/projects/{flaky_id}/test-runs", json={"repetition_count": 10})
    assert r_run.status_code == 200
    flaky_session_id = r_run.json()["id"]
    print("Started flaky test session:", flaky_session_id)

    for i in range(40):
        time.sleep(1)
        r_status = requests.get(f"http://127.0.0.1:8000/api/test-runs/{flaky_session_id}")
        data = r_status.json()
        print(f"[{i+1}] status={data['session_status']} progress={data['completed_tests']}/{data['total_tests']}")
        if data["session_status"] in ("completed", "failed"):
            break

    assert data["session_status"] == "completed"
    r_analysis = requests.get(f"http://127.0.0.1:8000/api/test-runs/{flaky_session_id}/analysis")
    assert r_analysis.status_code == 200
    res = r_analysis.json()
    print("Flaky Analysis:", {k: res[k] for k in ["total_test_cases", "stable_count", "flaky_count", "consistently_failing_count"]})
    for a in res["analyses"]:
        print(f" -> {a['test_name']}: {a['classification']} (passed={a['passed_runs']}, failed={a['failed_runs']}) reason={a['possible_reason']}")

    print("\n=== Testing Failing Project ===")
    with open("sample_projects/sample_failing.zip", "rb") as f:
        r = requests.post("http://127.0.0.1:8000/api/projects/upload", files={"file": ("sample_failing.zip", f, "application/zip")})
    assert r.status_code == 200
    failing_id = r.json()["id"]

    r_run = requests.post(f"http://127.0.0.1:8000/api/projects/{failing_id}/test-runs", json={"repetition_count": 5})
    assert r_run.status_code == 200
    failing_session_id = r_run.json()["id"]

    for i in range(30):
        time.sleep(1)
        r_status = requests.get(f"http://127.0.0.1:8000/api/test-runs/{failing_session_id}")
        data = r_status.json()
        if data["session_status"] in ("completed", "failed"):
            break

    r_analysis = requests.get(f"http://127.0.0.1:8000/api/test-runs/{failing_session_id}/analysis")
    assert r_analysis.status_code == 200
    res = r_analysis.json()
    print("Failing Analysis:", {k: res[k] for k in ["total_test_cases", "stable_count", "flaky_count", "consistently_failing_count"]})
    for a in res["analyses"]:
        print(f" -> {a['test_name']}: {a['classification']} (passed={a['passed_runs']}, failed={a['failed_runs']}) reason={a['possible_reason']}")

    # Test Dashboard API
    print("\n=== Testing Dashboard API ===")
    r_dash = requests.get("http://127.0.0.1:8000/api/dashboard/stats")
    assert r_dash.status_code == 200
    print("Dashboard Stats:", r_dash.json()["stats"])
    print("Dashboard Executions:", r_dash.json()["execution_distribution"])

if __name__ == "__main__":
    test_flaky_and_failing()
