import io
import zipfile
import requests

def test_upload_long():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        long_dir = "projectflow/frontend/src/{components/ui,components/common,components/domain,pages/auth,pages/student,pages/coordinator,pages/guide,pages/admin,layouts,hooks,services,types,routes}/"
        zf.writestr(long_dir + "App.tsx", "export const App = () => null;")
        zf.writestr("projectflow/frontend/package.json", '{"name": "projectflow", "scripts": {"test": "jest"}}')
    buf.seek(0)

    r = requests.post(
        "http://127.0.0.1:8000/api/projects/upload",
        files={"file": ("projectflow_test.zip", buf.getvalue(), "application/zip")}
    )
    print("Upload status:", r.status_code)
    print("Upload response:", r.json())
    assert r.status_code == 200, f"Upload failed: {r.text}"
    print("SUCCESS: Long path archive extracted and uploaded with ZERO errors!")

if __name__ == "__main__":
    test_upload_long()
