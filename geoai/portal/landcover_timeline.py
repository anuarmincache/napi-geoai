"""Mapa de cobertura da terra com linha do tempo no navegador.

O mapa antigo era redesenhado no servidor a cada troca de ano: um render de
Folium inteiro, cerca de 1,6 MB de HTML por passo, e o mapa recarregava do
zero perdendo o zoom. Aqui a geometria e os valores dos nove anos vão uma vez
só, e trocar o ano é só repintar polígono que já está na tela.

Dois pontos de rigor que a implementação guarda:

* O ano só assume valores oficiais do painel. A transição suave entre um ano e
  o seguinte é de cor, feita em CSS, e nenhum número é interpolado. Os anos que
  o MapBiomas tem e o painel não guarda continuam ausentes, não estimados.
* A escala do modo "uma classe" é fixa para a série inteira, não por ano. Se o
  máximo fosse recalculado a cada ano, a mesma cor significaria coisas
  diferentes em 1985 e em 2025, e a animação mentiria sobre a mudança.

A geometria vai simplificada, para caber na página. Ela serve para desenhar,
nunca para medir: toda área exibida no portal vem do atributo oficial da malha.
"""

from __future__ import annotations

import json
from typing import Any

from geoai.portal.landcover_panel import LandcoverBundle, landcover_share
from geoai.portal.municipal_explorer import MunicipalityLayerBundle

__all__ = ["landcover_timeline_map_html"]

#: Cor das classes que não entram no destaque do modo "classe dominante".
COR_NEUTRA = "#aeb6bd"

#: Reforço de cor para a tela. As cores oficiais do MapBiomas foram pensadas
#: para mapa de pixel, onde a classe aparece em mancha grande; em polígono
#: municipal as claras somem. Estas são as mesmas matizes, mais fortes. O par
#: mais próximo fica em ΔE 16,1 no daltonismo deutan e 15,9 na visão normal,
#: contra 6,4 das nove cores oficiais usadas juntas.
REFORCO: dict[str, str] = {
    "pastagem": "#d8bf3f",
    "agricultura": "#d940de",
}

#: Em quantas faixas o modo de uma classe divide a série.
FAIXAS = 6

#: Quantas classes ganham cor própria nesse modo. Três passam na separação para
#: daltonismo; nove, que é o total, reprovam entre si.
CLASSES_EM_DESTAQUE = 3

_GABARITO = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>__TITULO__</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css"/>
<style>
  html, body { margin: 0; height: 100%;
    font-family: "Source Sans 3", system-ui, sans-serif; }
  #tudo { display: flex; flex-direction: column; height: 100%; background: #fff; }
  #mapa { flex: 1; min-height: 0; }
  /* A cor caminha entre um ano oficial e o seguinte. O valor nunca é
     interpolado: o que muda devagar é só a tinta. */
  .mun { transition: fill 800ms ease, fill-opacity 800ms ease; }
  #painel { display: flex; align-items: center; gap: .7rem; flex-wrap: wrap;
            padding: .55rem .7rem; border-top: 1px solid #e3e9df; background: #fbfdfa; }
  #painel button, #painel select {
    font: inherit; font-size: .88rem; color: #2f4a33; background: #fff;
    border: 1px solid #cfdac9; border-radius: 8px;
    padding: .3rem .7rem; cursor: pointer; }
  #painel button.ativo { background: #2f4a33; color: #fff; border-color: #2f4a33; }
  #tocar { min-width: 2.6rem; }
  #ano { flex: 1; min-width: 150px; accent-color: #2f4a33; }
  #rotulo { font-weight: 700; font-variant-numeric: tabular-nums; color: #2f4a33;
            min-width: 3.2rem; text-align: right; }
  .grupo { display: flex; gap: .3rem; }
  #legenda { display: flex; align-items: center; gap: .9rem; flex-wrap: wrap;
             padding: .4rem .75rem .6rem; font-size: .78rem; color: #41533f; }
  .chave { display: flex; align-items: center; gap: .32rem; }
  .bolinha { width: .78rem; height: .78rem; border-radius: 3px;
    border: 1px solid #00000022; }
  .faixa { width: 118px; height: .62rem; border-radius: 3px;
    border: 1px solid #00000022; }
  .leaflet-tooltip b { font-size: .95rem; }
</style>
</head>
<body>
<div id="tudo">
  <div id="mapa"></div>
  <div id="painel">
    <span class="grupo">
      <button id="btn-dominante" class="ativo">Classe dominante</button>
      <button id="btn-unica">Uma classe</button>
    </span>
    <select id="classe" title="Classe mostrada no modo Uma classe"></select>
    <button id="tocar" title="Percorrer a série">&#9654;</button>
    <input type="range" id="ano" min="0" step="1"/>
    <span id="rotulo"></span>
  </div>
  <div id="legenda"></div>
</div>
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const D = __DADOS__;
const NEUTRA = "__NEUTRA__";
const REALCE = "__REALCE__";
const SEMDADO = "#cbd5e1";

// zoomSnap 0 deixa o enquadramento usar zoom fracionário: sem isso o
// Leaflet arredonda para baixo e o Paraná fica pequeno no meio do branco.
const mapa = L.map("mapa", {
  zoomControl: true, scrollWheelZoom: false, zoomSnap: 0
});
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap", maxZoom: 18
}).addTo(mapa);

