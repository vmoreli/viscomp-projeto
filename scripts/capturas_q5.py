"""Salva as figuras estáticas da Q5 em figuras/ (precisa do playwright e do
Chromium: pip install playwright; python -m playwright install chromium).

Uso, a partir da raiz do repositório: python scripts/capturas_q5.py .
Sem internet, aponte PLOTLY_JS para uma cópia local do plotly.min.js 2.35.2.
"""
import json
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

raiz = Path(sys.argv[1]).resolve()
url = (raiz / "vis" / "q5.html").as_uri()
saida = raiz / "figuras"

# temas da região de matemática no mapa (funções, álgebra linear, geometria,
# probabilidade e ensino), pelos rótulos do k-médias
TEMAS_MAT = ["funcoes", "lineares", "geometria", "modelos", "educacao"]

# clica numa célula da matriz (linha A, coluna B), pelos rótulos curtos
JS_CELULA = """([A, B]) => {
  const fig = document.querySelector('.matriz'), tr = fig.data[0];
  const r = tr.y.indexOf(A), c = tr.x.indexOf(B);
  fig.emit('plotly_click', {points: [{pointIndex: [r, c], z: tr.z[r][c]}]});
  return [r, c];
}"""

# seleciona no mapa os pontos dos temas dados, como uma seleção em laço
JS_SELECAO = """(temas) => {
  const fig = document.querySelector('.projecao');
  const D = JSON.parse(temas);
  const pts = [], sel = {};
  fig.data.forEach((tr, c) => {
    if (c < 3) return;
    sel[c] = [];
    tr.x.forEach((x, i) => {
      if (D[x.toFixed(2) + ',' + tr.y[i].toFixed(2)]) { pts.push({curveNumber: c, pointNumber: i}); sel[c].push(i); }
    });
  });
  fig.emit('plotly_selected', {points: pts});
  Object.entries(sel).forEach(([c, s]) => Plotly.restyle(fig, {selectedpoints: [s]}, [Number(c)]));
  return pts.length;
}"""

with sync_playwright() as p:
    nav = p.chromium.launch()
    pag = nav.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=2)
    if os.environ.get("PLOTLY_JS"):
        pag.route("**/plotly.min.js", lambda r: r.fulfill(path=os.environ["PLOTLY_JS"],
                                                          content_type="application/javascript"))
    pag.goto(url, wait_until="networkidle")
    if not pag.evaluate("typeof Plotly !== 'undefined'"):
        print("ERRO: plotly.js não carregou do CDN")
        sys.exit(2)
    pag.add_style_tag(content=".menu-vis { position: static !important; }")
    pag.wait_for_timeout(800)

    # dados embutidos na página: posição e tema de cada disciplina
    html = (raiz / "vis" / "q5.html").read_text(encoding="utf-8")
    i = html.find("const D = ") + len("const D = ")
    D, _ = json.JSONDecoder().raw_decode(html[i:])
    temas = [k for k, t in enumerate(D["temas"]) if t["rot"].split(" · ")[0] in TEMAS_MAT]
    chaves = {f"{d['x']:.2f},{d['y']:.2f}": 1 for d in D["disc"] if d["t"] in temas}

    alvo = pag.locator("div.paineis").first

    # 1. célula BSI -> BCC: obrigatórias de BSI no mapa, ligadas às equivalentes de BCC
    print("célula", pag.evaluate(JS_CELULA, ["BSI", "BCC"]))
    pag.mouse.move(0, 0)
    pag.wait_for_timeout(800)
    print("q5_bsi_bcc.png |", pag.text_content(".resumo"))
    alvo.screenshot(path=str(saida / "q5_bsi_bcc.png"))

    # 2. seleção da região de matemática: a matriz conta só essas obrigatórias
    pag.click(".limpar")
    pag.wait_for_timeout(600)
    print("pontos selecionados", pag.evaluate(JS_SELECAO, json.dumps(chaves)))
    pag.mouse.move(0, 0)
    pag.wait_for_timeout(800)
    print("q5_selecao_matematica.png |", pag.text_content(".tmat"))
    alvo.screenshot(path=str(saida / "q5_selecao_matematica.png"))
    nav.close()
