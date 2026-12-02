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
rede = {
    "nos": [{"i": i, "n": q4["nos"][i]["n"], "g": q4["nos"][i]["g"], "x": q4["nos"][i]["x"],
             "y": q4["nos"][i]["y"], "k": len(q4["nos"][i]["c"])} for i in nos if i in com_aresta],
    "arestas": arestas,
    "grupos": {p: {"cor": grupos[p]["cor"], "forma": grupos[p]["forma"], "nome": grupos[p]["nome"]}
               for p in sorted(ICMC)},
}

# ---------- números gerais ----------
kpis = [
    (len(pd.read_csv(DADOS / "disciplinas.csv", usecols=["sigla"])), "disciplinas"),
    (len(pd.read_csv(DADOS / "requisitos.csv", usecols=["requisito"])), "relações de requisito"),
    (len(pd.read_csv(DADOS / "oferecimentos.csv", usecols=["sigla"])), "turmas em 2026/2"),
    (len(pd.read_csv(DADOS / "docentes.csv", usecols=["docente_id"])), "docentes"),
]

DADOS_INICIO = {"q1": top_q1, "q2": {"horas": horas, "dias": dias, "alunos": alunos},
                "q3": q3, "q4": rede}

MODELO = (RAIZ / "scripts" / "inicio_modelo.html").read_text(encoding="utf-8")
html = (MODELO
        .replace("__KPIS__", "\n".join(
            f'    <div class="kpi"><b>{v:,}</b><span>{t}</span></div>'.replace(",", ".") for v, t in kpis))
        .replace("__DADOS__", json.dumps(DADOS_INICIO, ensure_ascii=False)))
(RAIZ / "index.html").write_text(html, encoding="utf-8")
print("gravado: index.html")
print("Q1 top 5:", [(r["s"], r["curso"], r["adiadas"]) for r in top_q1])
print("Q4 (ICMC sem isolados):", len(rede["nos"]), "docentes,", len(arestas), "ligações")
