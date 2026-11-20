#!/usr/bin/env python3
"""Statusline: mostra o tamanho do contexto e o custo desta sessao.

O gasto do projeto e a soma do contexto de cada chamada, e o contexto so cresce.
Sem numero na tela, a sessao engorda ate 700k sem ninguem perceber. Amarelo e
vermelho em 60% e 80% de CLAUDE_CODE_AUTO_COMPACT_WINDOW, para o vermelho chegar antes
da compactacao; sem a variavel, 150k e 300k: vermelho quer dizer /clear antes da
proxima tarefa.

Mostra tambem o esforco da ultima resposta da sessao principal (o campo effort do
transcript), com o max em vermelho: quem liga o max e o usuario, com /effort max, e o
modelo nao ve o proprio esforco. Em 07/11/2026, no projeto de origem, 205 chamadas em max
foram um terco do gasto de 14 dias, a ~10x o raciocinio do xhigh por chamada.
"""

import json
import os
import subprocess
import sys

PRECO = {  # US$ por MTok (input, output); cache lido 0,1x, cache gravado 1,25x
    "claude-opus-5": (5, 25),
    "claude-sonnet-5": (2, 10),
    "claude-haiku-4-5-20251001": (1, 5),
}
V, A, R, Z, C = "\033[32m", "\033[33m", "\033[31m", "\033[0m", "\033[2m"


def faixas():
    # A mesma funcao existe em hooks/aviso-contexto.py: mudar uma sem a outra descasa o aviso.
    try:
        janela = int(os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", ""))
    except ValueError:
        janela = 0
    if janela > 0:
        return janela * 60 // 100, janela * 80 // 100
    return 150_000, 300_000


def main():
    try:
        dados = json.load(sys.stdin)
    except Exception:
        dados = {}

    modelo = ((dados.get("model") or {}).get("display_name")) or "?"
    tp = dados.get("transcript_path") or ""
    contexto, custo, chamadas, base, esforco = 0, 0.0, 0, 0, ""

    if tp and os.path.exists(tp):
        for line in open(tp, errors="replace"):
            if '"usage"' not in line:
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            m = o.get("message") or {}
            if not o.get("isSidechain"):  # subagente tem esforco proprio, fixo no frontmatter
                esforco = o.get("effort") or esforco
            u = m.get("usage") or {}
            if not u:
                continue
            cr = u.get("cache_read_input_tokens") or 0
            cc = u.get("cache_creation_input_tokens") or 0
            inp = u.get("input_tokens") or 0
            out = u.get("output_tokens") or 0
            if cr + cc + inp:
                contexto = cr + cc + inp  # a ultima chamada e o contexto de agora
                if not base:
                    base = contexto  # a primeira e o preambulo, pago em toda chamada
                chamadas += 1
            pi, po = PRECO.get(m.get("model", ""), (5, 25))
            custo += (cr * pi * 0.1 + cc * pi * 1.25 + inp * pi + out * po) / 1e6

    amarelo, vermelho = faixas()
    cor = V if contexto < amarelo else A if contexto < vermelho else R
    aviso = "" if contexto < vermelho else "  /clear"
    ramo = ""
    try:
        r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"],
                           capture_output=True, text=True, timeout=1)
        if r.returncode == 0:
            ramo = f"{C}{r.stdout.strip()}{Z} "
    except Exception:
        pass

    nivel = f" {R}max{Z}" if esforco == "max" else f" {C}{esforco}{Z}" if esforco else ""

    print(f"{ramo}{C}{modelo}{Z}{nivel}  {C}base {base // 1000}k →{Z} {cor}ctx {contexto // 1000}k{Z}"
          f"{C} · {chamadas} chamadas · US$ {custo:.2f}{Z}{R}{aviso}{Z}")


if __name__ == "__main__":
    main()