let modo = "dominante";
let iAno = D.anos.length - 1;
let iClasse = 0;
let tocando = null;
const camadas = [];

function dominante(i, a) {
  const linha = D.valores[i][a];
  let melhor = 0;
  for (let g = 1; g < linha.length; g++) if (linha[g] > linha[melhor]) melhor = g;
  return linha[melhor] > 0 ? melhor : -1;
}

// Faixa do valor dentro dos cortes da classe. Os cortes são os mesmos em
// todos os anos, então a cor quer dizer a mesma coisa em 1985 e em 2025.
function faixaDe(v, cortes) {
  let b = 0;
  while (b < cortes.length && v > cortes[b]) b++;
  return b;
}

function tomDe(b, n) {
  return n > 0 ? b / n : 0;
}

function corDe(i) {
  if (modo === "unica") {
    const cortes = D.cortes[iClasse];
    const b = faixaDe(D.valores[i][iAno][iClasse], cortes);
    return rampa(D.grupos[iClasse].cor, tomDe(b, cortes.length));
  }
  const g = dominante(i, iAno);
  if (g < 0) return SEMDADO;
  return D.destaque.includes(g) ? D.grupos[g].cor : NEUTRA;
}

const RAMPA_INICIO = 0.20;
const RAMPA_ESCURO = 0.38;

function escurece(cor, k) {
  const p = [1, 3, 5].map(i => parseInt(cor.substr(i, 2), 16));
  const e = p.map(v => Math.round(v * (1 - k)).toString(16).padStart(2, "0"));
  return "#" + e.join("");
}

function rampa(cor, t) {
  const claro = mistura("#ffffff", cor, RAMPA_INICIO);
  return mistura(claro, escurece(cor, RAMPA_ESCURO), t);
}

function mistura(a, b, t) {
  const pa = [1, 3, 5].map(k => parseInt(a.substr(k, 2), 16));
  const pb = [1, 3, 5].map(k => parseInt(b.substr(k, 2), 16));
  const c = pa.map((v, k) => Math.round(v + (pb[k] - v) * t));
  return "#" + c.map(v => v.toString(16).padStart(2, "0")).join("");
}

function pt(v) { return v.toFixed(1).replace(".", ",") + "%"; }

function dica(i) {
  const nome = D.nomes[i][1];
  const ano = D.anos[iAno];
  if (modo === "unica") {
    const v = D.valores[i][iAno][iClasse];
    return "<b>" + nome + "</b><br>" + D.grupos[iClasse].rotulo + " em " + ano
         + ": " + v.toFixed(1).replace(".", ",") + "% da área mapeada";
  }
  const g = dominante(i, iAno);
  if (g < 0) return "<b>" + nome + "</b><br>sem dado em " + ano;
  const v = D.valores[i][iAno][g];
  return "<b>" + nome + "</b><br>Maior classe em " + ano + ": " + D.grupos[g].rotulo
       + ", " + v.toFixed(1).replace(".", ",") + "% da área mapeada";
}

function pintar() {
  for (let i = 0; i < camadas.length; i++) {
    camadas[i].setStyle({ fillColor: corDe(i) });
    camadas[i].setTooltipContent(dica(i));
  }
  document.getElementById("rotulo").textContent = D.anos[iAno];
  legenda();
}

