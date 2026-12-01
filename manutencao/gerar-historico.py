#!/usr/bin/env python3
"""Historico do pacote: grava KIT/historico com o blob atual de cada peca do manifesto e todas as suas versoes.

Uso:
  python3 manutencao/gerar-historico.py [KIT]   KIT padrao: a pasta acima desta

Roda no prepack. O pacote do npm nao tem git, entao o atualizar.py le daqui o que o git daria: a base
do merge e o historico que diz se uma copia e defasada. Entram os blobs de todos os commits, nao so os
das tags: quem adaptou a partir de um clone fora de tag precisa da base dele no pacote.

O pacote e publico, e a historia guarda o que a arvore de hoje ja nao tem. Cada versao passa pela trava
de generico do kit, no caminho de origem, com a lista local quando a maquina a tem:
  - versao atual com achado: sai 1, porque a peca vai ao pacote de qualquer jeito;
  - versao antiga com achado: sai 1 ate o hash entrar em manutencao/historico-retido. O hash retido
    fica no historico (a copia igual a ela ainda se reconhece como defasada), mas o conteudo nao vai.
O CI nao tem a lista: o arquivo versionado e o que faz o pacote de la sair igual ao da maquina de quem
lanca, onde a lista acha o que a camada de padroes nao ve.

O historico publico do kit comeca na v1.5.1. As versoes de antes, e as dos commits que viraram um so,
moram em manutencao/historico-legado: o pecas.json com os hashes de cada origem, e em objetos/ o
conteudo das que o atualizar.py le (as do pre-commit, base da migracao das listas). O hash legado
entra no historico da peca; o conteudo, so quando esta em objetos/, e passa pela trava como os outros.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAVA = os.path.join("manutencao", "verificar-generico.sh")
RETIDO = os.path.join("manutencao", "historico-retido")
LEGADO = os.path.join("manutencao", "historico-legado")
# Achado da trava no modo --historico: origem@hash:linha: motivo: trecho. O trecho nunca se repete aqui:
# o log do CI e publico para quem le o repositorio, e o trecho e justamente o que nao pode sair.
ACHADO = re.compile(r"^(?P<origem>.+)@(?P<hash>[0-9a-f]{40}):\d+: (?P<motivo>[^:]+): ")


def sair(motivo):
    print("gerar-historico: " + motivo, file=sys.stderr)
    sys.exit(1)


def git(kit, *args):
    return subprocess.run(["git", "-C", kit, *args], capture_output=True)


def blob(caminho):
    """O mesmo calculo do blob() do atualizar.py: o hash que o git daria ao arquivo do disco."""
    with open(caminho, "rb") as f:
        dados = f.read()
    return hashlib.sha1(b"blob %d\0" % len(dados) + dados).hexdigest()


def historico(kit, origem):
    """Todo blob que a origem teve no git do kit. Sem --follow a renomeacao corta a historia."""
    r = git(kit, "log", "--follow", "--format=", "--raw", "--no-abbrev", "--", origem)
    if r.returncode:
        sair("git log falhou em " + origem)
    hashes = set()
    for linha in r.stdout.splitlines():
        if linha.startswith(b":"):
            hashes.update(h.decode() for h in linha.split()[2:4])
    hashes.discard("0" * 40)  # criacao e remocao trazem zeros do lado que nao existe
    return sorted(hashes)


def retidos(kit):
    """Hashes de versoes antigas cujo conteudo o pacote nao leva. Uma por linha; # comenta."""
    caminho = os.path.join(kit, RETIDO)
    hashes = set()
    if not os.path.isfile(caminho):
        return hashes
    with open(caminho, encoding="utf-8") as f:
        for n, linha in enumerate(f, 1):
            linha = linha.split("#", 1)[0].strip()
            if not linha:
                continue
            if not re.fullmatch(r"[0-9a-f]{40}", linha):
                sair(f"{RETIDO}:{n}: esperado um hash de 40 caracteres")
            hashes.add(linha)
    return hashes


