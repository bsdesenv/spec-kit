#!/usr/bin/env python3
"""Aviso de contexto: hook Stop e UserPromptSubmit do Claude Code.

Por que existe: o gasto e a soma do contexto de cada chamada, e o contexto so cresce. O statusline
mostra o numero, mas ninguem olha. Calculo igual ao do .claude/statusline.py: a ultima chamada com
usage do transcript (cache lido + cache gravado + input). Faixas: ate 150k verde, ate 300k amarelo,
acima vermelho; com CLAUDE_CODE_AUTO_COMPACT_WINDOW, 60% e 80% dela (faixas()).

Cada evento fala com quem pode agir nele:
  Stop              ao usuario (systemMessage), no fim de cada resposta fora do verde: e quando ele
                    escolhe o proximo pedido, entao e quando /clear e pausa ainda tem efeito. Diz a
                    faixa e quanto uma pausa acima do TTL regrava.
  UserPromptSubmit  so ao modelo (additionalContext): delegar a leitura. Aviso ao usuario aqui chega
                    com o pedido ja enviado e a tarefa rodando, quando nao ha mais o que decidir.

Avisa, nunca bloqueia: sem decision, e toda falha sai com 0 e em silencio.
"""

import json
import os
import re
import sys

# Preco de input em US$/MTok, copiado de claude/medir-consumo.py (PRECO); modelo fora da tabela paga 5.
PRECO_INPUT = {
    "claude-fable-5-1": 10,
    "claude-fable-5": 10,
    "claude-opus-5-5": 4,
    "claude-opus-5": 5,
    "claude-sonnet-5-5": 2,
    "claude-sonnet-5": 2,
    "claude-haiku-5-5": 0.10,
    "claude-haiku-4-5": 1,
}
TTL_MINUTOS = 60


def faixas():
    # A mesma funcao existe em statusline.py: as duas mudam juntas.
    try:
        janela = int(os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", ""))
    except ValueError:
        janela = 0
    if janela > 0:
        return janela * 60 // 100, janela * 80 // 100
    return 150_000, 300_000


def ler(caminho):
    """(contexto, modelo, houve gravacao de 1 h) da ultima chamada com usage."""
    ctx, modelo, h1 = 0, None, False
    for linha in open(caminho, errors="replace"):
        if '"usage"' not in linha:
            continue
        try:
            d = json.loads(linha)
        except ValueError:
            continue
        m = d.get("message") or {}
        u = m.get("usage") or {}
        cc = u.get("cache_creation")
        if isinstance(cc, dict) and (cc.get("ephemeral_1h_input_tokens") or 0) > 0:
            h1 = True
        total = (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0) \
            + (u.get("input_tokens") or 0)
        if total:
            ctx, modelo = total, m.get("model")
    return ctx, modelo, h1


def custo(ctx, modelo, h1):
    """US$ de regravar ctx tokens: input do modelo, x 2,0 se houve gravacao de 1 h, x 1,25 se nao."""
    base = re.sub(r"-\d{8}$", "", str(modelo or ""))  # snapshot datado paga o preco do modelo
    return ctx / 1e6 * PRECO_INPUT.get(base, 5) * (2.0 if h1 else 1.25)


def main():
    e = json.load(sys.stdin)
    evento = e.get("hook_event_name")
    tp = e.get("transcript_path") or ""
    if evento not in ("Stop", "UserPromptSubmit") or not tp or not os.path.exists(tp):
        return
    ctx, modelo, h1 = ler(tp)
    amarelo, vermelho = faixas()
    if ctx <= amarelo:
        return
    n = ctx // 1000
    if evento == "Stop":
        faixa = "amarelo" if ctx <= vermelho else "vermelho"
        print(json.dumps({"systemMessage":
            f"Contexto em {n}k ({faixa}). Tarefa nova? /clear e retome pelo plano em docs/plans/."
            f" Pausa acima de {TTL_MINUTOS} min regrava ~{n}k (US$ {custo(ctx, modelo, h1):.2f})."}))
        return
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit",
        "additionalContext":
            f"Contexto em {n}k. Delegue toda leitura e execução a subagente (spec/roteamento.md,"
            " Quem executa) e não leia arquivo inteiro na sessão principal. Não peça /clear ao"
            " usuário: o aviso saiu para ele no fim da resposta anterior.",
    }}))


try:
    main()
except Exception:
    pass
sys.exit(0)
