import time
import requests

def test_stable():
    print("=== Testing Stable Project ===")
    with open("sample_projects/sample_stable.zip", "rb") as f:
        r = requests.post("http://127.0.0.1:8000/api/projects/upload", files={"file": ("sample_stable.zip", f, "application/zip")})
    assert r.status_code == 200, f"Upload failed: {r.text}"
    project = r.json()
    project_id = project["id"]
    print("Uploaded stable project:", project_id, project["detected_language"], project["detected_framework"])

    # Start 5 repetitions
    r_run = requests.post(f"http://127.0.0.1:8000/api/projects/{project_id}/test-runs", json={"repetition_count": 5})
    assert r_run.status_code == 200, f"Run start failed: {r_run.text}"
    session_id = r_run.json()["id"]
    print("Started session:", session_id)

    for i in range(30):
        time.sleep(1)
        r_status = requests.get(f"http://127.0.0.1:8000/api/test-runs/{session_id}")
        data = r_status.json()
        print(f"[{i+1}] status={data['session_status']} progress={data['completed_tests']}/{data['total_tests']}")
        if data["session_status"] in ("completed", "failed"):
            break

    assert data["session_status"] == "completed", f"Session failed or stuck: {data}"

    r_analysis = requests.get(f"http://127.0.0.1:8000/api/test-runs/{session_id}/analysis")
    assert r_analysis.status_code == 200
    res = r_analysis.json()
    print("Stable Analysis:", {k: res[k] for k in ["total_test_cases", "stable_count", "flaky_count", "consistently_failing_count"]})
    for a in res["analyses"]:
        print(f" -> {a['test_name']}: {a['classification']} (passed={a['passed_runs']}, failed={a['failed_runs']})")
        assert a["classification"] == "Stable Passing Test"

    # Test PDF report generation
    r_pdf = requests.get(f"http://127.0.0.1:8000/api/test-runs/{session_id}/report")
    assert r_pdf.status_code == 200
    print("Generated PDF Report, bytes:", len(r_pdf.content))
    assert len(r_pdf.content) > 1000

if __name__ == "__main__":
    test_stable()
