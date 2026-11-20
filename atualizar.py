#!/usr/bin/env python3
"""Parte mecanica do ATUALIZAR.md: diagnostica e traz as copias diretas do kit, sem o modelo.

Uso (da raiz do projeto):
  python3 <kit>/atualizar.py            diagnostico, nao escreve nada
  python3 <kit>/atualizar.py --aplicar  copia o que pode ser copiado e diz o que ficou para a mao

As pecas vem do maquina.json do kit. Cada uma cai num estado:
  ok        igual a origem atual
  modo      igual, mas sem o bit de execucao que a origem tem
  defasada  igual a uma versao antiga da origem, no historico do git do kit: copia sem edicao
  falta     nao existe, e o sinal da peca vale neste projeto
  editada   diferente de toda versao da origem: alguem a mudou aqui, e so a mao resolve
  adaptada  editada registrada com --portada, e o kit nao mudou a origem desde entao: conta como ok
  merge     adaptada cuja origem o kit mudou: o --aplicar faz o merge de tres vias, e so conflito vai a mao
  fork      adaptacao registrada em peca core (trava, validador, receita): core nao tem adaptacao
            local, e o grupo para ate levar a mudanca ao spec-kit e rodar --trocar
  fora      o sinal nao vale (outro runtime, sem hooks de commit): nao entra
  sobra     arquivo numa pasta de copia direta que a origem nao tem mais: sai a mao

A copia intacta se reconhece pelo historico, nao por versao gravada: assim atualiza tambem o
projeto que nunca gravou versao, e a edicao local nunca e sobrescrita. Toda peca trocada era igual
a uma versao do kit, entao nada se perde que o git do kit nao guarde. Pelo mesmo motivo, com o kit
sujo em peca do manifesto o --aplicar, o --portada e o --trocar recusam: copia suja nao bate com
commit nenhum e viraria editada no projeto. So o diagnostico roda.

Grupo com peca editada fica parado inteiro, merge incluido: o harness e o que ele testa andam juntos.

Adaptacao local nao e escudo contra o kit. A copia que o projeto adapta de proposito (o pre-commit com
o NAO_VERSIONAR, uma convencao de data) se registra uma vez com --portada CAMINHO, depois de portada a
mao: o kit.json guarda o blob local e o da origem ("adaptadas"). Enquanto o kit nao mexe na origem,
ela conta como ok e a versao e gravada; quando mexe, a mudanca entra por merge de tres vias com a base
exata registrada, sem a mao. Editada cuja edicao nao vale guardar sai com --trocar CAMINHO: entra a
copia do kit.

Peca core ("core" no maquina.json: as travas, os validadores e as receitas) nao tem adaptacao local:
peculiaridade de projeto entra pela instancia que o core le (fixtures, listas, conf), e mecanismo ou
politica nova se muda no spec-kit e desce a todos pela atualizacao — senao cada projeto, atualizando
pelo mesmo kit, anda com uma receita diferente. Peculiaridade sem lugar e lacuna do kit: abre-se o
ponto de calibracao la. O --portada recusa nessas pecas, e o registro antigo aparece como fork.

Respostas do spec/_fontes/kit.json que este script aplica: runtimes (lista; vence a deteccao pelas
pastas) e opcionais ({"custo": false} deixa fora as pecas do modulo; sem resposta, entram, e o hook
do settings.json que ainda aponta para peca fora vira pendencia, porque falharia a cada chamada).

Atribuicao nao e resposta: nenhum projeto leva a marca do Claude Code no commit nem no PR. Onde ha
.claude/settings.json, o "attribution" vazio entra. O settings.json so e regravado se a regravacao
preserva o resto dele byte a byte; senao, fica pendente, para a mao.

O opencode fica na linha 1.x: o safety-net.js e da API de plugin da 1.x, e na 2.x a trava some sem
erro. Onde o opencode vale, o CLI na 2.x vira pendencia.

Versao: quando o --aplicar deixa toda copia direta em dia, grava a do kit em spec/_fontes/kit.json
(com a data; sem o caminho do kit, que e de cada maquina e se acha pela
convencao), e o aviso-kit.py avisa na sessao quando sai tag nova. Com copia
pendente, a versao gravada fica a anterior: ela diz o que o projeto tem, nao o que tentou ter.

O settings.json do projeto deve ao do kit os hooks das pecas que tem: a fiacao (a peca chega pela
copia, a fiacao nao, e o hook ficaria mudo sem ninguem saber) e, nas travas, o "onFailure": "block",
sem o qual a trava que falha libera a chamada. O --aplicar regrava os dois pela regra do attribution;
no formato proprio, a pendencia traz o trecho exato a colar.

Ajuste que nao e copia (atribuicao, hook orfao, sem fiacao ou sem a forma que barra, CLI do opencode,
erro de --portada/--trocar) avisa
e sai 1, mas nao segura a versao: senao um settings.json de formato proprio prendia a versao para
sempre, e o aviso-kit dizia "versao desconhecida" em toda sessao de um projeto em dia.
Sai 0 quando nada ficou pendente; 1 quando ha o que aplicar (no diagnostico) ou resolver a mao.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
ORDEM = ("editada", "fork", "merge", "sobra", "defasada", "falta", "modo")


def blob(caminho):
    """Hash de blob do git, sem chamar o git: compara o arquivo do projeto com o historico do kit."""
    with open(caminho, "rb") as f:
        dados = f.read()
    return hashlib.sha1(b"blob %d\0" % len(dados) + dados).hexdigest()


def historico(origem):
    """Todo blob que a origem ja teve no git do kit, renomeacoes incluidas."""
    r = subprocess.run(["git", "-C", KIT, "log", "--follow", "--format=", "--raw", "--no-abbrev", "--", origem],
                       capture_output=True, text=True)
    hashes = set()
    for linha in r.stdout.splitlines():
        if linha.startswith(":"):
            hashes.update(linha.split()[2:4])
    hashes.discard("0" * 40)
    return hashes


def nome(proj, caminho):
    """O caminho como a saida e o kit.json o mostram: relativo ao projeto, ou com ~ na memoria."""
    if caminho.startswith(proj + os.sep):
        return os.path.relpath(caminho, proj)
    return caminho.replace(os.path.expanduser("~"), "~", 1)


def executavel(caminho):
    return bool(os.stat(caminho).st_mode & stat.S_IXUSR)


def sinais(proj, respostas):
    def tem(*ps):
        return any(os.path.exists(os.path.join(proj, p)) for p in ps)
    s = {"claude": tem(".claude"), "opencode": tem(".opencode", "opencode.json"),
         "spec": tem("spec/_fontes"), "hooks": tem("spec/_fontes/hooks")}
    if isinstance(respostas.get("runtimes"), list):  # a resposta vence a deteccao
        s.update(claude="claude" in respostas["runtimes"], opencode="opencode" in respostas["runtimes"])
    return s


OCULTA = {"commit": "", "pr": ""}  # o Claude Code esconde a atribuicao com texto vazio


def atribuicao(proj, aplicar):
    """A marca do Claude Code escondida no settings.json: ok, pendente, aplicada ou o motivo da mao.
    None sem settings.json, que chega com o attribution vazio quando vem do kit."""
    caminho = os.path.join(proj, ".claude", "settings.json")
    if not os.path.exists(caminho):
        return None
    try:
        with open(caminho) as f:
            texto = f.read()
        cfg = json.loads(texto)
    except (OSError, ValueError):
        return "a mao: sem .claude/settings.json legivel"
    if not isinstance(cfg, dict):
        return "a mao: sem .claude/settings.json legivel"
    if cfg.get("attribution") == OCULTA:
        return "ok"
    if json.dumps(cfg, indent=2, ensure_ascii=False) + "\n" != texto:
        return "a mao: o settings.json tem formato proprio, e regravar mudaria o resto dele"
    if not aplicar:
        return "pendente"
    cfg["attribution"] = dict(OCULTA)
    with open(caminho, "w") as f:
        f.write(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    return "aplicada"


def opencode_2(tem):
    """A versao do CLI do opencode quando e 2.x ou mais nova, onde o opencode vale; senao None."""
    if not tem["opencode"]:
        return None
    try:
        r = subprocess.run(["opencode", "--version"], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.match(r"\s*v?(\d+)\.", r.stdout)
    return r.stdout.strip() if m and int(m.group(1)) >= 2 else None


def pecas(proj):
    """As pecas do manifesto, com pasta aberta em arquivos e o $MEM resolvido."""
    mem = os.path.expanduser("~/.claude/projects/" + re.sub(r"[^A-Za-z0-9]", "-", proj) + "/memory")
    with open(os.path.join(KIT, "maquina.json")) as f:
        manifesto = json.load(f)["pecas"]
    for p in manifesto:
        destino = os.path.join(proj, p["destino"]) if not p["destino"].startswith("$MEM/") \
            else os.path.join(mem, p["destino"][5:])
        origem = os.path.join(KIT, p["origem"])
        if os.path.isdir(origem):
            for raiz, dirs, arqs in os.walk(origem):
                dirs[:] = sorted(d for d in dirs if d != "__pycache__")
                for a in sorted(arqs):
                    rel = os.path.relpath(os.path.join(raiz, a), origem)
                    yield dict(p, origem=os.path.join(p["origem"], rel), destino=os.path.join(destino, rel), pasta=destino)
        else:
            yield dict(p, destino=destino)


def sujas():
    """Origens do manifesto com mudanca nao commitada no kit. Copia suja nao bate com commit
    nenhum: no projeto ela viraria editada inexplicavel, e o blob que o --portada registraria
    pode nem existir no git do kit, o que quebra o merge futuro. Aconteceu: o safety-net.sh de
    um projeto nao casava com blob nenhum do historico, porque veio de um kit sujo."""
    r = subprocess.run(["git", "-C", KIT, "status", "--porcelain", "-uall", "--no-renames"],
                       capture_output=True, text=True)
    with open(os.path.join(KIT, "maquina.json")) as f:
        origens = [p["origem"] for p in json.load(f)["pecas"]]
    return sorted({c for c in (linha[3:] for linha in r.stdout.splitlines())
                   if any(c == o or c.startswith(o + "/") for o in origens)})


def ler_settings(caminho):
    """O settings.json como dict, ou None se falta, nao e JSON ou nao e objeto."""
    try:
        with open(caminho) as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return None
    return cfg if isinstance(cfg, dict) else None


def entradas(cfg):
    """Triplas (evento, regra, hook) dos hooks com comando. Settings escrito a mao pode ter qualquer
    forma: o que nao e o esperado se ignora."""
    def dicts(x):
        return [i for i in (x if isinstance(x, list) else []) if isinstance(i, dict)]
    hooks = cfg.get("hooks") if isinstance(cfg.get("hooks"), dict) else {}
    return [(ev, r, h) for ev, regras in hooks.items() for r in dicts(regras)
            for h in dicts(r.get("hooks")) if isinstance(h.get("command"), str)]


def ganchos(cfg):
    """Pares (evento, comando) dos hooks."""
    return [(ev, h["command"]) for ev, _, h in entradas(cfg)]


def hooks_orfaos(proj, itens):
    """Comandos de hook do settings.json que chamam peca fora: o arquivo some, e o hook falha sempre."""
    fora = {os.path.relpath(i["destino"], proj) for i in itens if i["estado"] == "fora"}
    cfg = ler_settings(os.path.join(proj, ".claude", "settings.json"))
    if cfg is None:
        return []
    cmds = [c for _, c in ganchos(cfg)]
    status = cfg.get("statusLine")
    cmds.append(status.get("command") if isinstance(status, dict) else None)
    return [c for c in cmds if isinstance(c, str) and any(f"$CLAUDE_PROJECT_DIR/{d}" in c for d in fora)]


def hooks_devidos(proj, itens):
    """O que o settings.json do projeto deve ao do kit nos hooks das pecas que o projeto tem: lista de
    (evento, peca, regra do kit, hook do kit, falta). Falta "fiacao": o evento nao chama a peca em
    formato de comando nenhum, e hook novo do kit (ou que mudou de evento) chegaria ao projeto sem
    nunca rodar. Falta "onFailure": chama, mas sem o "block" que o kit poe nas travas."""
    kit = ler_settings(os.path.join(KIT, "claude", "settings.json"))
    cfg = ler_settings(os.path.join(proj, ".claude", "settings.json"))
    if kit is None or cfg is None:
        return []
    dentro = {os.path.relpath(i["destino"], proj) for i in itens if i["estado"] != "fora"}
    locais = entradas(cfg)
    devidos = {}
    for ev, regra, hook in entradas(kit):
        for d in dentro:
            if f"$CLAUDE_PROJECT_DIR/{d}" not in hook["command"] or (ev, d) in devidos:
                continue
            ligados = [h for e, _, h in locais if e == ev and d in h["command"]]
            if not ligados:
                devidos[(ev, d)] = (ev, d, regra, hook, "fiacao")
            elif hook.get("onFailure") == "block" and any(h.get("onFailure") != "block" for h in ligados):
                devidos[(ev, d)] = (ev, d, regra, hook, "onFailure")
    return [devidos[k] for k in sorted(devidos)]


def ligar_hooks(proj, devidos, aplicar):
    """Leva ao settings.json o que ele deve ao do kit. Regrava so quando a regravacao preserva o resto
    byte a byte, a regra do attribution; senao, cada falta sai com o trecho exato a colar. A fiacao
    entra na regra de mesmo matcher, ou numa regra nova igual a do kit. Devolve (linhas, pendentes)."""
    caminho = os.path.join(proj, ".claude", "settings.json")
    with open(caminho) as f:
        texto = f.read()
    cfg = json.loads(texto)
    canonico = json.dumps(cfg, indent=2, ensure_ascii=False) + "\n" == texto
    linhas, pendentes = [], []
    for ev, d, regra, hook, falta in devidos:
        regras = cfg.get("hooks", {}).get(ev, []) if isinstance(cfg.get("hooks", {}), dict) else None
        if falta == "fiacao":
            o_que, feito = f"hook do kit sem fiacao, ligar {d} em {ev}", f"fiacao ligada, {d} em {ev}"
            trecho = f"em hooks.{ev}" + (f", na regra de matcher {regra['matcher']}" if regra.get("matcher") else "") \
                + ": " + json.dumps(hook, ensure_ascii=False)
        else:
            o_que, feito = f"trava sem a forma que barra, {d} em {ev}", f"trava com a forma que barra, {d} em {ev}"
            trecho = f'no hook de {d} em hooks.{ev}: "onFailure": "block"'
        if not canonico or not isinstance(regras, list):
            linhas.append(f"{o_que}; a mao, porque o settings.json tem formato proprio: colar {trecho}")
            pendentes.append(d)
        elif not aplicar:
            linhas.append(f"{o_que}; o --aplicar regrava")
            pendentes.append(d)
        else:
            if falta == "onFailure":
                for e, _, h in entradas(cfg):
                    if e == ev and d in h["command"]:
                        h["onFailure"] = "block"
            else:
                cfg.setdefault("hooks", {}).setdefault(ev, regras)
                alvo = next((r for r in regras if isinstance(r, dict) and r.get("matcher") == regra.get("matcher")
                             and isinstance(r.get("hooks"), list)), None)
                if alvo is None:
                    regras.append({**{k: v for k, v in regra.items() if k != "hooks"}, "hooks": [dict(hook)]})
                else:
                    alvo["hooks"].append(dict(hook))
            linhas.append(feito)
    if aplicar and len(pendentes) < len(devidos):
        with open(caminho, "w") as f:
            f.write(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    return linhas, pendentes


def diagnosticar(proj, respostas):
    tem = sinais(proj, respostas)
    adaptadas = respostas.get("adaptadas") if isinstance(respostas.get("adaptadas"), dict) else {}
    itens, pastas = [], {}
    for p in pecas(proj):
        origem = os.path.join(KIT, p["origem"])
        if p.get("pasta"):
            pastas.setdefault(p["pasta"], set()).add(p["destino"])
        if not tem[p["sinal"]] or respostas.get("opcionais", {}).get(p.get("opcional")) is False:
            estado = "fora"
        elif not os.path.exists(p["destino"]):
            estado = "falta"
        else:
            b = blob(p["destino"])
            if b == blob(origem):
                estado = "modo" if executavel(origem) and not executavel(p["destino"]) else "ok"
            elif b in historico(p["origem"]):
                estado = "defasada"
            else:
                reg = adaptadas.get(nome(proj, p["destino"]))
                if reg and reg.get("local") == b:
                    if p.get("core"):
                        estado = "fork"
                    else:
                        estado = "adaptada" if reg.get("kit") == blob(origem) else "merge"
                else:
                    estado = "editada"
        itens.append(dict(p, estado=estado))
    for pasta, esperados in pastas.items():
        if os.path.isdir(pasta):
            for raiz, dirs, arqs in os.walk(pasta):
                dirs[:] = [d for d in dirs if d != "__pycache__"]
                for a in arqs:
                    c = os.path.join(raiz, a)
                    if c not in esperados:
                        itens.append({"origem": None, "destino": c, "grupo": None, "sinal": None, "estado": "sobra"})
    parados = {i["grupo"] for i in itens if i["estado"] in ("editada", "fork")}
    tamanho = {}
    for i in itens:
        tamanho[i["grupo"]] = tamanho.get(i["grupo"], 0) + 1
    for i in itens:  # grupo de uma peca so nao precisa de nome na saida
        i["sozinha"] = tamanho[i["grupo"]] == 1
    return itens, parados


def mesclar(i, reg):
    """Merge de tres vias da copia adaptada: base e a origem que ela portou, registrada no kit.json.
    Devolve o texto mesclado, ou None quando ha conflito ou a base nao esta mais no git do kit."""
    base = subprocess.run(["git", "-C", KIT, "cat-file", "blob", reg.get("kit", "")], capture_output=True)
    if base.returncode:
        return None
    with tempfile.NamedTemporaryFile(delete=False) as f:
        f.write(base.stdout)
    try:
        r = subprocess.run(["git", "merge-file", "-p", "-L", "projeto", "-L", "kit anterior", "-L", "kit",
                            i["destino"], f.name, os.path.join(KIT, i["origem"])], capture_output=True)
    finally:
        os.unlink(f.name)
    return r.stdout if r.returncode == 0 else None


def aplicar(proj, itens, gravado):
    """Merge nas adaptadas que o kit mudou, depois a copia do resto; grupo parado (editada ou
    conflito de merge) fica inteiro como esta, entao todo merge se calcula antes de escrever
    qualquer peca. Devolve (pecas feitas, grupos parados)."""
    feitos = 0
    adaptadas = gravado.setdefault("adaptadas", {})
    mesclados = {}
    for i in itens:
        if i["estado"] != "merge":
            continue
        texto = mesclar(i, adaptadas[nome(proj, i["destino"])])
        if texto is None:
            i["estado"], i["conflito"] = "editada", True
        else:
            mesclados[id(i)] = texto
    parados = {i["grupo"] for i in itens if i["estado"] in ("editada", "fork")}
    for i in itens:
        if i["estado"] != "merge" or i["grupo"] in parados:
            continue
        with open(i["destino"], "wb") as f:
            f.write(mesclados[id(i)])
        adaptadas[nome(proj, i["destino"])] = {"local": blob(i["destino"]),
                                               "kit": blob(os.path.join(KIT, i["origem"]))}
        i["estado"] = "adaptada"
        feitos += 1
    for i in itens:
        if i["estado"] not in ("defasada", "falta", "modo") or i["grupo"] in parados:
            continue
        origem = os.path.join(KIT, i["origem"])
        if i["estado"] != "modo":
            os.makedirs(os.path.dirname(i["destino"]), exist_ok=True)
            shutil.copyfile(origem, i["destino"])
        if executavel(origem):
            os.chmod(i["destino"], os.stat(i["destino"]).st_mode | 0o111)
        i["estado"] = "ok"
        feitos += 1
    return feitos, parados


def registrar(proj, itens, gravado, portadas, trocadas):
    """--portada e --trocar, so em copia que difere do kit. Devolve os erros."""
    erros = []
    por_nome = {nome(proj, i["destino"]): i for i in itens if i["origem"]}
    adaptadas = gravado.setdefault("adaptadas", {})
    for dado, trocar in [(c, False) for c in portadas] + [(c, True) for c in trocadas]:
        caminho = os.path.expanduser(dado)
        chave = nome(proj, caminho if os.path.isabs(caminho) else os.path.normpath(os.path.join(proj, caminho)))
        i = por_nome.get(chave)
        if not i:
            erros.append(f"{dado}: nao e copia direta do manifesto")
        elif not trocar and i.get("core"):
            erros.append(f"{dado}: peca core nao tem adaptacao local — a mudanca se faz no spec-kit e "
                         "desce pela atualizacao; edicao que nao vale guardar sai com --trocar")
        elif trocar and i["estado"] in ("editada", "merge", "adaptada", "fork"):
            origem = os.path.join(KIT, i["origem"])
            shutil.copyfile(origem, i["destino"])
            if executavel(origem):
                os.chmod(i["destino"], os.stat(i["destino"]).st_mode | 0o111)
            adaptadas.pop(chave, None)
        elif not trocar and i["estado"] == "editada":
            adaptadas[chave] = {"local": blob(i["destino"]), "kit": blob(os.path.join(KIT, i["origem"]))}
        else:
            erros.append(f"{dado}: esta {i['estado']}; --portada e para editada, --trocar para editada, merge ou adaptada")
    return erros


def main():
    ap = argparse.ArgumentParser(description="Copias diretas do kit: diagnostico e, com --aplicar, a troca.")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--projeto", default=".")
    ap.add_argument("--portada", action="append", default=[], metavar="CAMINHO",
                    help="editada ja com a mudanca do kit portada a mao: registra, e passa a adaptada")
    ap.add_argument("--trocar", action="append", default=[], metavar="CAMINHO",
                    help="editada cuja edicao nao vale guardar: entra a copia do kit")
    a = ap.parse_args()
    proj = os.path.realpath(a.projeto)
    versao = subprocess.run(["git", "-C", KIT, "describe", "--tags", "--always", "--dirty"], capture_output=True,
                            text=True).stdout.strip()
    arq_versao = os.path.join(proj, "spec", "_fontes", "kit.json")
    try:
        with open(arq_versao) as f:
            gravado = json.load(f)
    except (OSError, ValueError):
        gravado = {}
    antes = json.dumps(gravado, sort_keys=True)
    itens, parados = diagnosticar(proj, gravado)
    print(f"atualizar: kit {versao}, projeto {proj} em {gravado.get('versao') or 'versao nao gravada'}")
    suja = sujas() if a.aplicar or a.portada or a.trocar else []
    if suja:
        print("  kit sujo  mudanca nao commitada em peca do manifesto: " + ", ".join(suja))
        print("            copia suja nao bate com commit nenhum e viraria editada no projeto:")
        print("            commitar (ou descartar) no kit antes de aplicar, portar ou trocar")
        return 1
    pendente, avisos = [], []
    if a.portada or a.trocar:
        avisos += registrar(proj, itens, gravado, a.portada, a.trocar)
        for e in avisos:
            print(f"  erro      {e}")
        itens, parados = diagnosticar(proj, gravado)
    if a.aplicar:
        feitos, parados = aplicar(proj, itens, gravado)
        print(f"  aplicado: {feitos} peca(s)")
    adaptadas = gravado.get("adaptadas") or {}
    for estado in ORDEM:
        for i in itens:
            if i["estado"] == estado:
                nota, n = "", nome(proj, i["destino"])
                if estado == "editada":
                    grupo = "" if i["sozinha"] else f"grupo {i['grupo']} parado; "
                    if i.get("conflito"):
                        nota = f"  ({grupo}conflito no merge com {i['origem']} do kit, base {adaptadas[n]['kit'][:7]}: " \
                               f"resolver a mao e rodar --portada {n})"
                    elif i.get("core"):
                        nota = f"  ({grupo}peca core: a mudanca se faz no spec-kit, nunca na copia local — " \
                               f"levar o diff para la; edicao que nao vale guardar: --trocar {n})"
                    elif n in adaptadas:
                        nota = f"  ({grupo}mudou depois de portada: conferir e rodar --portada {n} de novo)"
                    else:
                        nota = f"  ({grupo}portar a mao: diff com {i['origem']} do kit, depois --portada {n}; " \
                               f"edicao que nao vale guardar: --trocar {n})"
                elif estado == "fork":
                    nota = "  (adaptacao registrada em peca core pertence ao spec-kit: levar o diff " \
                           f"para la e rodar --trocar {n})"
                elif estado == "merge":
                    nota = f"  (espera o grupo {i['grupo']})" if i["grupo"] in parados \
                        else "  (o kit mudou a origem: o --aplicar faz o merge de tres vias)"
                elif i["grupo"] in parados:
                    nota = f"  (espera o grupo {i['grupo']})"
                print(f"  {estado:9} {n}{nota}")
    conta = lambda e: sum(1 for i in itens if i["estado"] == e)
    print(f"  ok {conta('ok')} | adaptada {conta('adaptada')} | fora {conta('fora')} (sinal ausente)")
    pendente += [i for i in itens if i["estado"] in ORDEM]
    for cmd in hooks_orfaos(proj, itens):
        print(f"  resposta  .claude/settings.json: hook aponta para peca fora, tirar a entrada: {cmd}")
        avisos.append(cmd)
    devidos = hooks_devidos(proj, itens)
    if devidos:
        linhas, pendentes = ligar_hooks(proj, devidos, a.aplicar)
        for linha in linhas:
            print(f"  ajuste    .claude/settings.json: {linha}")
        avisos += pendentes
    v2 = opencode_2(sinais(proj, gravado))
    if v2:
        print(f"  ambiente  opencode {v2}: o kit e da linha 1.x (o safety-net.js e da API de plugin da 1.x e, "
              "na 2.x, some sem erro); voltar a 1.19.5")
        avisos.append(v2)
    atr = atribuicao(proj, a.aplicar) if sinais(proj, gravado)["claude"] else None
    if atr and atr != "ok":
        print(f"  ajuste    .claude/settings.json: atribuicao {atr}")
        if atr != "aplicada":
            avisos.append(atr)
    if a.aplicar and os.path.isdir(os.path.dirname(arq_versao)):
        if pendente:  # so copia fora de dia segura a versao: ela diz o que o projeto tem
            print(f"  versao fica em {gravado.get('versao') or 'nenhuma'} ate resolver o que esta acima")
        else:
            gravado.update(versao=versao, atualizado_em=dt.date.today().isoformat())
            gravado.pop("kit", None)  # o caminho e de cada maquina, e o kit.json pode ir ao git
            print(f"  versao gravada: {versao}")
    if not gravado.get("adaptadas"):
        gravado.pop("adaptadas", None)
    if json.dumps(gravado, sort_keys=True) != antes and os.path.isdir(os.path.dirname(arq_versao)):
        with open(arq_versao, "w") as f:  # so quando algo mudou: registro, merge ou versao
            json.dump(gravado, f, indent=1, ensure_ascii=False)
            f.write("\n")
    return 1 if pendente or avisos else 0


if __name__ == "__main__":
    sys.exit(main())
