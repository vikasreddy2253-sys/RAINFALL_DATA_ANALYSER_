"""Tests for the website routes. Run: python tests/test_website.py"""
import io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app import app

client = app.test_client()


def test_home_default():
    r = client.get("/"); t = r.get_data(as_text=True)
    assert r.status_code == 200 and "<svg" in t and "Helpful tip" in t


def test_home_name_is_escaped():
    t = client.get("/?name=<script>alert(1)</script>").get_data(as_text=True)
    assert "<script>alert(1)" not in t and "&lt;script&gt;" in t


def test_home_bad_inputs_fall_back():
    assert client.get("/?district=Nowhere&year=abc").status_code == 200


def test_compare_trends_guide():
    for url in ("/compare", "/compare?year=2020", "/trends", "/trends?district=Warangal", "/guide"):
        assert client.get(url).status_code == 200, url


def test_upload_good_and_bad():
    good = b"district,year,month,rainfall_mm\n" + b"".join(
        f"Testpur,2022,{m},{10 + m}\n".encode() for m in range(1, 13))
    r = client.post("/upload", data={"file": (io.BytesIO(good), "a.csv")}, content_type="multipart/form-data")
    assert b"good rows" in r.data
    r = client.post("/upload", data={"file": (io.BytesIO(b"a,b\n1,2\n"), "b.csv")}, content_type="multipart/form-data")
    assert b"Missing required column" in r.data
    assert b"choose a CSV" in client.post("/upload", data={}).data


if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS", n)
            except Exception as e: fails += 1; print("FAIL", n, repr(e))
    sys.exit(1 if fails else 0)
