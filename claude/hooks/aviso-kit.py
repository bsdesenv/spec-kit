#!/usr/bin/env python3
"""Aviso de kit novo: hook SessionStart do Claude Code.
Por que existe: o projeto so atualiza quando alguem lembra, e a correcao que o kit ja fez continua
custando aqui. A versao instalada fica em spec/_fontes/kit.json, gravada pelo atualizar.py do kit
quando todas as copias diretas ficam em dia. Se a maior tag do kit e mais nova, o usuario ve uma
linha (systemMessage); o modelo nao recebe nada, porque a decisao de atualizar e do usuario.
O kit se acha por SPEC_KIT; depois subindo a partir do projeto ate uma pasta com spec-kit/ (ou
.spec-kit/) dentro, que e o kit clonado na raiz da pasta dos projetos; por ultimo, pelo caminho que o
kit.json antigo gravava. Uma vez por dia busca as tags do remoto, com tempo curto e sem pedir senha:
sem isso, so saberia de versao nova quem fizesse git pull no kit. A marca da busca vai antes dela,
para remoto fora do ar nao atrasar toda abertura de sessao.
Avisa, nunca bloqueia: toda falha sai com 0 e em silencio.
"""
import json
import os
import re
import subprocess
import sys
import time

VERSAO = re.compile(r"^v(\d+)\.(\d+)\.(\d+)")
DIA = 86400


def numero(versao):
    m = VERSAO.match(versao or "")
    return tuple(int(x) for x in m.groups()) if m else None


def achar_kit(proj, gravado):
    if os.environ.get("SPEC_KIT"):
        return os.environ["SPEC_KIT"]
    d = os.path.abspath(proj)
    while os.path.dirname(d) != d:
        d = os.path.dirname(d)
        for nome in ("spec-kit", ".spec-kit"):
            kit = os.path.join(d, nome)
            if os.path.isfile(os.path.join(kit, "COMO-REPLICAR.md")):
                return kit
    return gravado.get("kit")


def buscar_tags(kit):
    marca = subprocess.run(["git", "-C", kit, "rev-parse", "--git-path", "spec-kit-busca"], capture_output=True,
                           text=True, timeout=5).stdout.strip()
    if not marca:
        return
    marca = os.path.join(kit, marca)
    try:
        if time.time() - os.path.getmtime(marca) < DIA:
            return
    except OSError:
        pass
    with open(marca, "w"):
        pass
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=3")
    try:
        subprocess.run(["git", "-C", kit, "fetch", "--tags", "--quiet"], capture_output=True, timeout=5, env=env)
    except subprocess.TimeoutExpired:
        pass


def main():
    proj = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    with open(os.path.join(proj, "spec", "_fontes", "kit.json")) as f:
        gravado = json.load(f)
    kit = achar_kit(proj, gravado)
    if not kit or not os.path.isdir(kit):
        return
    buscar_tags(kit)
    r = subprocess.run(["git", "-C", kit, "tag", "--list", "v*", "--sort=-v:refname"], capture_output=True,
                       text=True, timeout=5)
    ultima = next((t for t in r.stdout.split() if numero(t)), "")
    if r.returncode or not ultima:
        return
    instalada = gravado.get("versao") or ""
    if numero(instalada) is None or numero(ultima) > numero(instalada):
        print(json.dumps({"systemMessage": f"Kit {ultima} disponível; este projeto está em "
                                           f"{instalada or 'versão desconhecida'}. O que mudou: CHANGELOG.md do "
                                           "kit. Para atualizar: ATUALIZAR.md do kit."}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