function legenda() {
  const alvo = document.getElementById("legenda");
  if (modo === "unica") {
    const g = D.grupos[iClasse];
    const cortes = D.cortes[iClasse];
    const n = cortes.length;
    let html = '<span class="chave">' + g.rotulo + ", % da área mapeada:</span>";
    for (let b = 0; b <= n; b++) {
      const cor = rampa(g.cor, tomDe(b, n));
      let texto;
      if (n === 0) texto = "sem variação";
      else if (b === 0) texto = "até " + pt(cortes[0]);
      else if (b === n) texto = "acima de " + pt(cortes[n - 1]);
      else texto = pt(cortes[b - 1]) + " a " + pt(cortes[b]);
      html += '<span class="chave"><span class="bolinha" style="background:'
            + cor + '"></span>' + texto + "</span>";
    }
    html += '<span class="chave"><span class="bolinha" style="background:'
          + SEMDADO + '"></span>sem dado</span>';
    alvo.innerHTML = html;
    return;
  }
  let html = "";
  for (const g of D.destaque) {
    html += '<span class="chave"><span class="bolinha" style="background:'
          + D.grupos[g].cor + '"></span>' + D.grupos[g].rotulo + "</span>";
  }
  html += '<span class="chave"><span class="bolinha" style="background:' + NEUTRA
        + '"></span>outra classe</span>';
  alvo.innerHTML = html;
}

const camada = L.geoJSON(D.malha, {
  style: () => ({ className: "mun", color: "#475569", weight: 0.5,
                  fillOpacity: 0.78, fillColor: SEMDADO }),
  onEachFeature: (f, lay) => {
    const i = f.properties.i;
    camadas[i] = lay;
    lay.bindTooltip("", { sticky: true });
    // O município escolhido no menu da página fica com o traço grosso. O
    // enquadramento não muda: quem abre este mapa veio ver o estado inteiro.
    const vez = D.nomes[i][0] === REALCE;
    const normal = vez
      ? { weight: 2.6, color: "#0ea5e9" }
      : { weight: 0.5, color: "#475569" };
    lay.setStyle(normal);
    lay.on("mouseover", () => lay.setStyle({ weight: 2.6, color: "#0ea5e9" }));
    lay.on("mouseout", () => lay.setStyle(normal));
  }
}).addTo(mapa);
mapa.fitBounds(camada.getBounds(), { padding: [8, 8] });

const barra = document.getElementById("ano");
barra.max = D.anos.length - 1;
barra.value = iAno;
barra.addEventListener("input", e => { parar(); iAno = +e.target.value; pintar(); });

const seletor = document.getElementById("classe");
D.grupos.forEach((g, k) => {
  const o = document.createElement("option");
  o.value = k; o.textContent = g.rotulo; seletor.appendChild(o);
});
seletor.addEventListener("change", e => { iClasse = +e.target.value; pintar(); });

function trocaModo(novo) {
  modo = novo;
  const bd = document.getElementById("btn-dominante");
  bd.classList.toggle("ativo", novo === "dominante");
  document.getElementById("btn-unica").classList.toggle("ativo", novo === "unica");
  seletor.style.display = novo === "unica" ? "" : "none";
  pintar();
}
document.getElementById("btn-dominante")
  .addEventListener("click", () => trocaModo("dominante"));
document.getElementById("btn-unica")
  .addEventListener("click", () => trocaModo("unica"));

function parar() {
  if (tocando) { clearInterval(tocando); tocando = null; }
  document.getElementById("tocar").innerHTML = "&#9654;";
}
document.getElementById("tocar").addEventListener("click", () => {
  if (tocando) { parar(); return; }
  document.getElementById("tocar").innerHTML = "&#10073;&#10073;";
  tocando = setInterval(() => {
    iAno = (iAno + 1) % D.anos.length;
    barra.value = iAno;
    pintar();
  }, 1100);
});

