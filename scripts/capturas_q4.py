"""Salva as figuras estáticas da Q4 em figuras/ (precisa do playwright e do
Chromium: pip install playwright; python -m playwright install chromium).

Uso, a partir da raiz do repositório: python scripts/capturas_q4.py .
Sem internet, aponte PLOTLY_JS para uma cópia local do plotly.min.js 2.35.2.
"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

raiz = Path(sys.argv[1]).resolve()
url = (raiz / "vis" / "q4.html").as_uri()
saida = raiz / "figuras"

# (arquivo, atalho de grupos, mostrar isolados, docente selecionado)
CAPTURAS = [
    ("q4_visao_geral.png", "todos", True, None),
    ("q4_tutoria_simone.png", "todos", True, "Simone do Rocio Senger de Souza"),
]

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
    for arquivo, grupos, isolados, docente in CAPTURAS:
        pag.click(f".btns .{grupos}")
        pag.set_checked(".op-iso", isolados)
        if docente:
            pag.fill(".busca", docente)
            pag.dispatch_event(".busca", "change")
        else:
            pag.click(".todos")   # limpa a seleção
        pag.mouse.move(0, 0)
        pag.wait_for_timeout(600)
        print(arquivo, "|", pag.text_content(".resumo"))
        pag.locator("div:has(> .ctl)").first.screenshot(path=str(saida / arquivo))
    nav.close()
