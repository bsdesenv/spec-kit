#!/usr/bin/env python3
"""Harness do aviso-contexto.py: alimenta o hook como o Stop e o UserPromptSubmit alimentam.

Uso:  python3 .claude/hooks/aviso-contexto.test.py   (de qualquer diretório)

Stop: cala no verde; no amarelo e no vermelho, avisa o usuário (systemMessage) com a faixa, o /clear
e quanto a pausa regrava. UserPromptSubmit: nunca fala com o usuário, porque a tarefa já está
rodando; fora do verde, só o additionalContext ao modelo. Cala com transcript ausente ou quebrado e
com evento desconhecido. Nunca: código diferente de zero, decision ou permissionDecision.
"""

import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aviso-contexto.py")
VAR = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
casos = []


def conferir(nome, condicao):
    casos.append((nome, bool(condicao)))


def transcript(tmp, nome, tokens, lixo=False, ts=None, modelo="claude-sonnet-5-5", h1=False):
    p = os.path.join(tmp, nome)
    ultima = {"message": {"usage": {"input_tokens": 5, "cache_read_input_tokens": tokens - 5 - 1000,
                                    "cache_creation_input_tokens": 1000}}}
    if modelo:
        ultima["message"]["model"] = modelo
    if ts is not None:
        ultima["timestamp"] = ts
    if h1:
        ultima["message"]["usage"]["cache_creation"] = {"ephemeral_1h_input_tokens": 1000}
    with open(p, "w") as f:
        f.write(json.dumps({"message": {"usage": {"input_tokens": 10, "cache_read_input_tokens": 1}}}) + "\n")
        f.write(json.dumps(ultima) + "\n")
        if lixo:
            f.write("{quebrado \"usage\"\n")
    return p


