#!/usr/bin/env python3
"""Harness do statusline.py: alimenta o rodape como o Claude Code alimenta e confere as faixas.

Uso:  python3 .claude/statusline.test.py   (de qualquer diretório)

Confere a cor, o numero do contexto e o /clear por faixa: sem a variavel de ambiente, com ela
inteira e positiva, e com ela invalida, que cai no padrao. O numero entra na conta para o verde
nao passar de graca quando o transcript nao e lido. Nunca: codigo diferente de zero.
"""

import json
import os
import re
import subprocess
import sys
import tempfile

STATUSLINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "statusline.py")
VARIAVEL = "CLAUDE_CODE_AUTO_COMPACT_WINDOW"
VERDE, AMARELO, VERMELHO = "\033[32m", "\033[33m", "\033[31m"
casos = []


def conferir(nome, condicao):
    casos.append((nome, bool(condicao)))


def transcript(tmp, tokens):
    p = os.path.join(tmp, f"t{tokens}.jsonl")
    with open(p, "w") as f:
        f.write(json.dumps({"message": {"usage": {"input_tokens": 5, "cache_read_input_tokens": tokens - 5}}}) + "\n")
    return p


def rodape(caminho, janela=None):
    env = dict(os.environ)
    env.pop(VARIAVEL, None)
    if janela is not None:
        env[VARIAVEL] = janela
    env["PYTHONIOENCODING"] = "utf-8"
    entrada = json.dumps({"model": {"display_name": "x"}, "transcript_path": caminho})
    p = subprocess.run([sys.executable, STATUSLINE], input=entrada, capture_output=True,
                       text=True, encoding="utf-8", env=env)
    return p.returncode, p.stdout


def lido(saida):
    # a cor ANSI vem logo antes de "ctx"; o /clear aparece no fim da linha
    m = re.search(r"(\033\[\d+m)ctx (\d+)k", saida)
    if not m:
        return None
    return m.group(1), int(m.group(2)), "/clear" in saida


with tempfile.TemporaryDirectory() as tmp:
    def caso(tokens, janela, esperado):
        r = rodape(transcript(tmp, tokens), janela)
        rotulo = "sem variavel" if janela is None else f"{VARIAVEL}={janela!r}"
        conferir(f"{tokens // 1000}k, {rotulo}", r[0] == 0 and lido(r[1]) == esperado)

    caso(149_000, None, (VERDE, 149, False))
    caso(150_000, None, (AMARELO, 150, False))
    caso(300_000, None, (VERMELHO, 300, True))

    caso(119_000, "200000", (VERDE, 119, False))
    caso(120_000, "200000", (AMARELO, 120, False))
    caso(160_000, "200000", (VERMELHO, 160, True))

    for invalida in ("abc", "0", ""):
        caso(150_000, invalida, (AMARELO, 150, False))

    # Esforco: o da ultima resposta da principal; o max em vermelho, os outros apagados
    def esforcos(nome, linhas):
        p = os.path.join(tmp, nome)
        with open(p, "w") as f:
            for effort, lateral in linhas:
                o = {"type": "assistant", "message": {"usage": {"input_tokens": 5, "cache_read_input_tokens": 1000}}}
                if effort:
                    o["effort"] = effort
                if lateral:
                    o["isSidechain"] = True
                f.write(json.dumps(o) + "\n")
        codigo, saida = rodape(p)
        return codigo == 0 and lido(saida) is not None, saida

    ok, s = esforcos("e1.jsonl", [("xhigh", False), ("max", False)])
    conferir("max na ultima resposta sai em vermelho", ok and f"{VERMELHO}max" in s)
    ok, s = esforcos("e2.jsonl", [("max", False), ("high", False)])
    conferir("voltou a high: mostra high e some o max", ok and "high" in s and "max" not in s)
    ok, s = esforcos("e3.jsonl", [("xhigh", False), ("medium", True)])
    conferir("linha de subagente nao troca o esforco da principal", ok and "xhigh" in s and "medium" not in s)
    ok, s = esforcos("e4.jsonl", [(None, False)])
    conferir("transcript sem effort: rodape sem esforco, contexto lido", ok and not any(
        e in s for e in ("max", "xhigh", "high", "medium", "low")))

falhas = [nome for nome, ok in casos if not ok]
for nome in falhas:
    print(f"  falhou: {nome}")
print(f"statusline: {len(casos) - len(falhas)} passaram, {len(falhas)} falharam")
sys.exit(1 if falhas else 0)
