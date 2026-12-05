from fastapi.testclient import TestClient

import main


def test_sample_and_public_restrictions(monkeypatch):
    monkeypatch.setattr(main, "PUBLIC_DEMO", True)
    with TestClient(main.app) as client:
        assert client.get("/", follow_redirects=False).headers["location"] == "/app/"
        assert client.get("/health").json() == {"status": "healthy"}
        assert client.get("/api/v1/config").json() == {"public_demo": True}
        demo = client.get("/api/v1/demo")
        assert demo.status_code == 200, demo.text
        assert demo.json()["data"]["skill_gap_analysis"]["skill_gaps"]["required"] == ["tensorflow"]
        for endpoint in ("match", "resume/upload", "register", "reports", "coach"):
            assert client.post(f"/api/v1/{endpoint}").status_code == 403
        assert client.get("/api/v1/reports").status_code == 403
