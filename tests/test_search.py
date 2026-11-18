"""Busca avançada: regras de texto, índice local, API e filtro do autolike."""

import asyncio
import time

import httpx
import pytest
from fastapi.testclient import TestClient

from backend.badoo_api.badoo.client import BadooClient
from backend.badoo_api.config import Settings
from backend.badoo_api.errors import ApiError
from backend.badoo_api.features.autolike import AutolikeConfig, decide
from backend.badoo_api.features.models import Person
from backend.badoo_api.features.profile_index import (
    ProfileIndex,
    Scanner,
    TextRule,
    evaluate,
    fold,
)
from backend.badoo_api.main import create_app
from tests.backend_fixtures import TEST_SESSION, TEST_TOKEN, FakeBadoo


def doc(about=None, interests=(), intention=None, name="Ana"):
    return {"about": about, "interests": list(interests), "intention": intention, "name": name}


def test_fold_ignores_case_and_accents():
    assert fold("CAFÉ Ção") == "cafe cao"


def test_text_mode_finds_substring_and_returns_snippet():
    hits = evaluate(TextRule(terms=["arte"]), doc(about="Professora de Arte, 28. Amo café"))
    assert hits and hits[0].field == "about"
    assert hits[0].text[hits[0].start : hits[0].end] == "Arte"


def test_wildcard_respects_word_boundaries():
    whole = TextRule(terms=["arte"], mode="wildcard")
    loose = TextRule(terms=["*arte*"], mode="wildcard")
    prefix = TextRule(terms=["arte*"], mode="wildcard")
    assert evaluate(whole, doc(about="amo arte")) is not None
    assert evaluate(whole, doc(about="artesanato em casa")) is None
    assert evaluate(loose, doc(about="faço artesanato")) is not None
    assert evaluate(prefix, doc(about="artesanato")) is not None
    assert evaluate(prefix, doc(about="parte do dia")) is None


def test_any_all_exclude_and_fields():
    rule = TextRule(terms=["vinho", "trilha"], match="all")
    assert evaluate(rule, doc(about="vinho", interests=["Trilhas"])) is not None
    assert evaluate(rule, doc(about="vinho")) is None
    assert evaluate(TextRule(terms=["vinho"], exclude=["fumo"]), doc(about="vinho e fumo")) is None
    only_name = TextRule(terms=["ana"], fields=["name"])
    assert evaluate(only_name, doc(about="nada")) is not None
    assert evaluate(TextRule(terms=["ana"], fields=["about"]), doc(about="nada")) is None


def test_regex_mode_and_unsafe_patterns():
    rule = TextRule(terms=[r"\b(trilha|praia)\b"], mode="regex")
    assert evaluate(rule, doc(about="Praia, 25")) is not None
    for bad in [r"(a+)+$", r"(\w*)*x", r"(a)\1", "(unclosed"]:
        with pytest.raises(ApiError):
            TextRule(terms=[bad], mode="regex").compiled()


@pytest.mark.parametrize(
    "about",
    [
        "me chama no insta: ana.lima",
        "IG @ana_lima",
        "@analima",
        "instagram.com/analima",
        "zap 11 98765-4321",
        "1nsta ana",
    ],
)
def test_contact_preset_catches_common_formats(about):
    hits = evaluate(TextRule(contact=True), doc(about=about))
    assert hits, about


def test_contact_preset_ignores_plain_bios():
    assert evaluate(TextRule(contact=True), doc(about="Gosto de praia e de cinema")) is None
    assert evaluate(TextRule(contact=True), doc(about="email ana@gmail.com")) is None


def test_hashtag_filter():
    rule = TextRule(hashtags=["#TrilhaSP"])
    assert evaluate(rule, doc(about="Fim de semana #trilhasp")) is not None
    assert evaluate(rule, doc(about="#praia")) is None


def raw(user_id, about=None, **extra):
    return {"user_id": user_id, "name": extra.pop("name", "Bia"), "displayed_about_me": [about] if about else [], **extra}


