"""Gera a página de uma visualização para o site (GitHub Pages).

Pega o HTML que o notebook grava (ex.: notebooks/q1_interativo.html), coloca-o
numa página completa com o menu de navegação (menu.js) e salva em vis/<id>.html.

Uso, a partir da raiz do repositório:
    python scripts/publicar_vis.py notebooks/q1_interativo.html q1 "Grade do ICMC como rede: Q1"

Também aceita uma página já publicada como origem, para aplicar de novo o modelo
sem rodar o notebook:
    python scripts/publicar_vis.py vis/q1.html q1 "Grade do ICMC como rede: Q1"

Depois, se a visualização for nova, adicione um item em VISUALIZACOES no menu.js.

O modelo faz a página caber na tela, sem barra de rolagem: título, filtros e
instruções vão para uma faixa no alto, e os gráficos (.paineis) ocupam o resto
da altura. Para isso, ele ajusta o Plotly para usar o tamanho do contêiner em vez
da altura fixa que o notebook usa (no Colab, a altura fixa continua valendo).
"""
import re
import sys
from pathlib import Path

ESTILO = """
  html, body { height: 100%; }
  body { margin: 0; background: #fcfcfb; display: flex; flex-direction: column; }
  main { flex: 1 1 auto; min-height: 0; box-sizing: border-box; padding: 8px 14px 10px; display: flex; }
  main > .app { flex: 1 1 auto; min-width: 0; display: flex; flex-direction: column; gap: 10px; padding: 0 !important; }
  .app input[type=checkbox], .app input[type=radio], .app input[type=range] { accent-color: #1094AB; }

  /* faixa de cima: título à esquerda, filtros e instruções ao lado */
  .app > .topo { flex: none; display: flex; flex-wrap: wrap; align-items: stretch; gap: 8px 12px; }
  .app > .topo > * { margin: 0 !important; }
  .topo > .cabeca { flex: 0 1 290px; min-width: 230px; }
  .topo h2.titulo { font-size: 18px !important; line-height: 1.2; margin: 0 0 3px !important; }
  .topo p.lead, .topo p.sub { font-size: 12.5px !important; line-height: 1.35; margin: 0 !important; }
  .topo > .filtros { flex: 1 1 520px; display: flex; flex-wrap: wrap; align-items: center; align-content: center;
                     gap: 3px 22px; padding: 6px 12px !important; }
  .topo > .filtros > .ftit { flex-basis: 100%; margin: 0 !important; }
  .topo .ctl { margin: 0 !important; font-size: 13px !important; gap: 4px 10px !important; }
  .topo .rot { width: auto !important; font-size: 12px; font-weight: 600; color: #52514e !important; }
  .topo .ctl .muda { font-size: 11px; }
  .topo > .filtros > .resumo, .topo > .filtros > .faltam { flex-basis: 100%; margin: 0 !important; padding-top: 4px !important; }
  .topo > .uso { flex: 0 1 240px; font-size: 11.5px !important; line-height: 1.35; padding: 6px 10px !important; }
  .topo > .ctl { align-self: center; }
  .topo > .legenda { flex: 1 1 100%; display: flex; flex-wrap: wrap; align-items: center; gap: 2px 22px;
                     padding: 4px 10px !important; }
  .topo > .legenda > * { margin: 0 !important; }
  .topo > .legenda b { width: auto !important; margin-right: 6px; }

  /* gráficos: o resto da tela */
  .app > .paineis { flex: 1 1 0; min-width: 0; min-height: 0; display: flex !important; flex-wrap: nowrap !important;
                    align-items: stretch !important; gap: 14px; margin: 0 !important; }
  .app .p1, .app .p2, .app .lado { display: flex !important; flex-direction: column; min-height: 0 !important;
    max-height: none !important; overflow: hidden; }
  .app .lado[hidden] { display: none !important; }
  .app .p1 > h4, .app .p2 > h4 { margin-top: 0 !important; }
  .app .v1, .app .v2, .app .fig, .app .projecao, .app .matriz { flex: 1 1 0 !important; min-height: 0 !important;
    min-width: 0; height: auto !important; }
  .app .detalhe, .app .lista { min-height: 0 !important; overflow-y: auto !important; }
  .app .p2 > .detalhe, .app .p2 > .lista, .app .lado > .detalhe { flex: 1 1 0 !important; max-height: none !important; }
  .app .p1 > .detalhe { flex: 0 1 auto !important; max-height: 40% !important; }
  /* listas longas rolam com a roda do mouse (sem barra); o degradê embaixo indica que há mais */
  .app .p2 > .lista { -webkit-mask-image: linear-gradient(to bottom, #000 calc(100% - 36px), transparent);
                      mask-image: linear-gradient(to bottom, #000 calc(100% - 36px), transparent); padding-bottom: 24px !important; }
"""