def legado(kit):
    """({origem: hashes}, {hash: conteudo}) das versoes de antes do historico publico. Sem a pasta, vazio.
    Cada objeto tem de ser um dos hashes e ter o conteudo que o nome diz: objeto trocado barra."""
    pasta = os.path.join(kit, LEGADO)
    arquivo = os.path.join(pasta, "pecas.json")
    if not os.path.isfile(arquivo):
        return {}, {}
    try:
        with open(arquivo, encoding="utf-8") as f:
            bruto = json.load(f)["pecas"]
    except (OSError, ValueError, KeyError, TypeError):
        sair(LEGADO + "/pecas.json nao se le")
    if not isinstance(bruto, dict):
        sair(LEGADO + "/pecas.json: pecas tem de ser um objeto")
    hashes = {}
    for origem, lista in bruto.items():
        if not isinstance(lista, list) or not all(isinstance(h, str) and re.fullmatch("[0-9a-f]{40}", h) for h in lista):
            sair(LEGADO + "/pecas.json: " + origem + " precisa de uma lista de hashes de 40 caracteres")
        hashes[origem] = set(lista)
    todos = set().union(*hashes.values()) if hashes else set()
    objetos = {}
    pasta_obj = os.path.join(pasta, "objetos")
    for nome in sorted(os.listdir(pasta_obj)) if os.path.isdir(pasta_obj) else []:
        if nome not in todos:
            sair(LEGADO + "/objetos/" + nome + " nao e versao de nenhuma origem do pecas.json")
        with open(os.path.join(pasta_obj, nome), "rb") as f:
            dados = f.read()
        if hashlib.sha1(b"blob %d\0" % len(dados) + dados).hexdigest() != nome:
            sair(LEGADO + "/objetos/" + nome + " nao tem o conteudo que o nome diz")
        objetos[nome] = dados
    return hashes, objetos


def achados(kit, pecas, objetos):
    """{(origem, hash): motivo} de cada versao que a trava acusa. Roda a trava que mora ao lado deste
    script, na raiz do kit alvo (as excecoes sao as dele), sobre uma copia do que iria ao pacote, com o
    pecas.json no formato final: o modo --historico le dali."""
    trava = os.path.join(KIT, TRAVA)
    if not os.path.isfile(trava):
        sair("falta " + TRAVA + ": sem a trava de generico, o historico nao vai ao pacote")
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "objetos"))
        for h, dados in objetos.items():
            with open(os.path.join(tmp, "objetos", h), "wb") as f:
                f.write(dados)
        with open(os.path.join(tmp, "pecas.json"), "w", encoding="utf-8") as f:
            json.dump({"formato": 1, "pecas": pecas}, f)
        r = subprocess.run(["sh", trava, "--historico", tmp], cwd=kit, capture_output=True)
    erro = r.stderr.decode("utf-8", "replace").splitlines()
    if r.returncode not in (0, 1):
        sair("a trava de generico nao conferiu o historico: " + " ".join(erro))
    for linha in erro:  # o aviso de lista ausente diz que so a camada de padroes rodou
        if "achado(s)" not in linha:
            print(linha, file=sys.stderr)
    achou = {}
    for linha in r.stdout.decode("utf-8", "replace").splitlines():
        m = ACHADO.match(linha)
        if not m:
            sair("a trava de generico deu uma linha fora do formato no historico")
        achou.setdefault((m["origem"], m["hash"]), m["motivo"])
    if r.returncode == 1 and not achou:
        sair("a trava de generico saiu 1 sem achado no formato")
    return achou


def origens(kit, manifesto):
    """Cada origem do manifesto. Pasta abre em arquivos, em ordem e sem __pycache__, como no atualizar.py."""
    for p in manifesto:
        caminho = os.path.join(kit, p["origem"])
        if os.path.isdir(caminho):
            for raiz, dirs, arqs in os.walk(caminho):
                dirs[:] = sorted(d for d in dirs if d != "__pycache__")
                for a in sorted(arqs):
                    yield os.path.relpath(os.path.join(raiz, a), kit)
        elif os.path.isfile(caminho):
            yield p["origem"]
        else:
            sair("a peca " + p["origem"] + " nao existe no kit")


