"""Gera o index.html (página inicial do site) como um painel geral do projeto.

Cada cartão resume uma visualização com um gráfico pequeno e leva à página dela
ao clicar. Os números vêm dos dados embutidos nas próprias páginas de vis/ (para
bater com o que cada visualização mostra) e das tabelas de dados/processado.

Uso, a partir da raiz do repositório, depois de publicar as visualizações:
    python scripts/gerar_inicio.py
"""
import json
import re
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "dados" / "processado"
SIGLA_CURSO = {"55041-0": "BCC", "55090-0": "Ciência de Dados", "55051-4": "Sistemas de Informação",
               "97001-0": "Eng. de Computação", "55071-4": "Estatística e C. de Dados",
               "55030-200": "Matemática (bach.)", "55060-0": "Mat. Aplicada e Comp. Científica",
               "55030-300": "Matemática (lic.)"}


def dados_da_pagina(nome):
    """Lê o objeto D que o notebook embutiu na página vis/<nome>.html."""
    html = (RAIZ / "vis" / f"{nome}.html").read_text(encoding="utf-8")
    return json.loads(re.search(r"const D = (\{.*?\});\r?\nconst root", html, re.S).group(1))


# ---------- Q1: as 5 reprovações que mais adiam disciplinas (oferta anual, reprovação forte) ----------
q1 = dados_da_pagina("q1")
linhas = []
for k in q1["ordem"]:
    c = q1["cursos"][k]
    for r in c["cen"]["anual|forte"]["impacto"]:
        linhas.append({"s": r["s"], "nome": c["nomes"][r["s"]], "sem": c["sem"][r["s"]],
                       "curso": SIGLA_CURSO.get(k, c["nome"]), "adiadas": r["e"], "formatura": r["a"]})
top_q1 = sorted(linhas, key=lambda r: (-r["adiadas"], -r["formatura"], r["s"]))[:5]

# ---------- Q2: alunos em aula a cada hora da semana (todas as turmas de 2026/2) ----------
q2 = dados_da_pagina("q2")
horas, dias = q2["horas"], q2["dias"]
alunos = [[0] * len(horas) for _ in dias]
for a in q2["geral"]["aulas"]:
    for h in a["f"]:
        alunos[a["d"]][horas.index(h)] += a["mt"]

# ---------- Q3: obrigatórias e optativas na grade de cada curso ----------
grade = pd.read_csv(DADOS / "grade_curricular.csv", dtype={"sigla": str})
grade = grade.drop_duplicates(["codcur", "codhab", "sigla"])
grade["chave"] = grade["codcur"].astype(str) + "-" + grade["codhab"].astype(str)
grade = grade[grade["chave"].isin(SIGLA_CURSO)]
cont = (grade.assign(tipo=grade["tipo_vinculo"].map(lambda t: "ob" if t == "obrigatoria" else "op"))
        .groupby(["chave", "tipo"]).size().unstack(fill_value=0))
cont = cont.assign(total=cont.sum(axis=1)).sort_values("total")
q3 = {"cursos": [SIGLA_CURSO[k] for k in cont.index], "ob": cont["ob"].tolist(), "op": cont["op"].tolist()}

