#!/usr/bin/env python3
"""``codex app-server`` falso para os testes (JSON-RPC por stdio, sem rede).

Estado (logado, chamadas recebidas) num JSON em ``$CODEX_HOME/fake-state.json``,
para persistir entre processos como o auth.json do Codex de verdade.
"""
import json
import os
import sys
from pathlib import Path

HOME = Path(os.environ["CODEX_HOME"])
STATE = HOME / "fake-state.json"
MODELS = [
    {
        "id": "gpt-teste",
        "model": "gpt-teste",
        "displayName": "GPT Teste",
        "isDefault": True,
        "hidden": False,
        "inputModalities": ["text", "image"],
        "defaultReasoningEffort": "low",
        "supportedReasoningEfforts": [
            {"reasoningEffort": "low"},
            {"reasoningEffort": "high"},
        ],
    },
    {
        "id": "gpt-texto",
        "model": "gpt-texto",
        "displayName": "GPT Texto",
        "isDefault": False,
        "hidden": False,
        "inputModalities": ["text"],
        "defaultReasoningEffort": "medium",
        "supportedReasoningEfforts": [{"reasoningEffort": "medium"}],
    },
    {
        "id": "gpt-oculto",
        "model": "gpt-oculto",
        "displayName": "Oculto",
        "hidden": True,
    },
]


def load():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"logged_in": False, "calls": []}


def save(state):
    STATE.write_text(json.dumps(state))


def send(message):
    sys.stdout.write(json.dumps(message) + "\n")
    sys.stdout.flush()


def answer(turn_params, thread):
    schema = turn_params.get("outputSchema") or {}
    props = schema.get("properties") or {}
    texts = [i["text"] for i in turn_params["input"] if i["type"] == "text"]
    images = [i["path"] for i in turn_params["input"] if i["type"] == "localImage"]
    if "acao" in props:
        # Laço de ferramentas: pede hora_atual uma vez, depois responde.
        if "[resultado de hora_atual]" not in texts[0]:
            return {
                "acao": "ferramenta",
                "ferramenta": "hora_atual",
                "argumentos_json": "{}",
                "resposta": "",
            }
        return {
            "acao": "responder",
            "ferramenta": "",
            "argumentos_json": "",
            "resposta": "oi! tudo bem?",
        }
    if props:
        return {
            name: (f"{len(images)} imagem(ns)" if spec.get("type") == "string" else 1)
            for name, spec in props.items()
        }
    return "texto livre"


def main():
    state = load()
    for line in sys.stdin:
        message = json.loads(line)
        method, request_id, params = (
            message.get("method"),
            message.get("id"),
            message.get("params") or {},
        )
        state = load()
        state["calls"].append({"method": method, "params": params})
        save(state)
        if request_id is None:
            continue
        if method == "initialize":
            send({"id": request_id, "result": {"userAgent": "fake"}})
        elif method == "account/read":
            account = (
                {"type": "chatgpt", "email": "dono@example.com", "planType": "plus"}
                if state["logged_in"]
                else None
            )
            send(
                {
                    "id": request_id,
                    "result": {"account": account, "requiresOpenaiAuth": True},
                }
            )
        elif method == "account/login/start":
            send(
                {
                    "id": request_id,
                    "result": {
                        "type": "chatgpt",
                        "loginId": "L1",
                        "authUrl": "https://auth.example/oauth?x=1",
                    },
                }
            )
            if os.environ.get("FAKE_CODEX_LOGIN") != "hang":
                state["logged_in"] = os.environ.get("FAKE_CODEX_LOGIN") != "fail"
                save(state)
                send(
                    {
                        "method": "account/login/completed",
                        "params": {
                            "loginId": "L1",
                            "success": state["logged_in"],
                            "error": None if state["logged_in"] else "recusado",
                        },
                    }
                )
        elif method == "account/login/cancel":
            send({"id": request_id, "result": {}})
        elif method == "account/logout":
            state["logged_in"] = False
            save(state)
            send({"id": request_id, "result": {}})
        elif method == "model/list":
            send({"id": request_id, "result": {"data": MODELS, "nextCursor": None}})
        elif method == "thread/start":
            send(
                {
                    "id": request_id,
                    "result": {"thread": {"id": "T1"}, "model": params.get("model")},
                }
            )
        elif method == "turn/start":
            if not state["logged_in"]:
                send({"id": request_id, "result": {"turn": {"id": "U1"}}})
                send(
                    {
                        "method": "turn/completed",
                        "params": {
                            "threadId": params["threadId"],
                            "turn": {
                                "id": "U1",
                                "status": "failed",
                                "error": {"message": "não autenticado"},
                            },
                        },
                    }
                )
                continue
            send({"id": request_id, "result": {"turn": {"id": "U1"}}})
            text = answer(params, params["threadId"])
            send(
                {
                    "method": "item/completed",
                    "params": {
                        "threadId": params["threadId"],
                        "turnId": "U1",
                        "completedAtMs": 1,
                        "item": {
                            "type": "agentMessage",
                            "id": "M1",
                            "text": text if isinstance(text, str) else json.dumps(text),
                        },
                    },
                }
            )
            send(
                {
                    "method": "turn/completed",
                    "params": {
                        "threadId": params["threadId"],
                        "turn": {"id": "U1", "status": "completed"},
                    },
                }
            )
        else:
            send(
                {"id": request_id, "error": {"code": -32601, "message": "desconhecido"}}
            )


if __name__ == "__main__":
    main()