def main():
    kit = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else KIT)
    topo = git(kit, "rev-parse", "--show-toplevel")
    if topo.returncode:
        sair(kit + " nao e um repositorio git")
    # Pasta dentro de outro repositorio: o git que responde seria o outro, e o historico sairia errado.
    if os.path.realpath(topo.stdout.decode().strip()) != os.path.realpath(kit):
        sair(kit + " nao e a raiz do proprio repositorio git")
    # Clone raso nao tem os commits antigos: o historico sairia pela metade, sem aviso.
    if git(kit, "rev-parse", "--is-shallow-repository").stdout.strip() == b"true":
        sair("clone raso: o historico precisa do git completo (git fetch --unshallow)")

    with open(os.path.join(kit, "maquina.json"), encoding="utf-8") as f:
        manifesto = json.load(f)["pecas"]

    # Tudo em memoria antes de apagar a pasta: se algo falha, o historico anterior fica como estava.
    retido = retidos(kit)
    antigos, objetos_antigos = legado(kit)
    sem_conteudo = set()
    pecas, objetos, atuais = {}, {}, {}
    for origem in sorted(set(origens(kit, manifesto))):
        hashes = sorted(set(historico(kit, origem)) | antigos.get(origem, set()))
        atual = blob(os.path.join(kit, origem))
        if atual in retido:
            sair(f"{RETIDO} retem {atual}, que e a versao atual de {origem}: ela vai ao pacote de qualquer jeito")
        pecas[origem] = {"atual": atual, "historico": hashes}
        with open(os.path.join(kit, origem), "rb") as f:
            atuais[atual] = f.read()
        for h in hashes:
            if h in objetos or h in retido:
                continue
            if h in objetos_antigos:
                objetos[h] = objetos_antigos[h]
                continue
            r = git(kit, "cat-file", "blob", h)
            if r.returncode == 0:
                objetos[h] = r.stdout
            elif h in antigos.get(origem, ()):
                sem_conteudo.add(h)  # versao legada so com o hash: reconhece a copia, nao vira base
            else:
                sair("git cat-file falhou em " + h)

    # A versao atual tambem se confere: com a arvore suja, ela ainda nao esta no historico do git.
    achou = achados(kit, pecas, dict(atuais, **objetos))
    sujas = sorted(f"{o} ({m})" for (o, h), m in achou.items() if h == pecas[o]["atual"])
    if sujas:
        sair("versao atual com achado da trava de generico, corrija antes de empacotar: " + ", ".join(sujas))
    if achou:
        linhas = sorted(f"  {h}  # {o} ({m})" for (o, h), m in achou.items())
        sair(f"versao antiga com achado da trava de generico. O conteudo dela nao pode ir ao pacote:\n"
             f"acrescente a {RETIDO} (o hash fica no historico, o conteudo nao vai):\n" + "\n".join(linhas))

    destino = os.path.join(kit, "historico")
    # Refaz tudo: objeto de versao que saiu do manifesto nao pode sobrar no pacote.
    if os.path.isdir(destino):
        shutil.rmtree(destino)
    os.makedirs(os.path.join(destino, "objetos"))
    for h, dados in objetos.items():
        with open(os.path.join(destino, "objetos", h), "wb") as f:
            f.write(dados)
    texto = json.dumps({"formato": 1, "pecas": pecas}, sort_keys=True, indent=1, ensure_ascii=False)
    with open(os.path.join(destino, "pecas.json"), "wb") as f:
        f.write((texto + "\n").encode("utf-8"))
    usados = {h for p in pecas.values() for h in p["historico"]} & retido
    nota = f", {len(usados)} versao(oes) retida(s) sem conteudo" if usados else ""
    if sem_conteudo:
        nota += f", {len(sem_conteudo)} versao(oes) legada(s) so com o hash"
    print(f"gerar-historico: {len(pecas)} origens, {len(objetos)} objetos em {destino}{nota}")


if __name__ == "__main__":
    main()