# ---------- Q4: rede só dos docentes do ICMC, sem os isolados ----------
q4 = dados_da_pagina("q4")
ICMC = {"SCC", "SSC", "SME", "SMA"}
nos = [i for i, n in enumerate(q4["nos"]) if n["g"] in ICMC]
conj = set(nos)
arestas = [[a, b, len(ss)] for a, b, ss in q4["arestas"] if a in conj and b in conj]
com_aresta = {a for a, b, _ in arestas} | {b for a, b, _ in arestas}
grupos = {g["p"]: g for g in q4["grupos"]}
# No painel, o recorte do ICMC é girado para ficar mais largo que alto (o mosaico é
# largo); a visualização completa mantém a orientação original.
import numpy as np
ids_rede = [i for i in nos if i in com_aresta]
XY = np.array([[q4["nos"][i]["x"], q4["nos"][i]["y"]] for i in ids_rede], float)
XY -= XY.mean(0)
_, _, Vt = np.linalg.svd(XY, full_matrices=False)
XY = XY @ Vt.T
rede = {
    "nos": [{"i": i, "n": q4["nos"][i]["n"], "g": q4["nos"][i]["g"], "x": round(float(x), 1),
             "y": round(float(y), 1), "k": len(q4["nos"][i]["c"])} for i, (x, y) in zip(ids_rede, XY)],
    "arestas": arestas,
    "grupos": {p: {"cor": grupos[p]["cor"], "forma": grupos[p]["forma"], "nome": grupos[p]["nome"]}
               for p in sorted(ICMC)},
}

# ---------- Q5: matriz curso × curso (limiar padrão), com a mesma conta e ordem da página ----------
q5 = dados_da_pagina("q5")
idx = {d["s"]: n for n, d in enumerate(q5["disc"])}
viz = [[] for _ in q5["disc"]]
for a, b, s in q5["pares"]:
    if s >= q5["limiar"]:
        viz[a].append(b)
        viz[b].append(a)


def compartilha(A, B):
    """Obrigatórias de A que existem em B: pela mesma sigla e pela sigla ou conteúdo equivalente."""
    tb = set(q5["cursos"][B]["todas"])
    ob = [s for s in q5["cursos"][A]["ob"] if s in idx]
    sig = sum(s in tb for s in ob)
    con = sum(s in tb or any(q5["disc"][e]["s"] in tb for e in viz[idx[s]]) for s in ob)
    return len(ob), sig, con


def em_comum(A, B):
    (na, _, ca), (nb, _, cb) = compartilha(A, B), compartilha(B, A)
    return (ca + cb) / (na + nb) if na + nb else 0


resto, ordem = q5["ordem"][1:], q5["ordem"][:1]
while resto:   # cada curso ao lado do mais parecido com o anterior, como na página
    resto.sort(key=lambda k: -em_comum(ordem[-1], k))
    ordem.append(resto.pop(0))
matriz = {"cursos": [q5["cursos"][k]["curto"] for k in ordem],
          "nomes": [q5["cursos"][k]["nome"] for k in ordem],
          "celulas": [[None if A == B else compartilha(A, B) for B in ordem] for A in ordem]}

# ---------- números gerais ----------
kpis = [
    (len(pd.read_csv(DADOS / "disciplinas.csv", usecols=["sigla"])), "disciplinas"),
    (len(pd.read_csv(DADOS / "requisitos.csv", usecols=["requisito"])), "relações de requisito"),
    (len(pd.read_csv(DADOS / "oferecimentos.csv", usecols=["sigla"])), "turmas em 2026/2"),
    (len(pd.read_csv(DADOS / "docentes.csv", usecols=["docente_id"])), "docentes"),
]

DADOS_INICIO = {"q1": top_q1, "q2": {"horas": horas, "dias": dias, "alunos": alunos},
                "q3": q3, "q4": rede, "q5": matriz}

MODELO = (RAIZ / "scripts" / "inicio_modelo.html").read_text(encoding="utf-8")
html = (MODELO
        .replace("__KPIS__", "\n".join(
            f'    <div class="kpi"><b>{v:,}</b><span>{t}</span></div>'.replace(",", ".") for v, t in kpis))
        .replace("__DADOS__", json.dumps(DADOS_INICIO, ensure_ascii=False)))
(RAIZ / "index.html").write_text(html, encoding="utf-8")
print("gravado: index.html")
print("Q1 top 5:", [(r["s"], r["curso"], r["adiadas"]) for r in top_q1])
print("Q4 (ICMC sem isolados):", len(rede["nos"]), "docentes,", len(arestas), "ligações")
print("Q5 ordem:", matriz["cursos"])