def test_index_merges_without_losing_fields_and_persists(tmp_path):
    path = str(tmp_path / "index.json")
    index = ProfileIndex(path)
    index.ingest([raw("u1", "amo arte #trilhasp", age=27)], "nearby")
    # A folder 6 traz menos dados: não apaga bio nem idade, mas marca curtida.
    index.ingest([{"user_id": "u1", "albums": [{"name": "Photos of Bia"}]}], "liked_you")
    item = index.profiles["u1"]
    assert item.about == "amo arte #trilhasp" and item.age == 27
    assert item.liked_you and item.sources == ["liked_you", "nearby"]
    index.save()
    again = ProfileIndex(path)
    assert again.profiles["u1"].about == item.about
    assert again.hashtags(5) == [{"tag": "trilhasp", "count": 1}]
    # Perfis não vistos há mais de 30 dias expiram.
    again.profiles["u1"] = again.profiles["u1"].model_copy(update={"last_seen": 0})
    again.prune()
    assert not again.profiles


def test_autolike_uses_text_rule():
    config = AutolikeConfig(min_photos=0, text_rule=TextRule(hashtags=["trilhasp"]))
    assert decide(config, Person(id="a", name="A", about="#trilhasp"), 0, 0.0) == ("like", None)
    assert decide(config, Person(id="b", name="B", about="nada"), 0, 0.0) == ("pass", "texto")
    with pytest.raises(ApiError):
        AutolikeConfig(text_rule=TextRule(terms=["(a+)+"], mode="regex"))


def test_api_indexes_lists_and_searches(tmp_path):
    settings = Settings(
        access_token=TEST_TOKEN,
        session=TEST_SESSION,
        min_interval=0,
        profile_index_path=str(tmp_path / "index.json"),
        autolike_path=str(tmp_path / "auto.json"),
    )
    with TestClient(create_app(settings, httpx.MockTransport(FakeBadoo()))) as client:
        client.headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        assert client.get("/api/v1/search/index").json()["total"] == 0
        client.get("/api/v1/encounters")
        stats = client.get("/api/v1/search/index").json()
        assert stats["by_source"] == {"encounters": 1}
        page = client.post("/api/v1/search", json={"rule": {"terms": ["encontro"], "fields": ["name"]}}).json()
        assert page["total"] == 1 and page["items"][0]["votable"] is True
        assert page["items"][0]["hits"][0]["field"] == "name"
        none = client.post("/api/v1/search", json={"rule": {"terms": ["xyz"]}}).json()
        assert none["total"] == 0 and none["scanned"] == 1
        bad = client.post("/api/v1/search", json={"rule": {"terms": ["(a+)+"], "mode": "regex"}})
        assert bad.status_code == 422 and bad.json()["error"]["code"] == "INVALID_PATTERN"
        # Regra inválida também é recusada na configuração do autolike.
        auto = client.get("/api/v1/autolike").json()["config"]
        refused = client.put("/api/v1/autolike", json={**auto, "text_rule": {"terms": ["(a+)+"], "mode": "regex"}})
        assert refused.status_code == 422
        saved = client.put("/api/v1/autolike", json={**auto, "text_rule": {"hashtags": ["#TrilhaSP"]}}).json()
        assert saved["config"]["text_rule"]["hashtags"] == ["trilhasp"]
        assert client.delete("/api/v1/search/index").json()["total"] == 0
    assert ProfileIndex(str(tmp_path / "index.json")).profiles == {}


def test_scanner_pages_nearby_into_index():
    async def scenario():
        settings = Settings(access_token=TEST_TOKEN, session=TEST_SESSION, min_interval=0)
        client = BadooClient(settings, httpx.MockTransport(FakeBadoo()))
        client.index = ProfileIndex()
        scanner = Scanner(client)
        scanner.scale = 0
        scanner.start(2)
        with pytest.raises(ApiError):
            scanner.start(1)
        await scanner.task
        assert scanner.state["state"] == "done" and scanner.state["done_pages"] >= 1
        assert client.index.profiles and all("nearby" in p.sources for p in client.index.profiles.values())
        await client.close()

    asyncio.run(scenario())


def test_overlapping_terms_do_not_repeat_snippet():
    rule = TextRule(terms=["arte", "aula de arte"], mode="wildcard")
    hits = evaluate(rule, doc(about="Aula de arte, 26"))
    assert len(hits) == 1
