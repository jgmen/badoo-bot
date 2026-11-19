"""Prompts do agente: textos num JSON privado, schemas e metadados aqui.

Os textos ficam em ``.config/badoo_bot/prompts.json`` (fora do Git, permissão
600), porque descrevem o dono da conta e o que ele procura. Outro caminho:
``AGENT_PROMPTS_FILE``. Cada valor é um texto ou uma lista de linhas; chaves
começando com ``_`` são comentários.

O arquivo é relido quando muda (mtime), então editar vale no próximo job sem
reiniciar. Edições feitas pelo frontend ficam no Redis por cima destes padrões
("Restaurar padrão" volta ao arquivo). ``prompts.X`` devolve o texto de X.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FILE = ROOT / ".config" / "badoo_bot" / "prompts.json"


class PromptsMissing(RuntimeError):
    """Arquivo de prompts ausente, inválido ou incompleto."""


def prompts_file() -> Path:
    return Path(os.environ.get("AGENT_PROMPTS_FILE") or DEFAULT_FILE)


_cache: dict = {"key": None, "texts": {}}


def defaults() -> dict[str, str]:
    """Textos do arquivo, na ordem de ``EDITABLE``. Relê se o arquivo mudou."""
    path = prompts_file()
    try:
        stat = path.stat()
    except FileNotFoundError:
        raise PromptsMissing(
            f"Arquivo de prompts não encontrado: {path}. Crie-o (veja "
            "agent/README.md, seção Prompts) ou aponte AGENT_PROMPTS_FILE."
        ) from None
    key = (str(path), stat.st_mtime_ns, stat.st_size)
    if _cache["key"] != key:
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise PromptsMissing(f"{path} não é um JSON válido: {error}") from None
        texts = {
            k: "\n".join(v) if isinstance(v, list) else v
            for k, v in raw.items()
            if not k.startswith("_")
        }
        missing = [k for k in EDITABLE if not isinstance(texts.get(k), str)]
        if missing:
            raise PromptsMissing(f"{path} sem os prompts: {', '.join(missing)}")
        _cache.update(key=key, texts={k: texts[k] for k in EDITABLE})
    return dict(_cache["texts"])


def __getattr__(name: str) -> str:
    # prompts.DRAFT_BASE etc. vêm do arquivo.
    if name in EDITABLE:
        return defaults()[name]
    raise AttributeError(name)


# Modo do roteador (agent.router) → prompt do playbook.
PLAYBOOKS = {
    "abertura": "PLAYBOOK_ABERTURA",
    "rapport": "PLAYBOOK_RAPPORT",
    "flerte": "PLAYBOOK_FLERTE",
    "casual_direto": "PLAYBOOK_CASUAL_DIRETO",
    "serio": "PLAYBOOK_SERIO",
    "convite": "PLAYBOOK_CONVITE",
    "recuo": "PLAYBOOK_RECUO",
    "retomada": "PLAYBOOK_RETOMADA",
}


def _array(description: str) -> dict:
    return {"type": "array", "items": {"type": "string"}, "description": description}


def _obj(properties: dict, required: list[str] | None = None) -> dict:
    return {
        "type": "object",
        "properties": properties,
        "required": required or list(properties),
    }


CONFIDENCE = {"type": "string", "enum": ["baixa", "media", "alta"]}

PERSON_SCHEMA = _obj(
    {
        "resumo": {"type": "string", "description": "2-3 frases sobre a pessoa"},
        "interesses": _array("interesses citados ou visíveis"),
        "estilo_de_vida": _array("hábitos, rotina, lugares que frequenta"),
        "fotos": _array("uma observação útil por foto"),
        "signo": {"type": ["string", "null"], "description": "null se não informado"},
        "intencao": {
            "type": ["string", "null"],
            "description": "o que o perfil diz buscar no app; null se não informado",
        },
        "tom": {"type": "string", "description": "como a pessoa parece se expressar"},
        "ganchos": _array("assuntos concretos para puxar conversa"),
        "evitar": _array("temas a evitar"),
        "padroes_das_fotos": {
            "type": "array",
            "description": "conclusões de estilo de vida tiradas das fotos/textos",
            "items": _obj(
                {
                    "padrao": {
                        "type": "string",
                        "description": "o que se repete, ex.: 3 fotos em blocos",
                    },
                    "leitura": {
                        "type": "string",
                        "description": "hipótese contextual, ex.: curte sair em blocos",
                    },
                    "confianca": CONFIDENCE,
                }
            ),
        },
        "tracos": {
            "type": "array",
            "description": "traços de personalidade observáveis",
            "items": _obj(
                {
                    "traco": {"type": "string", "description": "ex.: extrovertida"},
                    "evidencia": {"type": "string", "description": "o que no perfil"},
                    "confianca": CONFIDENCE,
                }
            ),
        },
        "valores": _array("o que parece importar para a pessoa, com a evidência"),
        "humor": {
            "type": "string",
            "description": "tipo de humor nos textos; 'não evidente' se não houver",
        },
        "como_se_apresenta": {
            "type": "string",
            "description": "a imagem que a bio e as fotos escolhidas querem passar",
        },
        "o_que_engaja": _array("tipos de conversa que provavelmente a engajam"),
        "o_que_afasta": _array("abordagens que provavelmente a afastam"),
    }
)

OWNER_SCHEMA = _obj(
    {
        "resumo": {"type": "string"},
        "fatos": _array("fatos concretos: idade, cidade, trabalho, rotina..."),
        "interesses": _array("interesses citados ou visíveis"),
        "fotos": _array("uma observação útil por foto"),
        "estilo": {"type": "string", "description": "jeito de se expressar na bio"},
    }
)

PERSONA_SCHEMA = _obj(
    {
        "resumo": {
            "type": "string",
            "description": "a estratégia em 1-2 frases, em 3ª pessoa; não é mensagem",
        },
        "voz": {"type": "string", "description": "tom, tamanho, gírias, emoji"},
        "pontos_em_comum": _array("só os que existem nos dois perfis"),
        "assuntos": _array("assuntos para explorar com essa pessoa"),
        "abordagem": {"type": "string", "description": "como conduzir a conversa"},
        "limites": _array("o que não fazer com essa pessoa"),
    }
)

IMAGE_SCHEMA = _obj({"descricao": {"type": "string"}})

INTENTS = ["casual", "serio", "aberto", "amizade", "indefinido"]

JUDGE_SCHEMA = _obj(
    {
        "intencao_declarada": {"type": "string", "enum": INTENTS},
        "evidencia": {
            "type": "string",
            "description": "o trecho do perfil que mostra a intenção, ou 'nada declarado'",
        },
        "compatibilidade": {"type": "integer", "minimum": 0, "maximum": 10},
        "risco_de_enrolacao": {"type": "string", "enum": ["baixo", "medio", "alto"]},
        "sinais_de_enrolacao": _array("sinais concretos de enrolação no perfil"),
        "vale_investir": {
            "type": "string",
            "enum": ["sim", "so_se_estiver_afim", "nao"],
        },
        "leitura_seca": {
            "type": "string",
            "description": "2-3 frases diretas sobre a pessoa e a chance",
        },
        "melhor_abertura": {
            "type": "string",
            "description": "primeira mensagem curta, na voz do dono",
        },
        "ganchos": _array("assuntos concretos do perfil para puxar"),
    }
)

READER_SCHEMA = _obj(
    {
        "intencao": {"type": "string", "enum": INTENTS},
        "intencao_evidencia": {"type": "string"},
        "clima": {
            "type": "string",
            "enum": ["frio", "neutro", "leve", "flerte", "picante"],
        },
        "reciprocidade": {"type": "string", "enum": ["baixa", "media", "alta"]},
        "fase": {
            "type": "string",
            "enum": [
                "abertura",
                "rapport",
                "flerte",
                "convite",
                "logistica",
                "esfriando",
            ],
        },
        "recuar": {"type": "boolean"},
        "motivo_recuo": {"type": ["string", "null"]},
        "pergunta_pendente": {"type": ["string", "null"]},
        "pergunta_do_dono_pendente": {
            "type": ["string", "null"],
            "description": "pergunta do DONO que o match ignorou ou ainda não "
            "respondeu (null se respondida ou se não houver)",
        },
        "convite_pendente": {"type": ["string", "null"]},
        "fatos_do_match": _array("o que o match contou de si"),
        "assuntos_encerrados": _array("assuntos já respondidos"),
        "authorized_topics": _array(
            "IDs das orientações autorizadas aplicáveis às mensagens atuais; [] se nenhuma"
        ),
        "objetivo_proximo": {"type": "string"},
        "resumo": {"type": "string"},
    }
)


# Prompts editáveis pelo frontend (Agente → Prompts): título, descrição e grupo.
# A ordem é a de exibição.
EDITABLE: dict[str, tuple[str, str, str]] = {
    "LOOKING_FOR": (
        "O que eu procuro",
        "Seu objetivo no app, com as suas palavras. O juiz mede a compatibilidade "
        "com isto e o redator não declara outra intenção. Editar refaz os "
        "julgamentos.",
        "Você",
    ),
    "JUDGE_SYSTEM": (
        "Juiz de perfis",
        "Lê o perfil do match e diz a real: intenção declarada, compatibilidade, "
        "risco de enrolação e se vale investir. Roda uma vez por pessoa e ordena "
        "a fila.",
        "Agentes",
    ),
    "READER_SYSTEM": (
        "Leitor da conversa",
        "A cada mensagem, lê a conversa e atualiza o estado: clima, "
        "reciprocidade, fase, intenção e o que ela já contou. O modo da resposta "
        "sai daqui.",
        "Agentes",
    ),
    "DRAFT_BASE": (
        "Regras gerais da resposta",
        "Valem em todo rascunho, em qualquer modo: autoria, formato, ⚠ e "
        "sem resposta. Não refaz análise nenhuma.",
        "Redator",
    ),
    "PLAYBOOK_ABERTURA": (
        "Modo abertura",
        "Conversa começando: primeira mensagem ou primeira troca.",
        "Modos do redator",
    ),
    "PLAYBOOK_RAPPORT": (
        "Modo rapport",
        "Se conhecendo, clima neutro ou leve. É o modo padrão.",
        "Modos do redator",
    ),
    "PLAYBOOK_FLERTE": (
        "Modo flerte",
        "Clima de flerte com reciprocidade média ou alta.",
        "Modos do redator",
    ),
    "PLAYBOOK_CASUAL_DIRETO": (
        "Modo casual direto",
        "Ela declarou casual (no perfil ou na conversa) e está correspondendo.",
        "Modos do redator",
    ),
    "PLAYBOOK_SERIO": (
        "Modo sério",
        "Ela busca algo sério.",
        "Modos do redator",
    ),
    "PLAYBOOK_CONVITE": (
        "Modo convite",
        "Encontro em pauta ou combinando dia e lugar.",
        "Modos do redator",
    ),
    "PLAYBOOK_RECUO": (
        "Modo recuo",
        "Limite, recusa ou conversa esfriando. Tem prioridade sobre os outros.",
        "Modos do redator",
    ),
    "PLAYBOOK_RETOMADA": (
        "Modo retomada",
        "Ela escreveu faz tempo (24 h ou mais) e ficou sem resposta.",
        "Modos do redator",
    ),
    "PERSONA_SYSTEM": (
        "Estratégia por pessoa",
        "Como cruzar o seu perfil com o do match para definir a abordagem.",
        "Análises",
    ),
    "PERSON_SYSTEM": (
        "Análise do match",
        "Leitura do perfil, das fotos e do estilo de vida da pessoa.",
        "Análises",
    ),
    "OWNER_SYSTEM": (
        "Análise do seu perfil",
        "O que o agente extrai de você: fatos, interesses e jeito de escrever.",
        "Análises",
    ),
    "IMAGE_SYSTEM": (
        "Fotos recebidas no chat",
        "Como descrever as imagens que a pessoa manda na conversa.",
        "Análises",
    ),
    "PHOTO_SYSTEM": (
        "Fotos do perfil (ferramenta)",
        "Descrição de uma foto do perfil quando o redator pede para ver.",
        "Análises",
    ),
}