def ha(minutos):
    """Timestamp ISO 8601 com Z, como o transcript grava, de minutos atras."""
    return (datetime.now(timezone.utc) - timedelta(minutes=minutos)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def chamada(caminho=None, entrada=None, janela=None, evento="Stop"):
    e = {"session_id": "s1", "hook_event_name": evento}
    if evento == "UserPromptSubmit":
        e["prompt"] = "x"
    if evento is None:
        del e["hook_event_name"]
    if caminho is not None:
        e["transcript_path"] = caminho
    ambiente = {k: v for k, v in os.environ.items() if k != VAR}  # ambiente controlado: sem a variavel
    if janela is not None:
        ambiente[VAR] = janela
    p = subprocess.run([sys.executable, HOOK], input=entrada if entrada is not None else json.dumps(e),
                       capture_output=True, text=True, env=ambiente)
    return p.returncode, p.stdout


def sai(r):
    """JSON da saida do hook, ou None se nao houve saida ou ela nao e um JSON só."""
    try:
        return json.loads(r[1])
    except ValueError:
        return None


def sem_decisao(j):
    return all(k not in s for s in (j, j.get("hookSpecificOutput") or {}) for k in ("decision", "permissionDecision"))


with tempfile.TemporaryDirectory() as tmp:
    # Stop: o aviso ao usuário, no fim da resposta
    conferir("Stop: verde cala", chamada(transcript(tmp, "v", 100_000)) == (0, ""))
    conferir("Stop: 150k exato cala", chamada(transcript(tmp, "l", 150_000)) == (0, ""))
    amar = chamada(transcript(tmp, "a", 200_000))
    verm = chamada(transcript(tmp, "r", 350_000))
    conferir("Stop: amarelo avisa", amar[0] == 0 and "200k (amarelo)" in amar[1])
    conferir("Stop: vermelho avisa", verm[0] == 0 and "350k (vermelho)" in verm[1])
    j = sai(amar)
    msg = (j or {}).get("systemMessage", "")
    conferir("Stop: systemMessage com /clear, docs/plans/ e o custo da pausa",
             "/clear" in msg and "docs/plans/" in msg and "Pausa acima de 60 min regrava ~200k" in msg)
    conferir("Stop: sem hookSpecificOutput (o evento não leva additionalContext)",
             j is not None and "hookSpecificOutput" not in j)
    conferir("Stop: não traz decision nem permissionDecision", j is not None and sem_decisao(j))
    conferir("Stop: avisa em toda parada fora do verde", chamada(transcript(tmp, "a", 200_000)) == amar)
    conferir("Stop: US$ sai de contexto x preço x 1,25 (sonnet 5.5 = 2): 0.50", "US$ 0.50" in amar[1])
    conferir("Stop: gravação de 1 h, US$ × 2,0 (0.80)",
             "US$ 0.80" in chamada(transcript(tmp, "c1h", 200_000, h1=True))[1])
    conferir("Stop: sufixo de data sai antes do preço (opus 5.5 = 4): 1.00",
             "US$ 1.00" in chamada(transcript(tmp, "suf", 200_000, modelo="claude-opus-5-5-20261001"))[1])
    conferir("Stop: modelo fora da tabela paga 5: 1.25",
             "US$ 1.25" in chamada(transcript(tmp, "fora", 200_000, modelo="outro"))[1])

    # UserPromptSubmit: a tarefa já está rodando, então nada ao usuário
    up = sai(chamada(transcript(tmp, "a", 200_000), evento="UserPromptSubmit"))
    conferir("UserPromptSubmit: amarelo não fala com o usuário", up is not None and "systemMessage" not in up)
    h = (up or {}).get("hookSpecificOutput") or {}
    conferir("UserPromptSubmit: additionalContext no evento certo, com a delegação",
             h.get("hookEventName") == "UserPromptSubmit" and "Contexto em 200k" in h.get("additionalContext", "")
             and "subagente" in h["additionalContext"])
    conferir("UserPromptSubmit: o modelo não repete o /clear ao usuário",
             "Não peça /clear" in h.get("additionalContext", ""))
    conferir("UserPromptSubmit: não traz decision nem permissionDecision", up is not None and sem_decisao(up))
    conferir("UserPromptSubmit: verde cala",
             chamada(transcript(tmp, "v", 100_000), evento="UserPromptSubmit") == (0, ""))
    conferir("UserPromptSubmit: pausa de 61 min abaixo do amarelo cala (cache vencido não avisa no meio)",
             chamada(transcript(tmp, "c61", 60_000, ts=ha(61)), evento="UserPromptSubmit") == (0, ""))
    conferir("evento desconhecido cala", chamada(transcript(tmp, "a", 200_000), evento="PreToolUse") == (0, ""))
    conferir("sem hook_event_name cala", chamada(transcript(tmp, "a", 200_000), evento=None) == (0, ""))

    # faixas pela janela de autocompact, como no statusline
    conferir("janela 200000: 120k cala", chamada(transcript(tmp, "j120", 120_000), janela="200000") == (0, ""))
    conferir("janela 200000: 121k amarelo",
             "Contexto em 121k (amarelo)" in chamada(transcript(tmp, "j121", 121_000), janela="200000")[1])
    conferir("janela 200000: 161k vermelho",
             "Contexto em 161k (vermelho)" in chamada(transcript(tmp, "j161", 161_000), janela="200000")[1])
    conferir("sem a variável, 121k cala", chamada(transcript(tmp, "j121s", 121_000)) == (0, ""))
    conferir("variável inválida (abc e 0): 150k cala",
             chamada(transcript(tmp, "g150", 150_000), janela="abc") == (0, "")
             and chamada(transcript(tmp, "g150z", 150_000), janela="0") == (0, ""))

    # falha sai com zero e calada
    conferir("linha quebrada no transcript é ignorada", "200k" in chamada(transcript(tmp, "q", 200_000, True))[1])
    conferir("transcript ausente cala", chamada(os.path.join(tmp, "nao-existe")) == (0, ""))
    conferir("sem transcript_path cala", chamada() == (0, ""))
    vazio = os.path.join(tmp, "vazio")
    open(vazio, "w").write("{\n\nlixo\n")
    conferir("transcript malformado cala", chamada(vazio) == (0, ""))
    conferir("entrada quebrada sai com zero e calada", chamada(entrada="{") == (0, ""))
    conferir("entrada vazia sai com zero e calada", chamada(entrada="") == (0, ""))
    conferir("entrada que não é objeto sai com zero e calada", chamada(entrada="[1]") == (0, ""))

falhas = [nome for nome, ok in casos if not ok]
for nome in falhas:
    print(f"  falhou: {nome}")
print(f"aviso-contexto: {len(casos) - len(falhas)} passaram, {len(falhas)} falharam")
sys.exit(1 if falhas else 0)
