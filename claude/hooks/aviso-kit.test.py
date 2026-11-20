#!/usr/bin/env python3
"""Harness do aviso-kit.py: kit falso com tags, projeto com e sem kit.json.

Prova os dois sentidos (avisa quando a ultima tag e mais nova, cala quando o projeto esta nela ou
depois dela) e o silencio em todo caso sem dado: sem kit.json, sem kit, sem tag, kit.json quebrado.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aviso-kit.py")
falhas = []


def conferir(nome, ok):
    print(("ok     " if ok else "FALHA  ") + nome)
    if not ok:
        falhas.append(nome)


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                   capture_output=True)


with tempfile.TemporaryDirectory() as tmp:
    kit, proj = os.path.join(tmp, "kit"), os.path.join(tmp, "proj")
    os.makedirs(kit)
    os.makedirs(os.path.join(proj, "spec", "_fontes"))
    git(kit, "init", "-q")
    git(kit, "commit", "-q", "--allow-empty", "-m", "a")
    git(kit, "tag", "v1.9.0")
    git(kit, "commit", "-q", "--allow-empty", "-m", "b")
    git(kit, "tag", "v1.10.0")
    git(kit, "commit", "-q", "--allow-empty", "-m", "c, depois da tag")

    def rodar(gravado, pasta=None, **env):
        pasta = pasta or proj
        caminho = os.path.join(pasta, "spec", "_fontes", "kit.json")
        if gravado is None:
            if os.path.exists(caminho):
                os.remove(caminho)
        else:
            with open(caminho, "w") as f:
                f.write(gravado if isinstance(gravado, str) else json.dumps(gravado))
        e = {k: v for k, v in os.environ.items() if k != "SPEC_KIT"}
        e.update(CLAUDE_PROJECT_DIR=pasta, **env)
        r = subprocess.run([sys.executable, HOOK], input="{}", capture_output=True, text=True, env=e)
        return r.returncode, r.stdout.strip()

    rc, out = rodar({"versao": "v1.9.0", "kit": kit})
    msg = json.loads(out).get("systemMessage", "") if out else ""
    conferir("avisa quando a ultima tag e mais nova, com as duas versoes",
             rc == 0 and "v1.10.0 disponível" in msg and "está em v1.9.0" in msg)
    conferir("o aviso vai so ao usuario: sem contexto para o modelo", out and "additionalContext" not in out)
    conferir("versao numerica, nao de texto: v1.10.0 e mais nova que v1.9.0", bool(msg))
    conferir("cala na ultima tag", rodar({"versao": "v1.10.0", "kit": kit}) == (0, ""))
    conferir("cala depois da ultima tag (commits sem release)",
             rodar({"versao": "v1.10.0-1-gabc1234-dirty", "kit": kit}) == (0, ""))
    aviso = lambda out: json.loads(out).get("systemMessage", "") if out else ""
    conferir("sem versao gravada: avisa como desconhecida", "versão desconhecida" in aviso(rodar({"kit": kit})[1]))
    conferir("SPEC_KIT vence o caminho gravado",
             "disponível" in aviso(rodar({"versao": "v1.9.0", "kit": "/nao/existe"}, SPEC_KIT=kit)[1]))
    conferir("sem kit.json: silencio", rodar(None) == (0, ""))
    conferir("kit fora desta maquina: silencio", rodar({"versao": "v1.9.0", "kit": "/nao/existe"}) == (0, ""))
    conferir("kit.json quebrado: silencio", rodar("{nao e json") == (0, ""))
    semtag = os.path.join(tmp, "semtag")
    os.makedirs(semtag)
    git(semtag, "init", "-q")
    git(semtag, "commit", "-q", "--allow-empty", "-m", "a")
    conferir("kit sem tag: silencio", rodar({"versao": "v1.9.0", "kit": semtag}) == (0, ""))

    # O kit pela convencao: clonado na raiz da pasta dos projetos e achado subindo a partir do projeto,
    # sem caminho no kit.json. A tag nova chega pela busca diaria, sem ninguem fazer git pull no kit.
    origem = os.path.join(tmp, "origem")
    os.makedirs(origem)
    git(origem, "init", "-q")
    git(origem, "commit", "-q", "--allow-empty", "-m", "a")
    git(origem, "tag", "v2.0.0")
    projetos = os.path.join(tmp, "projetos")
    clone = os.path.join(projetos, "spec-kit")
    subprocess.run(["git", "clone", "-q", origem, clone], check=True, capture_output=True)
    open(os.path.join(clone, "COMO-REPLICAR.md"), "w").close()
    app = os.path.join(projetos, "app")
    os.makedirs(os.path.join(app, "spec", "_fontes"))
    git(origem, "tag", "v2.1.0")
    conferir("acha o kit ao lado sem caminho no kit.json e busca a tag que o clone nao tinha",
             "v2.1.0 disponível" in aviso(rodar({"versao": "v2.0.0"}, pasta=app)[1]))
    git(origem, "tag", "v2.2.0")
    conferir("busca as tags no maximo uma vez por dia",
             "v2.1.0 disponível" in aviso(rodar({"versao": "v2.0.0"}, pasta=app)[1]))
    marca = os.path.join(clone, ".git", "spec-kit-busca")
    velho = time.time() - 2 * 86400

    def envelhecer():
        if os.path.exists(marca):
            os.utime(marca, (velho, velho))
    envelhecer()
    conferir("passado um dia, busca de novo", "v2.2.0 disponível" in aviso(rodar({"versao": "v2.0.0"}, pasta=app)[1]))
    git(clone, "remote", "set-url", "origin", os.path.join(tmp, "nao-existe"))
    envelhecer()
    rc, out = rodar({"versao": "v2.0.0"}, pasta=app)
    conferir("remoto fora do ar: avisa pelas tags que tem, sem erro", rc == 0 and "v2.2.0 disponível" in aviso(out))
    conferir("SPEC_KIT vence a convencao", rodar({"versao": "v1.10.0"}, pasta=app, SPEC_KIT=kit) == (0, ""))
    conferir("o caminho antigo do kit.json perde para a convencao",
             "v2.2.0 disponível" in aviso(rodar({"versao": "v2.0.0", "kit": kit}, pasta=app)[1]))
    oculto = os.path.join(tmp, "outros", ".spec-kit")
    subprocess.run(["git", "clone", "-q", origem, oculto], check=True, capture_output=True)
    open(os.path.join(oculto, "COMO-REPLICAR.md"), "w").close()
    fundo = os.path.join(tmp, "outros", "cliente", "app")
    os.makedirs(os.path.join(fundo, "spec", "_fontes"))
    conferir("acha .spec-kit, de projeto numa subpasta",
             "disponível" in aviso(rodar({"versao": "v1.0.0"}, pasta=fundo)[1]))

print(f"aviso-kit: {len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
