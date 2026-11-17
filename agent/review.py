"""Revisão no terminal: aprovar, editar ou rejeitar rascunhos pendentes."""

from __future__ import annotations

from backend.badoo_api.inbox.queue import now_ms

from .api import setup_problems

LABELS = {"attention": "⚠ precisa de você", "skip": "sem resposta sugerida"}


async def explain_empty(api) -> None:
    """Sem rascunhos: mostra por quê (watcher, fila, agente)."""
    try:
        status = await api.inbox_status()
    except Exception as error:  # noqa: BLE001 - só diagnóstico
        print(
            f"Backend indisponível ({type(error).__name__}). O make api está rodando?"
        )
        return
    for problem in setup_problems(status):
        print(f"⚠ {problem}")
    watcher = status["watcher"]
    print(
        f"watcher: {watcher['state']}, {watcher.get('polls', 0)} sincronizações, "
        f"{watcher.get('enqueued', 0)} mensagens enfileiradas"
    )
    print(
        f"fila: {len(status['pending'])} aguardando o debounce, "
        f"{len(status['processing'])} com o agente agora"
    )
    if status["pending"] or status["processing"]:
        print("O make agent precisa estar rodando para virar rascunho.")


async def review(drafts, api=None) -> None:
    pending = await drafts.pending()
    if not pending:
        print("Nenhum rascunho pendente.")
        if api is not None:
            await explain_empty(api)
        return
    for draft in pending:
        print("\n" + "─" * 60)
        print(f"{draft.get('name') or draft['person_id'][:12]}")
        judge = draft.get("judge") or {}
        if judge:
            print(
                f"  juiz: {judge.get('compatibilidade')}/10, "
                f"{judge.get('vale_investir')} · {judge.get('leitura_seca') or ''}"
            )
        if draft.get("mode"):
            print(f"  modo: {draft['mode']} ({draft.get('mode_reason') or ''})")
        if draft.get("persona"):
            print(f"  persona: {draft['persona']}")
        for message in draft.get("incoming", []):
            line = message.get("text") or ""
            if message.get("image_description"):
                line += f" [foto: {message['image_description']}]"
            print(f"  ← {line}")
        if draft.get("flag") in LABELS:
            print(f"  {LABELS[draft['flag']]}: {draft.get('reason') or ''}")
        print(f"  → {draft.get('text') or '(vazio)'}")
        if draft.get("why"):
            print(f"    por quê: {draft['why']}")
        choice = input("[a]provar  [e]ditar  [r]ejeitar  [p]ular > ").strip().lower()
        text = None
        if choice.startswith("e"):
            text = input("texto: ").strip()
            action = "edit" if text else None
        else:
            action = {"a": "approve", "r": "reject"}.get(choice[:1])
        if not action:
            continue
        if action == "approve" and not draft.get("text"):
            print("  rascunho vazio: use editar.")
            continue
        result = await drafts.decide(
            draft["person_id"], draft["draft_id"], action, text, now_ms()
        )
        print("  ok" if result else "  não está mais pendente")
