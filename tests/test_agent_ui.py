"""Aba Agente no navegador: modo, juiz e leitura no rascunho; prompts por
grupo; pessoas ordenadas pela nota do juiz."""

import json

import pytest

from backend.badoo_api.inbox.agent_store import AgentStore
from backend.badoo_api.inbox.drafts import DraftStore
from tests.backend_fixtures import TEST_TOKEN
from tests.test_chatgpt import fake_codex  # noqa: F401 - fixture
from tests.test_chatgpt_ui import server  # noqa: F401 - fixture
from tests.test_lab_ui import redis_call

playwright = pytest.importorskip("playwright.sync_api")

JUDGE = {
    "intencao_declarada": "casual",
    "evidencia": "bio: 'nada sério por agora'",
    "compatibilidade": 9,
    "risco_de_enrolacao": "baixo",
    "sinais_de_enrolacao": [],
    "vale_investir": "sim",
    "leitura_seca": "Falou a real na bio: quer curtir, sem namoro.",
    "melhor_abertura": "Qual o próximo bloco que você vai?",
    "ganchos": ["carnaval"],
}
CONVERSATION = {
    "mode": "casual_direto",
    "resumo": "Ela devolveu a provocação e perguntou quando.",
    "intencao": "casual",
    "intencao_evidencia": "disse 'nada sério'",
    "clima": "flerte",
    "reciprocidade": "alta",
    "fase": "flerte",
    "pergunta_pendente": "quando?",
    "convite_pendente": None,
    "fatos_do_match": ["mora no Rio", "trabalha de noite"],
    "assuntos_encerrados": ["trabalho"],
    "objetivo_proximo": "marcar um drink",
}


def test_agent_tab_shows_mode_judge_and_ordering(
    server, redis_url, tmp_path  # noqa: F811
):
    async def seed(redis):
        await redis.flushdb()
        store = AgentStore(redis)
        await redis.set("badoo:agent:judge:v1:ana:x", json.dumps(JUDGE))
        await redis.set("badoo:agent:conv:ana", json.dumps(CONVERSATION))
        await store.index_person(
            "ana",
            {
                "name": "Ana",
                "summary": "Direto e leve",
                "judge_key": "badoo:agent:judge:v1:ana:x",
                "score": 9,
                "verdict": "sim",
                "intent": "casual",
                "updated_at": 1,
            },
        )
        await store.index_person(
            "bia",
            {
                "name": "Bia",
                "summary": "Calma",
                "score": 2,
                "verdict": "nao",
                "intent": "serio",
                "updated_at": 5,
            },
        )
        await DraftStore(redis).publish(
            {
                "draft_id": "d1",
                "thread_id": "ana:d1",
                "person_id": "ana",
                "name": "Ana",
                "text": "Sexta, num bar perto de você?",
                "flag": "ok",
                "reason": None,
                "persona": "Direto e leve",
                "mode": "casual_direto",
                "mode_reason": "declarou casual na conversa e está correspondendo",
                "why": "ela perguntou quando: proponho dia e lugar",
                "judge": {k: JUDGE[k] for k in JUDGE if k != "ganchos"},
                "conversation": {
                    k: CONVERSATION[k]
                    for k in ("intencao", "clima", "reciprocidade", "fase", "resumo")
                },
                "incoming": [
                    {
                        "id": "m1",
                        "text": "kkk e quando vai ser?",
                        "image_url": None,
                        "image_description": None,
                    }
                ],
                "created_at": 1_800_000_000_000,
            }
        )

    redis_call(redis_url, seed)
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.goto(server)
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()
        page.get_by_role("button", name="Agente", exact=True).click()

        page.get_by_text("Matches sem conversa e conversas sem resposta").wait_for()
        assert page.get_by_role(
            "button", name="Buscar e gerar rascunhos", exact=True
        ).is_enabled()
        card = page.locator(".agent-draft").first
        card.get_by_text("Casual direto", exact=True).wait_for()
        card.get_by_text("9/10 · vale investir", exact=True).wait_for()
        card.get_by_text("flerte · reciprocidade alta · casual").wait_for()
        card.get_by_text("ela perguntou quando: proponho dia e lugar").wait_for()
        card.get_by_text("Falou a real na bio").wait_for()
        page.screenshot(path=str(tmp_path / "drafts.png"), full_page=True)

        # Outra resposta direto do card: novo rascunho, só a resposta.
        with page.expect_request(
            lambda r: r.method == "POST" and r.url.endswith("/api/v1/agent/regenerate")
        ) as asked:
            card.get_by_role("button", name="Outra resposta", exact=True).click()
        assert json.loads(asked.value.post_data) == {
            "person_ids": ["ana"],
            "scope": "draft",
            "target": "draft",
        }
        card.get_by_text("Gerando outra resposta.").wait_for()
        assert card.get_by_role("button", name="Outra resposta").is_disabled()
        card.locator(".agent-regen-menu summary").click()
        card.get_by_role(
            "menuitem", name="Analisar o perfil de novo 5 chamadas, com fotos"
        ).wait_for()
        page.screenshot(path=str(tmp_path / "draft-menu.png"))
        card.locator(".agent-regen-menu summary").click()

        page.get_by_role("button", name="Prompts", exact=True).click()
        groups = page.locator(".agent-prompt-group")
        groups.first.wait_for()
        assert groups.all_text_contents() == [
            "Você",
            "Agentes",
            "Redator",
            "Modos do redator",
            "Análises",
        ]
        page.get_by_role("button", name="Modo casual direto", exact=False).click()
        page.get_by_label("Texto do prompt Modo casual direto").wait_for()
        page.screenshot(path=str(tmp_path / "prompts.png"), full_page=True)

        page.get_by_role("button", name="Pessoas", exact=True).click()
        page.locator(".agent-person").first.wait_for()

        def names():
            return page.locator(".agent-person strong").all_inner_texts()

        assert names() == ["Bia", "Ana"]  # mais recente primeiro
        page.get_by_role("button", name="Maior nota do juiz", exact=True).click()
        page.wait_for_function(
            "document.querySelector('.agent-person strong')?.textContent === 'Ana'"
        )
        assert names() == ["Ana", "Bia"]
        page.screenshot(path=str(tmp_path / "people.png"), full_page=True)

        page.locator(".agent-person", has_text="Ana").click()
        modal = page.get_by_role("dialog", name="Ana")
        modal.get_by_text("Falou a real na bio: quer curtir, sem namoro.").wait_for()
        modal.get_by_text("Casual direto").wait_for()
        modal.get_by_text("mora no Rio").wait_for()
        page.screenshot(path=str(tmp_path / "person.png"), full_page=True)
        browser.close()