trocaModo("dominante");
</script>
</body>
</html>
"""

_memoria: dict[tuple[str, str, float, int], str] = {}


def _cortes(valores: list[float], faixas: int = FAIXAS) -> list[float]:
    """Cortes de quantil da série inteira, sem repetição.

    Classe concentrada perto do zero colapsa quantis vizinhos no mesmo valor.
    Repetir o corte criaria faixa vazia, então o repetido sai e a classe fica
    com menos faixas, que é o que o dado dela comporta.
    """

    ordenados = sorted(valores)
    total = len(ordenados)
    if total == 0:
        return []
    brutos = [
        ordenados[min(total - 1, round(q * total / faixas))]
        for q in range(1, faixas)
    ]
    saida: list[float] = []
    for bruto in brutos:
        valor = round(float(bruto), 1)
        if valor not in saida:
            saida.append(valor)
    return saida


def _carga(
    mun_bundle: MunicipalityLayerBundle,
    bundle: LandcoverBundle,
    tolerancia: float,
    destaque: int,
) -> str:
    gdf = mun_bundle.gdf.to_crs(epsg=4326)[["CD_MUN", "NM_MUN", "geometry"]].copy()
    gdf["geometry"] = gdf.geometry.simplify(tolerancia, preserve_topology=True)
    gdf = gdf.reset_index(drop=True)
    gdf["i"] = range(len(gdf))
    codigos = [str(c) for c in gdf["CD_MUN"]]
    nomes = [[str(c), str(n)] for c, n in zip(codigos, gdf["NM_MUN"], strict=True)]

    anos = [int(a) for a in bundle.panel["years"]]
    grupos = [
        {
            "chave": g["key"],
            "rotulo": g["label_pt"],
            "cor": REFORCO.get(g["key"], g["color"]),
        }
        for g in bundle.panel["groups"]
    ]
    chaves = [g["chave"] for g in grupos]

    valores = [
        [
            [
                round(landcover_share(bundle, code, chave, ano) or 0.0, 1)
                for chave in chaves
            ]
            for ano in anos
        ]
        for code in codigos
    ]

    # Faixas por classe, tiradas dos quantis da série inteira. Teto simples não
    # servia: em classe de cauda longa, como área urbanizada, um único
    # município puxava o máximo para 76% e deixava os outros 398 quase brancos,
    # então mover o ano não mudava cor nenhuma. Com faixas, 349 dos 399
    # municípios trocam de cor entre 1985 e 2025 nessa classe.
    # Os cortes são os mesmos em todos os anos: é isso que mantém a cor
    # querendo dizer a mesma coisa em 1985 e em 2025.
    cortes = [
        _cortes([linha[a][g] for linha in valores for a in range(len(anos))])
        for g in range(len(chaves))
    ]

    # Quem chega a ser a maior classe em mais pares município-ano leva cor
    # própria; o resto cai no neutro.
    placar = dict.fromkeys(range(len(chaves)), 0)
    for linha in valores:
        for a in range(len(anos)):
            melhor = max(range(len(chaves)), key=lambda g: linha[a][g])
            if linha[a][melhor] > 0:
                placar[melhor] += 1
    ordem = sorted(placar, key=lambda g: (-placar[g], g))
    em_destaque = sorted(ordem[: max(1, destaque)])

    malha = json.loads(gdf.drop(columns=["CD_MUN", "NM_MUN"]).to_json())
    for feature in malha.get("features", []):
        feature.pop("id", None)

    dados: dict[str, Any] = {
        "anos": anos,
        "grupos": grupos,
        "nomes": nomes,
        "valores": valores,
        "cortes": cortes,
        "destaque": em_destaque,
        "malha": malha,
    }
    return json.dumps(dados, separators=(",", ":"), ensure_ascii=False)


def landcover_timeline_map_html(
    mun_bundle: MunicipalityLayerBundle,
    bundle: LandcoverBundle,
    *,
    selected_code: str | None = None,
    tolerancia: float = 0.005,
    destaque: int = CLASSES_EM_DESTAQUE,
) -> str:
    """HTML completo do mapa, com a série inteira embarcada.

    Não recebe ano nem classe: quem escolhe os dois é o visitante, dentro do
    próprio mapa. Por isso o HTML é o mesmo em toda recarga da página, e o
    arquivo que o Streamlit embute é escrito uma vez só.
    """

    if not mun_bundle.available or not bundle.available:
        raise FileNotFoundError("malha ou painel MapBiomas indisponível")

    chave = (
        str(mun_bundle.geojson_path),
        str(bundle.provenance.get("content_sha256") or ""),
        float(tolerancia),
        int(destaque),
    )
    carga = _memoria.get(chave)
    if carga is None:
        carga = _carga(mun_bundle, bundle, float(tolerancia), int(destaque))
        _memoria[chave] = carga

    return (
        _GABARITO.replace("__TITULO__", "Cobertura e uso da terra no Paraná")
        .replace("__NEUTRA__", COR_NEUTRA)
        .replace("__REALCE__", str(selected_code or ""))
        .replace("__DADOS__", carga)
    )
