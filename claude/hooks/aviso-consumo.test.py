#!/usr/bin/env python3
"""Harness do aviso-consumo.py: confere a comparação com a linha de base, a regra de vencimento e a
saída do hook, sem ler ~/.claude real.

Uso:  python3 .claude/hooks/aviso-consumo.test.py   (de qualquer diretório)

Dois sentidos: cala sem piora e com a análise recente; avisa quando a piora ou a semana vencem.
Nunca: código diferente de zero, decision ou permissionDecision, nem dado de sessão na saída.
"""

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aviso-consumo.py")
casos = []


def conferir(nome, condicao):
    casos.append((nome, bool(condicao)))


spec = importlib.util.spec_from_file_location("aviso_consumo", HOOK)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

HOJE = dt.date(2026, 11, 2)
BASE = {
    "data": "2026-10-26",
    "periodo_dias": 7,
    "runtimes": {"claude": {"custo_chamada": 1000, "media": 100000, "saida_media": 500,
                            "preambulo": 20000, "pct_erros": 2.0}},
    "git": {"pct_retrabalho": 10.0},
}
AGORA_IGUAL = {"custo_chamada": 1000, "media": 105000, "saida_media": 510, "preambulo": 20000,
               "pct_erros": 2.2, "pct_lote": 50.0, "pct_delegacao": 60.0}
PIORA_CUSTO = "custo por chamada +22%"


def rodar(home, proj):
    env = dict(os.environ, HOME=home, CLAUDE_PROJECT_DIR=proj)
    p = subprocess.run([sys.executable, HOOK], input="{}", capture_output=True, text=True, env=env, cwd=proj)
    return p.returncode, p.stdout


conferir("comparar sem piora", hook.comparar(BASE, AGORA_IGUAL, (15.0, 4, 20)) == [])
conferir("comparar com piora de custo", hook.comparar(BASE, dict(AGORA_IGUAL, custo_chamada=1220),
                                                      (10.0, 1, 10)) == [PIORA_CUSTO])
conferir("comparar com piora de qualidade (erros e retrabalho)",
         hook.comparar(BASE, dict(AGORA_IGUAL, pct_erros=2.7), (25.0, 3, 12))
         == ["erros por chamada +35%", "retrabalho +15 pontos"])
base_antiga = {"data": "2026-09-01", "periodo_dias": 30, "runtimes": {"claude": {"custo_chamada": 900}}}
conferir("base antiga sem as chaves novas não dá erro e não pune",
         hook.comparar(base_antiga, AGORA_IGUAL, (15.0, 4, 20)) == []
         and hook.comparar({"data": "2026-09-01"}, AGORA_IGUAL, None) == []
         and hook.comparar(BASE, {}, None) == [])
conferir("base zero num relativo é pulada",
         hook.comparar({"runtimes": {"claude": {"custo_chamada": 0}}}, {"custo_chamada": 500}, None) == [])
conferir("lote acima da meta pela medição absoluta",
         hook.comparar(BASE, dict(AGORA_IGUAL, pct_lote=63.0), None)
         == [f"lote 63.0% (meta {hook.medidor().META_LOTE}%)"])
conferir("sem linha de base nenhuma piora", hook.comparar({}, dict(AGORA_IGUAL, pct_lote=99.0), (99.0, 1, 1)) == [])

conferir("vencida com menos de 100 chamadas é None", hook.vencida(HOJE, None, [], 99) is None
         and hook.vencida(HOJE, HOJE - dt.timedelta(days=2), [PIORA_CUSTO], 99) is None)
conferir("vencida sem análise anterior é 7 dias", hook.vencida(HOJE, None, [], 150) == "7 dias")
conferir("vencida com a última análise há 7 dias é 7 dias",
         hook.vencida(HOJE, HOJE - dt.timedelta(days=7), [], 150) == "7 dias")
conferir("vencida com piora e análise há 1 dia é None",
         hook.vencida(HOJE, HOJE - dt.timedelta(days=1), [PIORA_CUSTO], 150) is None)
conferir("vencida com piora e análise há 2 dias é a piora",
         hook.vencida(HOJE, HOJE - dt.timedelta(days=2), [PIORA_CUSTO], 150) == PIORA_CUSTO)

with tempfile.TemporaryDirectory() as tmp:
    home = os.path.join(tmp, "home")
    proj = os.path.join(tmp, "proj")
    os.makedirs(home)
    os.makedirs(proj)
    conferir("projeto sem sessão sai com zero e calado", rodar(home, proj) == (0, ""))

    pasta = os.path.join(home, ".claude", "projects", os.path.realpath(proj).replace("/", "-"))
    os.makedirs(pasta)
    cache = os.path.join(pasta, "consumo-sinal.json")
    conteudo = json.dumps({"dia": dt.date.today().isoformat(), "analise": "2026-10-30"})
    with open(cache, "w") as f:
        f.write(conteudo)
    saida = rodar(home, proj)
    with open(cache) as f:
        intacto = f.read() == conteudo
    conferir("cache do dia sai calado e não regrava", saida == (0, "") and intacto)

falhas = [nome for nome, ok in casos if not ok]
for nome in falhas:
    print(f"  falhou: {nome}")
print(f"aviso-consumo: {len(casos) - len(falhas)} passaram, {len(falhas)} falharam")
sys.exit(1 if falhas else 0)