def test_activity_indicator_panel_and_toast(server, redis_url, tmp_path):  # noqa: F811
    from backend.badoo_api.inbox.activity import ActivityReporter, ActivityStore
    from backend.badoo_api.inbox.lab import LabStore

    def now():
        import time

        return int(time.time() * 1000)

    async def seed(redis):
        await redis.flushdb()
        await AgentStore(redis).index_person("bia", {"name": "Bia", "updated_at": 1})
        reporter = ActivityReporter(
            ActivityStore(redis),
            now,
            {"provider": "chatgpt_browser", "model": "gpt-6.1-sol"},
        )
        await reporter.begin("job", "ana", "Ana", messages=2)
        await reporter.stage("read_conversation")
        await LabStore(redis).request("bia", True, now())

    async def finish(redis):
        store = ActivityStore(redis)
        state = await store.read()
        current = state["current"]
        await store.remember(
            {**current, "outcome": "draft", "finished_at": now(), "duration_ms": 41000}
        )
        await store.write({**state, "heartbeat_at": now(), "current": None})

    redis_call(redis_url, seed)
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 900})
        page.goto(server)
        page.get_by_label("Chave de acesso ao servidor").fill(TEST_TOKEN)
        page.get_by_role("button", name="Conectar", exact=True).click()

        pill = page.locator(".agent-activity-pill")
        pill.get_by_text("Respondendo: Ana · 1 na fila").wait_for()
        page.screenshot(path=str(tmp_path / "pill.png"))
        pill.click()
        modal = page.get_by_role("dialog", name="Atividade do agente")
        modal.get_by_text("ChatGPT · gpt-6.1-sol").wait_for()
        now_step = modal.locator(".agent-activity-steps li.now")
        assert now_step.inner_text().startswith("Lendo o clima da conversa")
        assert modal.locator(".agent-activity-steps li.done").count() == 3
        modal.get_by_text("Prévia do zero · na fila").wait_for()
        page.wait_for_timeout(400)  # fim da animação de entrada
        page.screenshot(path=str(tmp_path / "panel.png"), full_page=True)
        modal.get_by_role("button", name="Fechar").first.click()

        # A tarefa termina: aviso, e o indicador volta ao normal.
        redis_call(redis_url, finish)
        page.locator(".agent-toast").get_by_text("Rascunho pronto · Ana").wait_for(
            timeout=10000
        )
        pill.get_by_text("1 na fila").wait_for()
        page.wait_for_timeout(400)  # fim da animação de entrada
        page.screenshot(path=str(tmp_path / "toast.png"))
        browser.close()
