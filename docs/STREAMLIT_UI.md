# Interface Streamlit — MVP 07 / 08

## Inventário reutilizado

| Origem | Uso na UI |
|---|---|
| `data/derived/parana_uf_2025.*` | Mapa + proveniência + validação |
| `geoai.domains` | Cartões e status dos 4 domínios |
| `geoai.presentation` | Textos didáticos (3 níveis) |
| `geoai.quality` | Snapshot tabular de qualidade |
| `geoai.connectors.catalog` | Tabela de fontes |
| PostGIS :5433 | **Não alterado**; demo não depende dele |

## Arquitetura enxuta

```text
app/                  # Streamlit (thin)
geoai/portal/         # serviços portáveis (sem Streamlit)
geoai/{connectors,quality,domains,presentation,db,boundaries}
```

## Executar localmente

```powershell
py -3 -m pip install -e ".[dev,ui]"
py -3 -m streamlit run app/Home.py
```

Não exige Supabase nem `DATABASE_URL` para a demonstração do mapa.

## Integridade do mapa (fail-closed)

`load_parana_layer` só marca `available=True` se:

1. GeoJSON legível com geometria;
2. CRS verificável (`source_crs` na validação ou CRS no arquivo) = EPSG:4674;
3. `derived_geojson_sha256` confere com os bytes do GeoJSON;
4. validação geométrica não declara `all_valid=false`.

SHA divergente / CRS ausente → erro claro, **sem** exibir mapa como validado.

## Mapa com linha do tempo (cobertura da terra)

`geoai/portal/landcover_timeline.py` monta um mapa Leaflet que carrega a série
inteira de uma vez: geometria simplificada mais os percentuais dos 399
municípios nos 9 anos e 9 classes, cerca de 810 KB. Trocar o ano repinta
polígono que já está na tela, sem voltar ao servidor. O construtor antigo
refazia o mapa inteiro a cada ano, 1,6 MB por passo, e o mapa recarregava do
zero perdendo o zoom.

Três regras que o módulo guarda, e que os testes em
`tests/test_landcover_timeline.py` cobram:

1. Só existem os anos oficiais do painel. A transição suave entre um ano e o
   seguinte é de cor, em CSS. Nenhum valor é interpolado.
2. O modo "uma classe" reparte a série em faixas de quantil, iguais em todos
   os anos. Teto simples não servia: em classe de cauda longa, como área
   urbanizada, um município puxava o máximo para 76% e deixava os outros 398
   quase brancos, então mover o ano não mudava cor nenhuma. Com faixas, 349
   dos 399 municípios trocam de cor entre 1985 e 2025 nessa classe.
3. O modo "classe dominante" dá cor própria a três classes e joga o resto num
   neutro. As nove cores oficiais do MapBiomas num mapa só não se separam: as
   duas vermelhas ficam a ΔE 6,4 mesmo na visão normal, e urbana contra
   silvicultura cai a ΔE 2,1 no daltonismo protan.

As cores do modo dominante são as do MapBiomas reforçadas (`REFORCO` no
módulo). As oficiais foram pensadas para mapa de pixel, onde a classe aparece
em mancha grande; em polígono municipal as claras somem. O par mais próximo do
conjunto reforçado fica em ΔE 16,1 no daltonismo deutan e 15,9 na visão
normal, contra 6,4 das nove oficiais usadas juntas.

A geometria vai simplificada (tolerância 0,005°) para caber na página. Ela
serve para desenhar, nunca para medir: toda área exibida vem do atributo
oficial da malha.

## UX / acessibilidade (MVP 08)

- Tema institucional em `.streamlit/config.toml` (navy `#1f4e79`)
- Tipografia Source Sans 3 / IBM Plex; contraste e foco visível
- `prefers-reduced-motion` respeitado no CSS
- Badges com texto (não só cor); `help=` em controles principais
- Altura do mapa ajustável; layout wide + sidebar em mobile (☰)
- Footer com limites da demonstração
- Mapas Folium via `render_html_map` (`st.iframe` + HTML em cache temp); não usar `st.components.v1.html`

## Deploy Community Cloud

Guia operacional: [MVP08_DEPLOY.md](MVP08_DEPLOY.md). Plano Supabase futuro:
[SUPABASE_FUTURE.md](SUPABASE_FUTURE.md).

| Item | Valor |
|---|---|
| Entry point | `app/Home.py` |
| Requirements (Cloud) | `app/requirements.txt` → `-e ..[ui]` (auto-detectado) |
| Requirements (local) | `pip install -e ".[ui]"` ou `requirements-streamlit.txt` |
| Python | 3.12 (`.python-version`) |
| Segredos | só no painel Streamlit Cloud — nunca no Git |
| Postgres local (:5433) | **não** acessível da Cloud |
| `DATABASE_URL` | opcional; demo do mapa **não** depende dela |
| Supabase | não provisionado |
| Publicação | **manual**, após aprovação do responsável |

