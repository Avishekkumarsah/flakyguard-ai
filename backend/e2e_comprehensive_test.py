import os
import sys
import time
import requests

PORT = int(os.getenv("BACKEND_PORT", 8001))
BASE_API = f"http://127.0.0.1:{PORT}/api"
FRONTEND_URL = "http://localhost:5173"

def run_e2e_suite():
    print("=" * 60)
    print("AI-BASED FLAKY TEST DETECTION SYSTEM - END-TO-END AUTOMATED VERIFICATION")
    print("=" * 60)

    # 1. Health check
    print("\n[Step 1] Verifying Backend Health...")
    r = requests.get(f"{BASE_API}/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print(" -> Health check passed:", r.json())

    # 2. Frontend verification
    print("\n[Step 2] Verifying Frontend Server & Static Assets...")
    r_front = requests.get(FRONTEND_URL)
    assert r_front.status_code == 200, f"Frontend check failed: {r_front.status_code}"
    assert "AI-Based Flaky Test Detection System" in r_front.text
    print(" -> Frontend React Vite App running cleanly at", FRONTEND_URL)

    # 3. Upload & Discovery - Project D (No Test Files)
    print("\n[Step 3] Uploading Project D (No Tests Project)...")
    with open("sample_projects/sample_no_tests.zip", "rb") as f:
        r = requests.post(f"{BASE_API}/projects/upload", files={"file": ("sample_no_tests.zip", f, "application/zip")})
    assert r.status_code == 200
    p_no_tests = r.json()
    r_tests = requests.get(f"{BASE_API}/projects/{p_no_tests['id']}/tests")
    assert r_tests.status_code == 200
    no_tests_msg = r_tests.json()["message"]
    print(" -> No Tests message:", no_tests_msg)
    assert "No existing test cases were found in this project" in no_tests_msg

    # 4. Upload & Discovery - Project A (Stable Project)
    print("\n[Step 4] Uploading Project A (Stable Calculator Project)...")
    with open("sample_projects/sample_stable.zip", "rb") as f:
        r = requests.post(f"{BASE_API}/projects/upload", files={"file": ("sample_stable.zip", f, "application/zip")})
    assert r.status_code == 200
    p_stable = r.json()
    print(f" -> Detected: Language={p_stable['detected_language']}, Framework={p_stable['detected_framework']}, Total Cases={p_stable['total_test_cases']}")

    # 5. Repeated Execution - Project A (5 repetitions)
    print("\n[Step 5] Starting Repeated Testing for Project A (5 repetitions)...")
    r_run = requests.post(f"{BASE_API}/projects/{p_stable['id']}/test-runs", json={"repetition_count": 5})
    assert r_run.status_code == 200
    s_stable = r_run.json()
    stable_session_id = s_stable["id"]

    for _ in range(30):
        time.sleep(1)
        r_status = requests.get(f"{BASE_API}/test-runs/{stable_session_id}")
        data = r_status.json()
        if data["session_status"] in ("completed", "failed"):
            break
    print(f" -> Session completed: {data['completed_tests']}/{data['total_tests']} tests ({data['session_status']})")
    assert data["session_status"] == "completed"

    # AI Analysis for Stable
    r_analysis = requests.get(f"{BASE_API}/test-runs/{stable_session_id}/analysis")
    assert r_analysis.status_code == 200
    res_stable = r_analysis.json()
    print(" -> Stable Classifications:", [(a["test_name"], a["classification"]) for a in res_stable["analyses"]])
    for a in res_stable["analyses"]:
        assert a["classification"] == "Stable Passing Test"

    # 6. Upload & Repeated Execution - Project B (Flaky Project - 10 repetitions)
    print("\n[Step 6] Uploading & Testing Project B (Intentionally Flaky Suite - 10 repetitions)...")
    with open("sample_projects/sample_flaky.zip", "rb") as f:
        r = requests.post(f"{BASE_API}/projects/upload", files={"file": ("sample_flaky.zip", f, "application/zip")})
    assert r.status_code == 200
    p_flaky = r.json()

    r_run = requests.post(f"{BASE_API}/projects/{p_flaky['id']}/test-runs", json={"repetition_count": 10})
    assert r_run.status_code == 200
    flaky_session_id = r_run.json()["id"]

    for i in range(45):
        time.sleep(1)
        r_status = requests.get(f"{BASE_API}/test-runs/{flaky_session_id}")
        data = r_status.json()
        print(f"    Progress: {data['completed_tests']}/{data['total_tests']} ({data['progress_percentage']}%) - status={data['session_status']}")
        if data["session_status"] in ("completed", "failed"):
            break
    assert data["session_status"] == "completed"

    # AI Flaky Detection Check
    r_analysis = requests.get(f"{BASE_API}/test-runs/{flaky_session_id}/analysis")
    assert r_analysis.status_code == 200
    res_flaky = r_analysis.json()
    print(f" -> Flaky Summary: Total Cases={res_flaky['total_test_cases']}, Flaky Count={res_flaky['flaky_count']}, Stable Count={res_flaky['stable_count']}")

    found_flaky = False
    for a in res_flaky["analyses"]:
        print(f"    * Test: {a['test_name']}")
        print(f"      Classification: {a['classification']}")
        print(f"      Runs: {a['passed_runs']} Passed, {a['failed_runs']} Failed")
        print(f"      Duration: Avg {a['average_duration']:.3f}s ± {a['duration_variation']:.2f}s")
        print(f"      Possible Reason: {a['possible_reason']}")
        print(f"      Suggested Investigation: {a['suggested_investigation']}")
        if a["classification"] == "Suspected Flaky Test":
            found_flaky = True
            flaky_test_id = a["test_case_id"]

    assert found_flaky, "Expected at least one Suspected Flaky Test"

    # 7. Individual Test Telemetry & History API
    print(f"\n[Step 7] Checking Individual Test Telemetry for Test Case {flaky_test_id}...")
    r_test_hist = requests.get(f"{BASE_API}/tests/{flaky_test_id}/history")
    assert r_test_hist.status_code == 200
    th = r_test_hist.json()
    print(f" -> Telemetry: {th['total_runs']} total runs ({th['passed_runs']} passed, {th['failed_runs']} failed)")
    print(f" -> First execution error message snippet: {th['executions'][0]['error_message'][:120] if th['executions'][0]['error_message'] else 'None'}")

    # 8. Downloadable PDF Report
    print(f"\n[Step 8] Generating and Verifying PDF Report for session {flaky_session_id}...")
    r_pdf = requests.get(f"{BASE_API}/test-runs/{flaky_session_id}/report")
    assert r_pdf.status_code == 200
    assert r_pdf.headers.get("content-type") == "application/pdf"
    pdf_size = len(r_pdf.content)
    print(f" -> Downloadable PDF Report generated successfully: {pdf_size} bytes")
    assert pdf_size > 2000, "PDF content is too small"

    # 9. Test Run Cancellation
    print("\n[Step 9] Testing Session Cancellation Endpoint...")
    r_cancel_run = requests.post(f"{BASE_API}/projects/{p_flaky['id']}/test-runs", json={"repetition_count": 20})
    cancel_session_id = r_cancel_run.json()["id"]
    time.sleep(0.5)
    r_cancel = requests.post(f"{BASE_API}/test-runs/{cancel_session_id}/cancel")
    assert r_cancel.status_code == 200
    r_status = requests.get(f"{BASE_API}/test-runs/{cancel_session_id}")
    print(" -> Cancellation Status:", r_status.json()["session_status"])
    assert r_status.json()["session_status"] == "cancelled"

    # 10. Dashboard Stats & Chart Data Verification
    print("\n[Step 10] Checking Main Dashboard Aggregations from PostgreSQL...")
    r_dash = requests.get(f"{BASE_API}/dashboard/stats")
    assert r_dash.status_code == 200
    dash_data = r_dash.json()
    stats = dash_data["stats"]
    print(" -> Dashboard Stats:", stats)
    print(" -> Executions Distribution:", dash_data["execution_distribution"])
    print(" -> Classification Distribution:", dash_data["classification_distribution"])
    print(" -> Recent Sessions Count:", len(dash_data["recent_sessions"]))

    assert stats["total_projects"] >= 2
    assert stats["total_testing_sessions"] >= 2
    assert stats["total_test_executions"] >= 20
    assert stats["suspected_flaky_tests"] >= 1
    assert stats["stable_tests"] >= 1

    print("\n" + "=" * 60)
    print("ALL 10 END-TO-END AUTOMATED VERIFICATION STEPS PASSED 100%!")
    print("=" * 60)

if __name__ == "__main__":
    run_e2e_suite()