# Antes do plotly.js: junta título, filtros e instruções numa faixa no alto; os
# .paineis ficam com o resto da tela.
JS_LAYOUT = """<script data-publicar="layout">
(function () {
  const raiz = document.querySelector("main > div[id]");
  const paineis = raiz && raiz.querySelector(":scope > .paineis");
  if (!paineis) return;
  raiz.classList.add("app");
  const topo = document.createElement("header");
  topo.className = "topo";
  const cabeca = document.createElement("div");
  cabeca.className = "cabeca";
  [...raiz.children].forEach((el) => {
    if (el === paineis || el.tagName === "STYLE" || el.tagName === "SCRIPT") return;
    (el.matches("h2.titulo, p.lead, p.sub") ? cabeca : topo).appendChild(el);
  });
  topo.prepend(cabeca);
  // controles soltos (ex.: ferramentas do mapa) entram na caixa de filtros, antes do resumo
  const filtros = topo.querySelector(":scope > .filtros");
  if (filtros) topo.querySelectorAll(":scope > .ctl").forEach((c) =>
    filtros.insertBefore(c, filtros.querySelector(":scope > .resumo")));
  raiz.insertBefore(topo, paineis);
})();
</script>
"""

# Depois do plotly.js: os gráficos usam o tamanho do contêiner (ignoram a altura
# fixa do notebook) e se redesenham quando o contêiner muda de tamanho.
JS_PLOTLY = r"""<script data-publicar="plotly">
(function () {
  if (!window.Plotly) return;
  const vistos = new WeakSet();
  const obs = new ResizeObserver((itens) => itens.forEach((i) => {
    if (i.target.offsetParent) window.Plotly.Plots.resize(i.target);
  }));
  const ajusta = (fn) => function (gd, data, layout, cfg) {
    const el = typeof gd === "string" ? document.getElementById(gd) : gd;
    if (el && el.closest(".app") && layout && typeof layout === "object" && !Array.isArray(layout)) {
      layout = Object.assign({}, layout, {autosize: true});
      delete layout.height;
      delete layout.width;
      // com menos espaço, rótulos de eixo podem não caber na margem fixa: deixa crescer
      Object.keys(layout).filter((k) => /^[xy]axis\d*$/.test(k) && layout[k] && layout[k].automargin === undefined)
        .forEach((k) => { layout[k] = Object.assign({}, layout[k], {automargin: true}); });
    }
    cfg = Object.assign({}, cfg || {}, {responsive: true});
    const r = fn.call(this, gd, data, layout, cfg);
    if (el && !vistos.has(el)) { vistos.add(el); obs.observe(el); }
    return r;
  };
  window.Plotly.newPlot = ajusta(window.Plotly.newPlot);
  window.Plotly.react = ajusta(window.Plotly.react);
})();
</script>
"""

MODELO = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<script src="../menu.js" data-atual="{id}"></script>
<style>{estilo}</style>
</head>
<body>
<main>
{conteudo}
</main>
</body>
</html>
"""

CDN = re.compile(r'<script src="[^"]*plotly[^"]*\.js"></script>\s*')


def conteudo_da_pagina(html: str) -> str:
    """Devolve só o conteúdo visível: o miolo do <main> (página já publicada), do
    <body> ou o que vem depois do <title> (HTML gravado pelo notebook)."""
    for tag in ("main", "body"):
        m = re.search(rf"<{tag}[^>]*>(.*)</{tag}>", html, flags=re.S | re.I)
        if m:
            html = m.group(1)
            break
    else:
        html = re.sub(r"^.*?</title>", "", html, count=1, flags=re.S | re.I)
    # tira o que este script injetou numa publicação anterior
    return re.sub(r'<script data-publicar="[^"]*">.*?</script>\s*', "", html, flags=re.S).strip()


def main() -> None:
    origem, id_vis, titulo = sys.argv[1], sys.argv[2], sys.argv[3]
    conteudo = conteudo_da_pagina(Path(origem).read_text(encoding="utf-8"))
    cdn = CDN.search(conteudo)
    if cdn:
        conteudo = conteudo[:cdn.start()] + JS_LAYOUT + cdn.group(0) + JS_PLOTLY + conteudo[cdn.end():]
    destino = Path("vis") / f"{id_vis}.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(MODELO.format(titulo=titulo, id=id_vis, estilo=ESTILO, conteudo=conteudo),
                       encoding="utf-8", newline="\n")
    print("gravado:", destino)


if __name__ == "__main__":
    main()