Smoke CI: `tests/test_streamlit_app.py` + `tests/test_cloud_ready.py`.

## Portal — Home de impacto, navegação agrupada e ferramentas

- `app/Home.py`: hero, quatro KPIs lidos dos artefatos derivados em tempo de
  execução (malha IBGE, população IBGE, MMGD e SIGA/ANEEL), mapa MMGD,
  busca de município com salto para a Ficha municipal, caminhos por público
  e quadro disponível / aguardando dados / planejado. Nenhum número é fixo
  no código: artefato ausente aparece como "indisponível".
- `app/_bootstrap.py`: menu lateral agrupado (`NAV_GROUPS`) com
  `st.page_link`; a navegação automática foi desligada em
  `.streamlit/config.toml` (`showSidebarNavigation = false`).
- `app/pages/11_Ferramentas.py` + `geoai/tools/energy_calc.py` (Issue #38):
  consumo/custo de equipamentos e dimensionamento fotovoltaico preliminar.
  Funções puras e testadas (`tests/test_energy_calc.py`). Tarifa e
  irradiação (HSP) não têm valor padrão: são entradas obrigatórias do
  usuário. PR e potência do módulo são hipóteses declaradas.

## Identidade visual NAPI Energia Zero-Carbono (2026-11-19)

- `assets/napi-ezc-logo.webp`: selo do NAPI Energia Zero-Carbono, cedido pelo
  projeto. É o logotipo do topo da barra lateral. Quase quadrado, por isso
  entra com largura menor que a faixa larga que havia ali antes.
- `assets/energia-logo.webp`: marca EnergIA cedida pelo projeto, recortada da
  arte original na faixa do ícone e da palavra. O subtítulo ficou de fora
  porque some em tamanho de logotipo. Hoje só o README a usa; no portal quem
  carrega a marca é a capa.
- `assets/capa-energia.webp`: capa da Home, cedida pelo projeto já em faixa
  de três por um. A proporção é o que importa aqui: ela atravessa a largura
  do conteúdo sem tomar a tela em altura. O nome, o subtítulo e a chamada vêm
  desenhados dentro do arquivo, então o mesmo texto fica na página na classe
  `.napi-fora-da-vista`, para leitor de tela e busca, e a imagem entra com
  `alt=""` para o leitor não repetir a frase. Trocar a arte por outra de
  proporção diferente volta a mexer na altura da capa.
- `assets/logo-fundacao-araucaria.png`, `assets/logo-seti-parana.png` e
  `assets/logo-uem.png`: logotipos das instituições, na faixa `.napi-apoio` do
  fim da barra lateral e da página Sobre. O arquivo da Fundação Araucária veio
  na versão para fundo escuro (traço branco sobre transparente), invisível no
  branco do portal; o asset é o mesmo desenho com o traço na tinta escura.
- `app/ui/theme.py`: folha de estilo. Paleta tirada do logotipo: verde-floresta
  `#2f4a33`, verde `#455b40`, verde-folha `#73a535`, amarelo-sol `#fcc817`.
  Títulos em Montserrat, texto em Source Sans 3.
- `app/ui/art.py`: ilustrações próprias em SVG (paisagem da Home e uma por
  tema). Não reproduzem marca de terceiros.
- `page_header()` em `app/_bootstrap.py`: faixa de título de todas as páginas.
- Menu: Domínios, Mapa do Paraná e o piloto Sentinel saíram do menu principal
  e continuam acessíveis por "Sobre o projeto".
- O rodapé institucional saiu de todas as páginas. O que ele dizia continua
  em pé: o aviso sobre retratos datados está na página Sobre o projeto e no
  que explica a versão beta, no menu, e as instituições agora aparecem por
  logotipo na faixa `.napi-apoio`.

## Preparação para publicação (2026-11-19)

Antes de publicar na Streamlit Community Cloud:

- `.streamlit/config.toml`: `showErrorDetails = false`. Um erro inesperado não
  expõe caminho de arquivo nem traceback ao visitante. Em desenvolvimento, o
  traceback continua no terminal.
- Linguagem interna retirada do texto visível: nomes de artefato, de script e
  de coluna de origem, "fail-closed", numeração de MVP, porta do banco local e
  o estado do Supabase. O detalhe técnico permanece no nível "Técnico" do
  seletor de público e dentro de blocos recolhidos.
- A barra lateral não descreve mais a infraestrutura da demonstração.
- "Sobre o projeto" fala do que a plataforma é, do que ela não faz e de como os
  dados são tratados. O checklist de publicação saiu da interface e continua em
  `docs/MVP08_DEPLOY.md`.

Pendente antes de divulgar: aval da coordenação do NAPI EZC para o uso dos
nomes institucionais, revisão dos números pelos colaboradores científicos e um
primeiro teste real na nuvem.
