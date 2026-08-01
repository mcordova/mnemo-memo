from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_mnemo_exact():
    resp = client.get("/api/v1/mnemo/BCD")
    assert resp.status_code == 200
    body = resp.json()
    assert body["letters"] == "BCD"
    assert body["mode"] == "exact"
    assert body["count"] >= 1
    words = [m["word"] for m in body["matches"]]
    assert "becado" in words
    for m in body["matches"]:
        assert m["initials"] == "BCD"
        assert m["match"] == "exact"
        assert "".join(m["syllables"]) == m["word"]


def test_mnemo_prefix_mode():
    resp = client.get("/api/v1/mnemo/KL")
    assert resp.status_code == 200
    body = resp.json()
    assert body["mode"] == "prefix"
    for m in body["matches"]:
        assert m["initials"].startswith("KL")
        assert m["syllable_count"] > 2


def test_mnemo_origin_echoed():
    resp = client.get("/api/v1/mnemo/BCD", params={"origin": "1234 BCD"})
    assert resp.json()["origin"] == "1234 BCD"


def test_mnemo_invalid_letters():
    assert client.get("/api/v1/mnemo/1234567890").status_code == 422
    assert client.get("/api/v1/mnemo/!!!").status_code == 422


def test_plates_analyze():
    resp = client.get("/api/v1/plates/1234%20BCD")
    assert resp.status_code == 200
    body = resp.json()
    assert body["plate"] == "1234 BCD"
    assert body["letters"] == "BCD"
    assert "mnemonic" not in body


def test_plates_analyze_with_mnemonic():
    resp = client.get("/api/v1/plates/1234%20BCD", params={"include_mnemonic": "true"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["letters"] == "BCD"
    m = body["mnemonic"]
    assert m["mode"] == "exact"
    assert m["count"] >= 1
    assert m["matches"][0]["initials"] == "BCD"


def test_plates_extracts_all_letters():
    assert client.get("/api/v1/plates/M-1234-BC").json()["letters"] == "MBC"
    assert client.get("/api/v1/plates/12B34CD").json()["letters"] == "BCD"
    assert client.get("/api/v1/plates/%C3%B1").json()["letters"] == "Ñ"


def test_plates_invalid():
    assert client.get("/api/v1/plates/1234").status_code == 422
    assert client.get("/api/v1/plates/%20").status_code == 422
    assert client.get("/api/v1/plates/1234%20BCDEFGHIJ").status_code == 422
    assert client.get("/api/v1/plates/1234%20%C3%81BC").status_code == 422


def test_word_lookup():
    resp = client.get("/api/v1/words/becado")
    assert resp.status_code == 200
    assert resp.json()["initials"] == "BCD"
    assert client.get("/api/v1/words/BECADO").status_code == 200
    assert client.get("/api/v1/words/zzzzzz").status_code == 404


def test_syllabify_preview():
    resp = client.get("/api/v1/syllabify/murciélago")
    assert resp.status_code == 200
    body = resp.json()
    assert body["syllables"] == ["mur", "cié", "la", "go"]
    assert body["initials"] == "MCLG"
    assert client.get("/api/v1/syllabify/krkw").status_code == 422


def test_stats():
    resp = client.get("/api/v1/stats")
    assert resp.status_code == 200
    body = resp.json()
    assert body["word_count"] > 0
    assert body["coverage"]["B"] >= 1


def test_admin_list_words():
    resp = client.get("/api/v1/admin/words", params={"q": "béc"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 2
    assert any(w["word"] == "becado" for w in body["items"])

    resp = client.get("/api/v1/admin/words", params={"initials": "BCD"})
    assert resp.json()["total"] == 2


def test_admin_add_word_lifecycle():
    resp = client.post("/api/v1/admin/words", json={"word": "becadillo"})
    assert resp.status_code == 201
    word = resp.json()
    assert word["initials"] == "BCDL"
    assert word["syllable_count"] == 4

    resp = client.post("/api/v1/admin/words", json={"word": "becadillo"})
    assert resp.status_code == 409

    resp = client.delete(f"/api/v1/admin/words/{word['id']}")
    assert resp.status_code == 204
    assert client.delete(f"/api/v1/admin/words/{word['id']}").status_code == 404


def test_admin_add_with_manual_syllables():
    resp = client.post(
        "/api/v1/admin/words", json={"word": "buencamino", "syllables": ["buen", "ca", "mi", "no"]}
    )
    assert resp.status_code == 201
    assert resp.json()["initials"] == "BCMN"

    resp = client.post(
        "/api/v1/admin/words", json={"word": "mal", "syllables": ["ma", "la"]}
    )
    assert resp.status_code == 422


def test_admin_update_word():
    resp = client.post("/api/v1/admin/words", json={"word": "peñascal"})
    word_id = resp.json()["id"]
    resp = client.put(f"/api/v1/admin/words/{word_id}", json={"syllables": ["pe", "ñas", "cal"]})
    assert resp.status_code == 200
    assert resp.json()["initials"] == "PÑC"

    resp = client.put(f"/api/v1/admin/words/{word_id}", json={"syllables": ["no", "vale"]})
    assert resp.status_code == 422

    assert client.put("/api/v1/admin/words/999999", json={"syllables": ["x"]}).status_code == 404
