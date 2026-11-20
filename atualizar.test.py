#!/usr/bin/env python3
"""Harness do atualizar.py: um kit falso com historico, um projeto em cada estado, e o manifesto real.

Prova que a copia sem edicao e trocada (achada no historico, renomeacao incluida), que a editada nunca
e sobrescrita e para o grupo dela, que o sinal decide o que entra, que o modo vem da origem, que a
pasta lista o que sobrou, e que o diagnostico nao escreve nada. E que a adaptacao registrada com
--portada nao e escudo: a mudanca do kit entra por merge, o conflito para o grupo, e a edicao
posterior reabre a editada.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
falhas = []


def conferir(nome, ok):
    print(("ok     " if ok else "FALHA  ") + nome)
    if not ok:
        falhas.append(nome)


def escrever(caminho, texto, exe=False):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w") as f:
        f.write(texto)
    os.chmod(caminho, 0o755 if exe else 0o644)


def ler(caminho):
    try:
        with open(caminho) as f:
            return f.read()
    except OSError:
        return None


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                   capture_output=True)


def foto(raiz):
    """Conteudo e modo de toda a arvore: o diagnostico nao pode mudar nada."""
    r = {}
    for d, _, arqs in os.walk(raiz):
        for a in arqs:
            c = os.path.join(d, a)
            r[c] = (ler(c), os.stat(c).st_mode)
    return r


with tempfile.TemporaryDirectory() as tmp:
    kit, proj, home = (os.path.join(tmp, n) for n in ("kit", "proj", "home"))
    # Kit v1
    escrever(f"{kit}/a.sh", "a v1\n")
    escrever(f"{kit}/a.test.sh", "teste de a\n")
    B1 = "".join(f"linha {n} de b\n" for n in range(12))  # renomeacao real: quase todo o arquivo fica
    escrever(f"{kit}/old_b.py", B1, exe=True)
    escrever(f"{kit}/c.js", "c\n")
    escrever(f"{kit}/fx/1.txt", "fx1 v1\n")
    escrever(f"{kit}/m.md", "memoria\n")
    escrever(f"{kit}/h", "hook\n", exe=True)
    escrever(f"{kit}/e.sh", "e\n", exe=True)
    escrever(f"{kit}/o.txt", "o\n")
    escrever(f"{kit}/n.sh", "nucleo\n")
    git(tmp, "init", "-q", kit)
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v1")
    # Kit v2: a.sh e fx/1 mudam, old_b.py vira b.py com outro conteudo, fx/2 nasce
    escrever(f"{kit}/a.sh", "a v2\n")
    escrever(f"{kit}/fx/1.txt", "fx1 v2\n")
    escrever(f"{kit}/fx/2.txt", "fx2\n")
    git(kit, "mv", "old_b.py", "b.py")
    escrever(f"{kit}/b.py", B1 + "linha nova da v2\n", exe=True)
    pecas = [
        {"origem": "a.sh", "destino": "spec/_fontes/a.sh", "sinal": "spec", "grupo": "g1"},
        {"origem": "a.test.sh", "destino": "spec/_fontes/a.test.sh", "sinal": "spec", "grupo": "g1"},
        {"origem": "b.py", "destino": ".claude/b.py", "sinal": "claude", "grupo": "b"},
        {"origem": "c.js", "destino": ".opencode/c.js", "sinal": "opencode", "grupo": "c"},
        {"origem": "fx", "destino": "spec/_fontes/fx", "sinal": "spec", "grupo": "fx"},
        {"origem": "m.md", "destino": "$MEM/m.md", "sinal": "claude", "grupo": "m"},
        {"origem": "h", "destino": "spec/_fontes/hooks/h", "sinal": "hooks", "grupo": "h"},
        {"origem": "e.sh", "destino": "spec/_fontes/e.sh", "sinal": "spec", "grupo": "e"},
        {"origem": "o.txt", "destino": "spec/_fontes/o.txt", "sinal": "spec", "grupo": "o"},
        {"origem": "g.sh", "destino": ".claude/g.sh", "sinal": "claude", "grupo": "g", "opcional": "custo"},
        {"origem": "n.sh", "destino": ".claude/n.sh", "sinal": "claude", "grupo": "nucleo", "core": True},
    ]
    escrever(f"{kit}/g.sh", "guarda\n", exe=True)
    escrever(f"{kit}/maquina.json", json.dumps({"pecas": pecas}))
    shutil.copy(os.path.join(AQUI, "atualizar.py"), kit)
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v2")
    git(kit, "tag", "v0.2.0")

    # Projeto: a.sh antigo num grupo com a.test.sh editado; b.py na versao do nome antigo; sem
    # opencode nem hooks; fx/1 antigo, fx/2 faltando e uma sobra; e.sh igual sem o +x; o.txt em dia
    escrever(f"{proj}/spec/_fontes/a.sh", "a v1\n")
    escrever(f"{proj}/spec/_fontes/a.test.sh", "teste de a, mudado no projeto\n")
    escrever(f"{proj}/.claude/b.py", B1)
    escrever(f"{proj}/spec/_fontes/fx/1.txt", "fx1 v1\n")
    escrever(f"{proj}/spec/_fontes/fx/velho.txt", "o kit apagou\n")
    escrever(f"{proj}/spec/_fontes/e.sh", "e\n")
    escrever(f"{proj}/spec/_fontes/o.txt", "o\n")
    escrever(f"{proj}/.claude/n.sh", "nucleo\n")
    env = {**os.environ, "HOME": home}
    mem = os.path.join(home, ".claude", "projects", proj.replace("/", "-").replace(".", "-").replace("_", "-"),
                       "memory", "m.md")

    def rodar(*args):
        r = subprocess.run([sys.executable, os.path.join(kit, "atualizar.py"), *args], cwd=proj, env=env,
                           capture_output=True, text=True)
        estados = {}
        for linha in r.stdout.splitlines()[1:]:
            partes = linha.split()
            if len(partes) >= 2 and partes[0] in ("editada", "fork", "merge", "sobra", "defasada", "falta", "modo"):
                estados[partes[1]] = partes[0]
        return r, estados

    antes = foto(proj)
    r, est = rodar()
    conferir("diagnostico: sai 1 com pendencia e nao escreve nada", r.returncode == 1 and foto(proj) == antes
             and not os.path.exists(mem))
    conferir("versao antiga no historico e defasada", est.get("spec/_fontes/a.sh") == "defasada")
    conferir("versao antiga com o nome de antes da renomeacao e defasada", est.get(".claude/b.py") == "defasada")
    conferir("diferente de toda versao e editada", est.get("spec/_fontes/a.test.sh") == "editada")
    conferir("pasta vale por arquivo: antigo, faltando e sobra",
             est.get("spec/_fontes/fx/1.txt") == "defasada" and est.get("spec/_fontes/fx/2.txt") == "falta"
             and est.get("spec/_fontes/fx/velho.txt") == "sobra")
    conferir("memoria vai para a pasta do Claude Code do projeto", est.get(mem.replace(home, "~")) == "falta")
    conferir("sem o sinal a peca fica fora", ".opencode/c.js" not in est and "spec/_fontes/hooks/h" not in est
             and "fora 2 " in r.stdout)
    conferir("igual sem o bit de execucao da origem e modo", est.get("spec/_fontes/e.sh") == "modo")
    conferir("em dia nao aparece", "spec/_fontes/o.txt" not in est)
    conferir("a peca do grupo parado diz que espera", "espera o grupo g1" in r.stdout)

    r, est = rodar("--aplicar")
    conferir("aplicar: sai 1 enquanto ha editada", r.returncode == 1)
    conferir("aplicar: a editada fica como estava",
             ler(f"{proj}/spec/_fontes/a.test.sh") == "teste de a, mudado no projeto\n")
    conferir("aplicar: o grupo da editada fica parado inteiro", ler(f"{proj}/spec/_fontes/a.sh") == "a v1\n")
    conferir("aplicar: a defasada vira a atual, com o modo da origem",
             ler(f"{proj}/.claude/b.py") == ler(f"{kit}/b.py") and os.access(f"{proj}/.claude/b.py", os.X_OK))
    conferir("aplicar: a pasta atualiza e cria, e a sobra fica para a mao",
             ler(f"{proj}/spec/_fontes/fx/1.txt") == "fx1 v2\n" and ler(f"{proj}/spec/_fontes/fx/2.txt") == "fx2\n"
             and os.path.exists(f"{proj}/spec/_fontes/fx/velho.txt"))
    conferir("aplicar: a memoria nasce na pasta do projeto", ler(mem) == "memoria\n")
    conferir("aplicar: o modo e corrigido sem mudar o conteudo",
             os.access(f"{proj}/spec/_fontes/e.sh", os.X_OK) and ler(f"{proj}/spec/_fontes/e.sh") == "e\n")
    conferir("aplicar: peca fora nao entra", not os.path.exists(f"{proj}/.opencode/c.js"))
    conferir("aplicar com pendencia nao grava versao", not os.path.exists(f"{proj}/spec/_fontes/kit.json")
             and "versao fica em nenhuma" in r.stdout)

    # Resolvida a editada e apagada a sobra, o grupo anda e tudo fica em dia
    escrever(f"{proj}/spec/_fontes/a.test.sh", "teste de a\n")
    os.remove(f"{proj}/spec/_fontes/fx/velho.txt")
    r, _ = rodar("--aplicar")
    r2, est2 = rodar()
    conferir("resolvida a mao, o grupo anda e o projeto fica em dia",
             ler(f"{proj}/spec/_fontes/a.sh") == "a v2\n" and r.returncode == 0 and r2.returncode == 0 and not est2)
    gravado = json.loads(ler(f"{proj}/spec/_fontes/kit.json") or "{}")
    conferir("em dia, grava a versao do kit, e nao o caminho dele", gravado.get("versao") == "v0.2.0"
             and "kit" not in gravado and "em v0.2.0" in r2.stdout.splitlines()[0])
    gravado["kit"] = "/caminho/de/outra/maquina"
    escrever(f"{proj}/spec/_fontes/kit.json", json.dumps(gravado))
    rodar("--aplicar")
    conferir("o caminho que o kit.json antigo gravava sai na atualizacao",
             "kit" not in json.loads(ler(f"{proj}/spec/_fontes/kit.json") or "{}"))

    # Adaptacao local registrada: conta como ok so enquanto o kit nao mexe na origem. O arquivo ganha
    # corpo antes, porque trecho vizinho e conflito legitimo no merge de tres vias
    MIOLO = "".join(f"linha {n} de a\n" for n in range(8))
    escrever(f"{kit}/a.sh", "a v2\n" + MIOLO)
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v2.1")
    git(kit, "tag", "v0.2.1")
    rodar("--aplicar")
    escrever(f"{proj}/spec/_fontes/a.sh", "a v2\n" + MIOLO + "local\n")
    r, est = rodar()
    conferir("adaptacao sem registro e editada, com a dica do --portada",
             est.get("spec/_fontes/a.sh") == "editada" and "--portada spec/_fontes/a.sh" in r.stdout)
    r, _ = rodar("--portada", "spec/_fontes/o.txt")
    conferir("--portada em copia igual ao kit: erro, nada registrado", r.returncode == 1 and "erro" in r.stdout
             and "adaptadas" not in (ler(f"{proj}/spec/_fontes/kit.json") or ""))
    r, est = rodar("--portada", "spec/_fontes/a.sh")
    reg = json.loads(ler(f"{proj}/spec/_fontes/kit.json")).get("adaptadas", {}).get("spec/_fontes/a.sh", {})
    conferir("--portada registra os dois blobs e a peca sai da pendencia",
             r.returncode == 0 and not est and "adaptada 1" in r.stdout and set(reg) == {"local", "kit"})
    r, _ = rodar("--aplicar")
    conferir("adaptada conta como em dia: a versao e gravada",
             r.returncode == 0 and json.loads(ler(f"{proj}/spec/_fontes/kit.json")).get("versao") == "v0.2.1")
    # Kit v3 muda a origem adaptada e o harness do grupo: a mudanca entra por merge, sem a mao
    escrever(f"{kit}/a.sh", "a v3\n" + MIOLO)
    escrever(f"{kit}/a.test.sh", "teste de a v3\n")
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v3")
    git(kit, "tag", "v0.3.0")
    antes = foto(proj)
    r, est = rodar()
    conferir("o kit mudou a origem: a adaptada vira merge, o grupo nao para, nada escrito",
             est.get("spec/_fontes/a.sh") == "merge" and est.get("spec/_fontes/a.test.sh") == "defasada"
             and "espera" not in r.stdout and r.returncode == 1 and foto(proj) == antes)
    r, est = rodar("--aplicar")
    reg2 = json.loads(ler(f"{proj}/spec/_fontes/kit.json")).get("adaptadas", {}).get("spec/_fontes/a.sh", {})
    conferir("aplicar: merge de tres vias guarda a adaptacao e traz a mudanca do kit",
             ler(f"{proj}/spec/_fontes/a.sh") == "a v3\n" + MIOLO + "local\n"
             and ler(f"{proj}/spec/_fontes/a.test.sh") == "teste de a v3\n")
    conferir("aplicar: o registro acompanha e a versao avanca", reg2 != reg and set(reg2) == {"local", "kit"}
             and r.returncode == 0 and json.loads(ler(f"{proj}/spec/_fontes/kit.json")).get("versao") == "v0.3.0")
    # Kit v4 mexe na linha vizinha da adaptacao: conflito, o grupo para, a versao fica
    A4 = "a v4\n" + MIOLO.replace("linha 7 de a", "kit")
    escrever(f"{kit}/a.sh", A4)
    escrever(f"{kit}/a.test.sh", "teste de a v4\n")
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v4")
    git(kit, "tag", "v0.4.0")
    r, est = rodar("--aplicar")
    conferir("conflito no merge: a copia fica, com a base na dica, e o grupo para",
             ler(f"{proj}/spec/_fontes/a.sh") == "a v3\n" + MIOLO + "local\n"
             and ler(f"{proj}/spec/_fontes/a.test.sh") == "teste de a v3\n" and est.get("spec/_fontes/a.sh") == "editada" and "conflito" in r.stdout and f"base {reg2['kit'][:7]}" in r.stdout
             and "espera o grupo g1" in r.stdout and r.returncode == 1)
    conferir("conflito: a versao fica na anterior",
             json.loads(ler(f"{proj}/spec/_fontes/kit.json")).get("versao") == "v0.3.0")
    escrever(f"{proj}/spec/_fontes/a.sh", A4 + "local\n")
    rodar("--portada", "spec/_fontes/a.sh")
    r, _ = rodar("--aplicar")
    conferir("resolvido e portado de novo, o grupo anda e a versao avanca",
             ler(f"{proj}/spec/_fontes/a.test.sh") == "teste de a v4\n" and r.returncode == 0
             and json.loads(ler(f"{proj}/spec/_fontes/kit.json")).get("versao") == "v0.4.0")
    escrever(f"{proj}/spec/_fontes/a.sh", A4 + "mexeu\n")
    r, est = rodar()
    conferir("mexida depois de portada: volta a editada e diz", est.get("spec/_fontes/a.sh") == "editada"
             and "depois de portada" in r.stdout)
    r, est = rodar("--trocar", "spec/_fontes/a.sh")
    conferir("--trocar: entra a copia do kit, o registro sai e nada fica pendente",
             ler(f"{proj}/spec/_fontes/a.sh") == A4 and r.returncode == 0 and not est
             and "adaptadas" not in json.loads(ler(f"{proj}/spec/_fontes/kit.json")))
    r, _ = rodar("--trocar", "spec/_fontes/nao-existe.sh")
    conferir("--trocar fora do manifesto: erro", r.returncode == 1 and "nao e copia direta" in r.stdout)

    # Grupo parado segura tambem o merge: o harness e o que ele testa andam juntos
    escrever(f"{proj}/spec/_fontes/a.sh", A4 + "local\n")
    rodar("--portada", "spec/_fontes/a.sh")
    A5 = A4.replace("a v4", "a v5")
    escrever(f"{kit}/a.sh", A5)
    escrever(f"{kit}/a.test.sh", "teste de a v5\n")
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v5")
    escrever(f"{proj}/spec/_fontes/a.test.sh", "teste mexido no projeto\n")
    r, est = rodar("--aplicar")
    conferir("grupo parado pela editada: o merge do vizinho nao escreve e diz que espera",
             ler(f"{proj}/spec/_fontes/a.sh") == A4 + "local\n" and est.get("spec/_fontes/a.sh") == "merge"
             and "espera o grupo g1" in r.stdout and r.returncode == 1)
    escrever(f"{proj}/spec/_fontes/a.test.sh", "teste de a v5\n")
    r, est = rodar("--aplicar")
    conferir("resolvida a editada, o merge do grupo anda",
             ler(f"{proj}/spec/_fontes/a.sh") == A5 + "local\n" and r.returncode == 0 and not est)
    # Conflito num merge segura o merge vizinho do mesmo grupo, mesmo vindo depois na ordem
    escrever(f"{proj}/spec/_fontes/a.test.sh", "teste de a v5\nextra local\n")
    rodar("--portada", "spec/_fontes/a.test.sh")
    A6 = A5.replace("a v5", "a v6")  # longe da adaptacao do a.sh: merge limpo
    escrever(f"{kit}/a.sh", A6)
    escrever(f"{kit}/a.test.sh", "teste de a v6\n")  # colado na adaptacao do a.test.sh: conflito
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v6")
    r, est = rodar("--aplicar")
    conferir("conflito num merge segura o outro merge do grupo",
             est.get("spec/_fontes/a.test.sh") == "editada" and "conflito" in r.stdout
             and ler(f"{proj}/spec/_fontes/a.sh") == A5 + "local\n"
             and est.get("spec/_fontes/a.sh") == "merge" and "espera o grupo g1" in r.stdout
             and r.returncode == 1)

    # Kit sujo em peca do manifesto: nao aplica, nao porta, nao troca; sujeira fora do manifesto
    # nao bloqueia, e o diagnostico roda sempre
    escrever(f"{kit}/nota.txt", "rascunho fora do manifesto\n")
    r, _ = rodar("--aplicar")
    conferir("sujeira fora do manifesto nao bloqueia", "kit sujo" not in r.stdout)
    escrever(f"{kit}/a.sh", A6 + "mexida sem commit\n")
    r, _ = rodar("--aplicar")
    conferir("kit sujo: --aplicar recusa e nada muda", r.returncode == 1 and "kit sujo" in r.stdout
             and "a.sh" in r.stdout and ler(f"{proj}/spec/_fontes/a.sh") == A5 + "local\n")
    r, _ = rodar("--portada", "spec/_fontes/a.test.sh")
    conferir("kit sujo: --portada recusa", r.returncode == 1 and "kit sujo" in r.stdout)
    r, _ = rodar()
    conferir("kit sujo: o diagnostico continua rodando", "kit sujo" not in r.stdout)
    git(kit, "add", "-A")
    git(kit, "commit", "-qm", "v7")

    # Peca core nao tem adaptacao local: a mudanca se faz no spec-kit e desce pela atualizacao
    escrever(f"{proj}/.claude/n.sh", "nucleo\nlocal\n")
    r, est = rodar()
    conferir("editada em peca core orienta ao spec-kit, nao ao --portada",
             est.get(".claude/n.sh") == "editada" and "se faz no spec-kit" in r.stdout
             and "--portada .claude/n.sh" not in r.stdout)
    r, _ = rodar("--portada", ".claude/n.sh")
    conferir("--portada em peca core: erro e nada registrado",
             r.returncode == 1 and "peca core" in r.stdout and ".claude/n.sh" not in
             json.loads(ler(f"{proj}/spec/_fontes/kit.json") or "{}").get("adaptadas", {}))
    # Registro antigo, de antes da regra: vira fork, nao mescla e sai com --trocar
    dados = open(f"{proj}/.claude/n.sh", "rb").read()
    b_local = hashlib.sha1(b"blob %d\0" % len(dados) + dados).hexdigest()
    gravado = json.loads(ler(f"{proj}/spec/_fontes/kit.json") or "{}")
    gravado.setdefault("adaptadas", {})[".claude/n.sh"] = {"local": b_local, "kit": "0" * 40}
    escrever(f"{proj}/spec/_fontes/kit.json", json.dumps(gravado))
    r, est = rodar("--aplicar")
    conferir("registro antigo em peca core vira fork, nao mescla e segura a versao",
             est.get(".claude/n.sh") == "fork" and "pertence ao spec-kit" in r.stdout
             and ler(f"{proj}/.claude/n.sh") == "nucleo\nlocal\n" and r.returncode == 1)
    r, est = rodar("--trocar", ".claude/n.sh")
    conferir("--trocar resolve o fork e limpa o registro",
             ler(f"{proj}/.claude/n.sh") == "nucleo\n" and est.get(".claude/n.sh") is None
             and ".claude/n.sh" not in
             json.loads(ler(f"{proj}/spec/_fontes/kit.json") or "{}").get("adaptadas", {}))

    # Respostas do kit.json: runtimes vence a deteccao; atribuicao mexe so no "attribution" do settings
    p2 = os.path.join(tmp, "proj2")
    for d in ("spec/_fontes", ".claude", ".opencode"):
        os.makedirs(os.path.join(p2, d))
    cfg = {"a": 1, "hooks": {"x": ["ç"]}}
    escrever(f"{p2}/.claude/settings.json", json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"]}))

    def rodar2(*args):
        return subprocess.run([sys.executable, os.path.join(kit, "atualizar.py"), *args], cwd=p2, env=env,
                              capture_output=True, text=True)
    r = rodar2()
    conferir("resposta runtimes vence a pasta: .opencode existe, e a peca do opencode fica fora",
             ".opencode/c.js" not in r.stdout and not os.path.exists(f"{p2}/.opencode/c.js"))
    conferir("atribuicao sem resposta nenhuma: pendente no diagnostico, sem escrever",
             "atribuicao pendente" in r.stdout and json.loads(ler(f"{p2}/.claude/settings.json")) == cfg)
    rodar2("--aplicar")
    conferir("atribuicao: settings ganha attribution vazio e guarda o resto",
             json.loads(ler(f"{p2}/.claude/settings.json")) == dict(cfg, attribution={"commit": "", "pr": ""}))
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"], "atribuicao": True}))
    rodar2("--aplicar")
    conferir("resposta antiga atribuicao true nao traz a marca de volta",
             json.loads(ler(f"{p2}/.claude/settings.json")) == dict(cfg, attribution={"commit": "", "pr": ""}))
    # Opcional respondido false: a peca fica fora, e o hook que ainda a chama vira pendencia
    hook = {"hooks": {"PreToolUse": [{"hooks": [{"command": "\"$CLAUDE_PROJECT_DIR/.claude/g.sh\""}]}]}}
    escrever(f"{p2}/.claude/settings.json", json.dumps(hook, indent=2) + "\n")
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"], "opcionais": {"custo": False}}))
    os.remove(f"{p2}/.claude/g.sh")  # projeto sem o modulo: a peca nao pode voltar
    r = rodar2("--aplicar")
    conferir("opcional false: a peca fica fora e o hook que a chama vira pendencia",
             not os.path.exists(f"{p2}/.claude/g.sh") and "hook aponta para peca fora" in r.stdout and r.returncode == 1)
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"]}))
    r = rodar2("--aplicar")
    conferir("opcional sem resposta: a peca entra, e o hook deixa de ser orfao",
             os.path.exists(f"{p2}/.claude/g.sh") and "hook aponta" not in r.stdout)
    proprio = json.dumps(cfg, indent=4) + "\n"
    escrever(f"{p2}/.claude/settings.json", proprio)
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"]}))
    r = rodar2("--aplicar")
    conferir("settings com formato proprio: nao regrava, fica para a mao e pendente",
             ler(f"{p2}/.claude/settings.json") == proprio and "atribuicao a mao" in r.stdout and r.returncode == 1)

    # Hook que o kit liga e o projeto nao: a peca desce pela copia, a fiacao do settings.json nao
    escrever(f"{kit}/claude/settings.json", json.dumps({"hooks": {
        "Stop": [{"hooks": [{"command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/g.sh\""}]}],
        "PreToolUse": [{"hooks": [{"command": "\"$CLAUDE_PROJECT_DIR/.claude/g.sh\""},
                                  {"command": "\"$CLAUDE_PROJECT_DIR/.claude/x.sh\""}]}]}}))
    sem_stop = dict(hook, attribution={"commit": "", "pr": ""})  # g.sh so no PreToolUse
    escrever(f"{p2}/.claude/settings.json", json.dumps(sem_stop, indent=2) + "\n")
    r = rodar2()
    conferir("hook do kit sem fiacao no projeto: pendencia com a peca e o evento",
             "sem fiacao, ligar .claude/g.sh em Stop" in r.stdout and r.returncode == 1)
    conferir("so o evento que falta: o PreToolUse ligado nao aparece", "em PreToolUse" not in r.stdout)
    conferir("comando do kit que nao chama peca do manifesto nao vira pendencia", "x.sh" not in r.stdout)
    ligado = dict(sem_stop, hooks=dict(hook["hooks"], Stop=[{"hooks": [{"command": "python3 .claude/g.sh"}]}]))
    escrever(f"{p2}/.claude/settings.json", json.dumps(ligado, indent=2) + "\n")
    r = rodar2()
    conferir("fiacao em outro formato de comando conta como ligada", "sem fiacao" not in r.stdout and r.returncode == 0)
    escrever(f"{p2}/.claude/settings.json", json.dumps(sem_stop, indent=2) + "\n")
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"], "opcionais": {"custo": False}}))
    conferir("peca fora nao pede fiacao", "sem fiacao" not in rodar2().stdout)
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"]}))
    # O --aplicar liga a fiacao quando o resto fica byte a byte; no formato proprio, o trecho a colar
    escrever(f"{p2}/.claude/settings.json", json.dumps(sem_stop, indent=2) + "\n")
    r = rodar2("--aplicar")
    stop = [{"hooks": [{"command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/g.sh\""}]}]
    conferir("aplicar: a fiacao entra com o comando do kit, e o resto fica",
             "fiacao ligada, .claude/g.sh em Stop" in r.stdout and "sem fiacao" not in r.stdout
             and json.loads(ler(f"{p2}/.claude/settings.json")) == dict(sem_stop, hooks=dict(sem_stop["hooks"], Stop=stop)))
    conferir("aplicar: com a fiacao ligada, nada fica pendente", rodar2().returncode == 0)
    proprio = json.dumps(sem_stop, indent=4) + "\n"
    escrever(f"{p2}/.claude/settings.json", proprio)
    r = rodar2("--aplicar")
    conferir("formato proprio: a fiacao fica para a mao, com o trecho exato a colar",
             ler(f"{p2}/.claude/settings.json") == proprio and r.returncode == 1
             and 'colar em hooks.Stop: {"command": "python3 \\"$CLAUDE_PROJECT_DIR/.claude/g.sh\\""}' in r.stdout)
    conferir("formato proprio: a pendencia da fiacao nao segura a versao", "versao gravada" in r.stdout)
    # Trava: o kit poe o onFailure block, e sem ele a trava que falha libera a chamada
    escrever(f"{kit}/claude/settings.json", json.dumps({"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
        {"command": "\"$CLAUDE_PROJECT_DIR/.claude/g.sh\"", "onFailure": "block"}]}]}}))
    escrever(f"{p2}/.claude/settings.json", json.dumps(sem_stop, indent=2) + "\n")
    r = rodar2()
    conferir("trava sem onFailure block: pendencia no diagnostico, sem escrever",
             "trava sem a forma que barra, .claude/g.sh em PreToolUse" in r.stdout and r.returncode == 1
             and json.loads(ler(f"{p2}/.claude/settings.json")) == sem_stop)
    r = rodar2("--aplicar")
    barra = json.loads(json.dumps(sem_stop))
    barra["hooks"]["PreToolUse"][0]["hooks"][0]["onFailure"] = "block"
    conferir("aplicar: a trava ganha o onFailure block, e o resto fica",
             "trava com a forma que barra, .claude/g.sh em PreToolUse" in r.stdout
             and json.loads(ler(f"{p2}/.claude/settings.json")) == barra and rodar2().returncode == 0)
    escrever(f"{p2}/.claude/settings.json", json.dumps(sem_stop, indent=4) + "\n")
    conferir("formato proprio: a trava fica para a mao, com o campo a colar",
             'no hook de .claude/g.sh em hooks.PreToolUse: "onFailure": "block"' in rodar2("--aplicar").stdout)
    os.remove(f"{kit}/claude/settings.json")

    # opencode 2.x na maquina: o plugin do kit e da API da 1.x e sumiria sem erro
    fb = os.path.join(tmp, "bin")
    escrever(f"{fb}/opencode", "#!/bin/sh\necho 2.3.0\n", exe=True)
    env_bin = {**env, "PATH": fb + os.pathsep + env["PATH"]}
    rodar3 = lambda: subprocess.run([sys.executable, os.path.join(kit, "atualizar.py")], cwd=p2, env=env_bin,
                                    capture_output=True, text=True)
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude", "opencode"]}))
    r = rodar3()
    conferir("opencode 2.x onde o opencode vale: pendencia", "ambiente  opencode 2.3.0" in r.stdout and r.returncode == 1)
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude"]}))
    conferir("opencode 2.x onde o opencode nao vale: calado", "ambiente" not in rodar3().stdout)
    escrever(f"{fb}/opencode", "#!/bin/sh\necho 1.19.5\n", exe=True)
    escrever(f"{p2}/spec/_fontes/kit.json", json.dumps({"runtimes": ["claude", "opencode"]}))
    conferir("opencode 1.x: calado", "ambiente" not in rodar3().stdout)

    # Ajuste que nao e copia nao segura a versao: um settings de formato proprio avisava e prendia a
    # versao para sempre, com o aviso-kit dizendo "versao desconhecida" num projeto em dia
    p3 = os.path.join(tmp, "proj3")
    for d in ("spec/_fontes", ".claude"):
        os.makedirs(os.path.join(p3, d))
    escrever(f"{p3}/.claude/settings.json", json.dumps({"a": 1}, indent=4) + "\n")
    r3 = subprocess.run([sys.executable, os.path.join(kit, "atualizar.py"), "--aplicar"], cwd=p3, env=env,
                        capture_output=True, text=True)
    conferir("ajuste de atribuicao nao segura a versao: copias em dia gravam, e ainda sai 1",
             r3.returncode == 1 and "atribuicao a mao" in r3.stdout and "versao gravada" in r3.stdout
             and json.loads(ler(f"{p3}/spec/_fontes/kit.json") or "{}").get("versao"))

# O manifesto real: toda origem existe e esta no git do kit, destino nao se repete, sinal conhecido
with open(os.path.join(AQUI, "maquina.json")) as f:
    reais = json.load(f)["pecas"]
versionados = set(subprocess.run(["git", "-C", AQUI, "ls-files"], capture_output=True, text=True).stdout.split())
sem_origem = [p["origem"] for p in reais
              if p["origem"] not in versionados and not any(v.startswith(p["origem"] + "/") for v in versionados)]
conferir("manifesto: toda origem versionada no kit" + (f" (faltam {sem_origem})" if sem_origem else ""), not sem_origem)
destinos = [p["destino"] for p in reais]
conferir("manifesto: destino unico", len(destinos) == len(set(destinos)))
conferir("manifesto: sinal conhecido", all(p["sinal"] in ("claude", "opencode", "spec", "hooks") for p in reais))
conferir("manifesto: opcional conhecido, e a trava de comando destrutivo nunca e opcional",
         all(p.get("opcional") in (None, "custo", "release") for p in reais)
         and all(not p.get("opcional") for p in reais if p["grupo"] == "safety-net"))
conferir("manifesto: trava, validador e receita sao core",
         all(p.get("core") for p in reais
             if p["grupo"] in ("safety-net", "verificadores", "trava-pleno", "hooks/commit-msg")
             or p["origem"] in ("spec/SKILL.md", "spec/consumo/SKILL.md")))
pin = json.load(open(os.path.join(AQUI, "opencode", "package.json")))["dependencies"]["@opencode-ai/plugin"]
conferir("opencode: o plugin fica numa versao exata da linha 1.x", re.fullmatch(r"1\.\d+\.\d+", pin) is not None)
roteiros = "".join(open(os.path.join(AQUI, d)).read() for d in ("ATUALIZAR.md", "COMO-REPLICAR.md"))
duplicadas = [p["origem"] for p in reais if f'cp "$K/{p["origem"]}"' in roteiros or f'"$K/{p["origem"]}|' in roteiros]
conferir("lista unica: nenhum roteiro copia a mao uma peca do manifesto" + (f" ({duplicadas})" if duplicadas else ""),
         not duplicadas)

# A busca do kit: a mesma linha em todo bloco dos roteiros e das skills, e ela funciona. O kit se acha
# por SPEC_KIT ou subindo a partir do projeto ate a pasta com spec-kit/ (ou .spec-kit/) dentro.
BUSCA = ('K=${SPEC_KIT:-$(d=$PWD; while [ "$d" != / ]; do d=$(dirname "$d"); for n in spec-kit .spec-kit; do '
         '[ -f "$d/$n/COMO-REPLICAR.md" ] && echo "$d/$n" && exit; done; done)}')
blocos_k = {d: [l.strip() for l in open(os.path.join(AQUI, d), encoding="utf-8") if l.strip().startswith("K=")]
            for d in ("ATUALIZAR.md", "COMO-REPLICAR.md", "skills/ambiente-ia/SKILL.md", "spec/consumo/SKILL.md")}
conferir("busca do kit: todo bloco K= dos roteiros e das skills e a mesma linha",
         all(blocos_k.values()) and all(l == BUSCA for ls in blocos_k.values() for l in ls))
with tempfile.TemporaryDirectory() as tb:
    fundo = os.path.join(tb, "projetos", "cliente", "app")
    os.makedirs(fundo)

    def achar(**env):
        e = {k: v for k, v in os.environ.items() if k not in ("SPEC_KIT", "PWD")}
        e.update(env)
        return subprocess.run(["sh", "-c", BUSCA + '; printf %s "$K"'], cwd=fundo, env=e, capture_output=True,
                              text=True).stdout
    conferir("busca do kit: sem kit, K fica vazio", achar() == "")
    for nome in ("spec-kit", ".spec-kit"):
        kit_b = os.path.join(tb, "projetos", nome)
        os.makedirs(kit_b)
        open(os.path.join(kit_b, "COMO-REPLICAR.md"), "w").close()
        conferir(f"busca do kit: acha {nome}/ subindo de um projeto em subpasta",
                 os.path.realpath(achar() or "/nada") == os.path.realpath(kit_b))
        shutil.rmtree(kit_b)
    conferir("busca do kit: SPEC_KIT vence a convencao", achar(SPEC_KIT="/outro/kit") == "/outro/kit")

# O kit em dia antes do roteiro: a mesma linha nos dois roteiros; clone limpo e atras avanca, e mudanca
# local no kit segura o pull, porque copia suja nao bate com versao nenhuma.
INICIO_PULL = 'if [ -z "$(git -C "$K" status'
pulls = [l.strip() for d in ("ATUALIZAR.md", "COMO-REPLICAR.md")
         for l in open(os.path.join(AQUI, d), encoding="utf-8") if l.strip().startswith(INICIO_PULL)]
conferir("kit em dia: os dois roteiros trazem o kit com a mesma linha", len(pulls) == 2 and pulls[0] == pulls[1])
with tempfile.TemporaryDirectory() as tp:
    orig, clone_p = os.path.join(tp, "origem"), os.path.join(tp, "clone")

    def g(cwd, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd, check=True,
                       capture_output=True)
    os.makedirs(orig)
    g(orig, "init", "-q")
    g(orig, "commit", "-q", "--allow-empty", "-m", "a")
    subprocess.run(["git", "clone", "-q", orig, clone_p], check=True, capture_output=True)
    g(orig, "commit", "-q", "--allow-empty", "-m", "b")

    def puxar():
        return subprocess.run(["sh", "-c", 'K="$1"; ' + pulls[0], "sh", clone_p], capture_output=True,
                              text=True).stdout

    def topo(r):
        return subprocess.run(["git", "-C", r, "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    puxar()
    conferir("kit em dia: clone limpo e atras avanca", topo(clone_p) == topo(orig))
    g(orig, "commit", "-q", "--allow-empty", "-m", "c")
    with open(os.path.join(clone_p, "x"), "w") as fx:
        fx.write("x")
    g(clone_p, "add", "x")
    saida = puxar()
    conferir("kit em dia: com mudanca local no kit, nao puxa e diz por que",
             topo(clone_p) != topo(orig) and "mudança local" in saida)

# Experimento de atualizacao (criterio de aceite da F2): um projeto com as copias diretas da ultima
# tag e conteudo calibrado, atualizado pelo kit atual, com a camada dentro e fora do git e com um e
# dois runtimes. Conteudo nunca muda, a editada fica e aparece, e o resto fica igual ao kit.
def versao(t):
    return tuple(int(x) for x in t[1:].split("."))


# O experimento roda contra um clone do kit em HEAD: o atualizar.py recusa kit sujo em peca do
# manifesto, e o harness nao pode depender de a working tree de quem desenvolve estar limpa. O
# atualizar.py, o maquina.json e o claude/settings.json (a fiacao que ele confere) atuais entram no
# clone, porque sao o que se testa; nenhum deles e peca do manifesto, entao o clone segue limpo.
exp_tmp = tempfile.mkdtemp()
KITEXP = os.path.join(exp_tmp, "kit")
subprocess.run(["git", "clone", "-q", AQUI, KITEXP], check=True, capture_output=True)
for atual in ("atualizar.py", "maquina.json", "claude/settings.json"):
    shutil.copy(os.path.join(AQUI, atual), os.path.join(KITEXP, atual))

tags = sorted((t for t in subprocess.run(["git", "-C", KITEXP, "tag", "--merged", "HEAD", "v*.*.*"],
                                         capture_output=True, text=True).stdout.split()), key=versao)
na_head = subprocess.run(["git", "-C", KITEXP, "tag", "--points-at", "HEAD"], capture_output=True, text=True).stdout.split()
anterior = (tags[-2] if len(tags) > 1 else None) if tags and tags[-1] in na_head else (tags[-1] if tags else None)
conferir("experimento: ha tag anterior (no CI, o checkout precisa de fetch-depth 0)", anterior is not None)


def da_tag(origem):
    """Os arquivos da origem na tag anterior: (caminho relativo a origem, conteudo, executavel)."""
    r = subprocess.run(["git", "-C", KITEXP, "ls-tree", "-r", anterior, "--", origem], capture_output=True, text=True)
    for linha in r.stdout.splitlines():
        meta, caminho = linha.split("\t", 1)
        modo, _, obj = meta.split()
        dados = subprocess.run(["git", "-C", KITEXP, "cat-file", "blob", obj], capture_output=True).stdout
        yield os.path.relpath(caminho, origem) if caminho != origem else "", dados, modo == "100755"


def fiacao(cfg):
    """Pares (evento, comando) dos hooks de um settings.json."""
    return {(ev, h["command"]) for ev, regras in cfg.get("hooks", {}).items() for r in regras for h in r["hooks"]}


def travas(cfg):
    """Os pares de fiacao com o onFailure block: a trava que barra quando falha."""
    return {(ev, h["command"]) for ev, regras in cfg.get("hooks", {}).items() for r in regras for h in r["hooks"]
            if h.get("onFailure") == "block"}


# O projeto traz a fiacao da versao anterior, como o settings.json portado na instalacao dela: o
# --aplicar liga o hook que o kit ligou depois, e so ele, e poe nas travas o onFailure block.
HOOKS_ANT = json.loads(next((d for _, d, _ in da_tag("claude/settings.json")), b"{}")).get("hooks", {})
HOOKS_KIT = json.loads(ler(os.path.join(KITEXP, "claude/settings.json"))).get("hooks", {})
NOVOS = fiacao({"hooks": HOOKS_KIT}) - fiacao({"hooks": HOOKS_ANT})
SETTINGS = {"x": 1, "hooks": HOOKS_ANT}
CONTEUDO = {"spec/produto.md": "# Produto calibrado\n", "CLAUDE.md": "# Projeto\n",
            ".claude/settings.json": json.dumps(SETTINGS, indent=2, ensure_ascii=False) + "\n",
            "spec/_fontes/kit.json": '{"rastreador": "nenhum"}\n'}
EDITADA = ".claude/skills/spec/SKILL.md"
for no_git in (True, False):
    for dois in (False, True):
        cenario = f"camada {'no git' if no_git else 'fora do git'}, {'dois runtimes' if dois else 'so Claude Code'}"
        if anterior is None:
            break
        with tempfile.TemporaryDirectory() as tmp:
            proj, home = os.path.join(tmp, "proj"), os.path.join(tmp, "home")
            for d in ("spec/_fontes/hooks", ".claude") + ((".opencode",) if dois else ()):
                os.makedirs(os.path.join(proj, d))
            for p in reais:
                if p["destino"].startswith("$MEM/") or (p["sinal"] == "opencode" and not dois):
                    continue
                for rel, dados, exe in da_tag(p["origem"]):
                    destino = os.path.join(proj, p["destino"], rel) if rel else os.path.join(proj, p["destino"])
                    os.makedirs(os.path.dirname(destino), exist_ok=True)
                    with open(destino, "wb") as f:
                        f.write(dados)
                    os.chmod(destino, 0o755 if exe else 0o644)
            for c, texto in CONTEUDO.items():
                escrever(os.path.join(proj, c), texto)
            escrever(os.path.join(proj, EDITADA), ler(os.path.join(KITEXP, "spec/SKILL.md")) + "convencao do projeto\n")
            editada = ler(os.path.join(proj, EDITADA))
            git(tmp, "init", "-q", proj)
            if not no_git:
                escrever(os.path.join(proj, ".gitignore"), ".claude/\n.opencode/\nspec/\nCLAUDE.md\n")
            git(proj, "add", "-A")
            git(proj, "commit", "-qm", "projeto na versao anterior")
            env_exp = {**os.environ, "HOME": home}
            cmd = [sys.executable, os.path.join(KITEXP, "atualizar.py"), "--aplicar"]
            r = subprocess.run(cmd, cwd=proj, env=env_exp, capture_output=True, text=True)
            em_dia = all(ler(os.path.join(proj, p["destino"])) == ler(os.path.join(KITEXP, p["origem"]))
                         for p in reais if os.path.isfile(os.path.join(KITEXP, p["origem"]))
                         and not p["destino"].startswith("$MEM/") and p["destino"] != EDITADA
                         and (dois or p["sinal"] != "opencode"))
            aplicadas = int((re.search(r"aplicado: (\d+)", r.stdout) or [0, 0])[1])
            conferir(f"{cenario}: o resto da maquina fica igual ao kit ({aplicadas} pecas trocadas)",
                     em_dia and aplicadas > 0)
            final = json.loads(ler(os.path.join(proj, ".claude/settings.json")))
            conferir(f"{cenario}: o conteudo calibrado nao muda, e o settings.json ganha so o attribution vazio e os hooks do kit",
                     all(ler(os.path.join(proj, c)) == t for c, t in CONTEUDO.items()
                         if c not in ("spec/_fontes/kit.json", ".claude/settings.json"))
                     and {k: v for k, v in final.items() if k != "hooks"} == {"x": 1, "attribution": {"commit": "", "pr": ""}}
                     and fiacao(final) == fiacao({"hooks": HOOKS_KIT}) and travas(final) == travas({"hooks": HOOKS_KIT}))
            conferir(f"{cenario}: hook que o kit ligou depois da versao anterior entra ligado, e so ele",
                     all(f"fiacao ligada, {cmd.split('$CLAUDE_PROJECT_DIR/')[1].split(chr(34))[0]} em {ev}" in r.stdout
                         for ev, cmd in NOVOS) and r.stdout.count("fiacao ligada") == len(NOVOS)
                     and "sem fiacao" not in r.stdout)
            conferir(f"{cenario}: a editada fica e aparece, e a versao nao e gravada",
                     ler(os.path.join(proj, EDITADA)) == editada and r.returncode == 1 and f"editada   {EDITADA}" in r.stdout
                     and ler(os.path.join(proj, "spec/_fontes/kit.json")) == CONTEUDO["spec/_fontes/kit.json"])
            conferir(f"{cenario}: runtime ausente nao ganha peca", dois or not os.path.exists(os.path.join(proj, ".opencode")))
            escrever(os.path.join(proj, EDITADA), ler(os.path.join(KITEXP, "spec/SKILL.md")))
            r = subprocess.run(cmd, cwd=proj, env=env_exp, capture_output=True, text=True)
            gravado = json.loads(ler(os.path.join(proj, "spec/_fontes/kit.json")) or "{}")
            conferir(f"{cenario}: resolvida a editada, fica em dia sem portar o settings.json e grava a versao sem perder as respostas",
                     r.returncode == 0 and gravado.get("versao", "").startswith("v") and gravado.get("rastreador") == "nenhum")

shutil.rmtree(exp_tmp, ignore_errors=True)
print(f"atualizar: {len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
