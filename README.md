# Napi EZC

<div align="center">

<img src="assets/energia-logo.webp" alt="EnergIA" width="360"/>

![Napi EZC: EnergIA sustentável, território e oportunidades no Paraná](assets/napi-geoai-banner.svg)

[![Status: Em desenvolvimento](https://img.shields.io/badge/Status-Em%20desenvolvimento-F0B429?style=for-the-badge)](ROADMAP.md)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](docs/ARQUITETURA.md)
[![Streamlit](https://img.shields.io/badge/Streamlit-portal-455B40?style=for-the-badge&logo=streamlit&logoColor=white)](docs/STREAMLIT_UI.md)
[![QGIS](https://img.shields.io/badge/QGIS-PyQGIS-589632?style=for-the-badge&logo=qgis&logoColor=white)](docs/ARQUITETURA.md)
[![Next.js](https://img.shields.io/badge/Next.js-prot%C3%B3tipo-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](web/README.md)
[![TypeScript](https://img.shields.io/badge/TypeScript-prot%C3%B3tipo-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](web/README.md)
[![deck.gl](https://img.shields.io/badge/deck.gl-mapas-5b8a3a?style=for-the-badge)](web/README.md)
[![Sentinel-2](https://img.shields.io/badge/Copernicus-Sentinel--2-0B5394?style=for-the-badge)](docs/NDVI_CIDADES.md)

</div>

**Plataforma de inteligência territorial e energética do Paraná.**

**Idioma:** [Português](README.md) | [English](README.en.md)

> **Status em 08/12/2026:** portal publicado no Streamlit Community Cloud, em [napi-geoai.streamlit.app](https://napi-geoai.streamlit.app), com dados oficiais dos 399 municípios do Paraná em cinco frentes: território, população, energia, agropecuária e cobertura da terra. O portal não calcula aptidão fotovoltaica e não declara viabilidade econômica.

## Visão geral

O Napi EZC é uma iniciativa de pesquisa e desenvolvimento liderada por **Anuar Mincache**, no contexto do **NAPI Energia Zero-Carbono (NAPI EZC)**, com a Universidade Estadual de Maringá (UEM) e a Fundação Araucária.

A plataforma reúne dados públicos que ficam espalhados em vários órgãos e os apresenta por município. O objetivo é ajudar pesquisadores, empreendedores, cooperativas e gestores públicos a conhecer o território e a escolher o que merece um estudo mais profundo.

O caminho que o portal propõe:

**Conhecer o território → explorar indicadores → comparar regiões → identificar sinais → investigar restrições → formular hipóteses → apoiar estudos de viabilidade.**

O portal ajuda a priorizar investigações. Ele não substitui projeto, licenciamento nem estudo de viabilidade.

## O que o portal oferece hoje

| Área | Página | O que mostra | Fonte e referência | Situação |
|---|---|---|---|---|
| Início | Home | Indicadores do estado, mapa, busca de município e caminhos por público | Artefatos do repositório | Disponível |
| Território | Ficha do município | Território, população, energia e agropecuária de um município em um só lugar | IBGE, ANEEL | Disponível |
| Território | Explorar o mapa | Os 399 municípios no mapa e comparação de áreas | IBGE, malha municipal 2025 | Disponível |
| Energia | Solar e geração distribuída | Instalações MMGD e potência instalada por município, tecnologia e classe de consumo | ANEEL MMGD, retrato de 11/2026 | Disponível |
| Energia | Usinas e geração centralizada | Usinas em operação, potência fiscalizada e outorgada, composição por tecnologia | ANEEL SIGA, coleta de 11/11/2026 | Disponível |
| Energia | Termelétricas por combustível | Onde cada combustível é queimado no Paraná e quanto gera, separando o que vai para a rede do consumo próprio | ANEEL SIGA e MMGD | Disponível |
| Energia | Calculadoras | Consumo e custo de equipamentos, dimensionamento fotovoltaico preliminar | Entradas do usuário | Disponível |
| Território | Agricultura e pecuária | Lavouras, rebanhos e leite por município, com mapa e CSV | IBGE PAM e PPM, 2025 | Disponível |
| Território | Cobertura da terra | Mapa com linha do tempo de 1985 a 2025: cada município na cor da sua maior classe, com botão para percorrer a série | MapBiomas Coleção 11 | Disponível |
| Território | Municípios parecidos | Os cinco mais próximos do Paraná em sete variáveis, com a conta aberta variável a variável | IBGE, MapBiomas, ANEEL MMGD | Disponível, dentro da ficha |
| Transparência | Fontes e qualidade | Catálogo de fontes, licenças e situação de cada uma | Catálogo do projeto | Disponível |
| Transparência | Sobre o projeto | O que é, quem faz e detalhes técnicos | Projeto | Disponível |

Ainda indisponível: unidades de conservação, recursos hídricos, recurso solar e aptidão territorial, biometano, observatório em tempo quase real e radar de oportunidades. O biogás aparece como combustível na aba de termelétricas, com o que está nos cadastros da ANEEL; biodigestor que queima para calor ou que purifica para uso veicular não entra em nenhum dos dois cadastros. Veja o [ROADMAP.md](ROADMAP.md).

O NDVI por satélite saiu da navegação em 25/11/2026. O motor de cálculo, o plano de ciclo e o piloto medido de Maringá continuam no repositório como artefato de pesquisa, em [`research/ndvi_congelado/`](research/ndvi_congelado/LEIA-ME.md).

## Tecnologias

O projeto tem duas interfaces: o **portal Streamlit** em `app/`, que é a
interface em uso, e um **protótipo web** em `web/`, feito para avaliar a
migração do front. O motor científico em `geoai/` é o mesmo para as duas.

### Motor e dados (Python 3.12)

| Ferramenta | Para que serve |
|---|---|
| QGIS e PyQGIS | Geoprocessamento: projetos e estilos em `qgis/`, validação da malha municipal e junção espacial de referência das usinas por município |
| GDAL, pelo Python do QGIS | Leitura das bandas Sentinel-2 em blocos e cálculo do NDVI |
| GeoPandas, Shapely, PyProj | Geometria municipal, projeções e conferência independente das operações feitas no QGIS |
| httpx | Chamadas às APIs oficiais (IBGE/SIDRA, ANEEL, STAC do Copernicus) |
| openpyxl | Leitura das planilhas oficiais (MapBiomas Coleção 11) |
| PostgreSQL/PostGIS, com psycopg | Banco geoespacial local, preparado para uso futuro |
| pytest, Ruff | Testes e verificação de estilo |

### Portal em uso (`app/`)

| Ferramenta | Para que serve |
|---|---|
| Streamlit | Interface das 11 páginas do menu |
| Folium e Leaflet | Mapas municipais |

### Protótipo web (`web/`)

| Ferramenta | Para que serve |
|---|---|
| Next.js e React | Estrutura do site, com exportação estática |
| TypeScript | Tipagem dos dados e dos componentes |
| Tailwind CSS | Estilos e a paleta do NAPI Energia Zero-Carbono |
| shadcn/ui e Radix | Componentes de interface |
| MapLibre GL JS | Mapa-base e controles |
| deck.gl | Camada dos 399 municípios sobre o mapa |
| Apache ECharts | Gráficos |
| Motion | Animações |

Cada operação espacial importante é feita no QGIS e conferida de forma
independente em Python, e as duas contagens precisam fechar. Os relatórios
ficam em `data/derived/parana_municipios_2025_qgis_report.json` e
`data/derived/siga_pr_qgis_join_report.json`.

### Fontes de dados

IBGE (malha municipal, estimativas de população, PAM e PPM), ANEEL (SIGA e
MMGD), MapBiomas (Coleção 11) e Copernicus (Sentinel-2 L2A, catálogo STAC).

## Regras científicas

Nenhum indicador, mapa ou texto do portal usa número inventado ou preenchimento artificial.

- **A, dado oficial:** registrado diretamente na fonte.
- **B, indicador derivado:** cálculo determinístico sobre dados oficiais, com fórmula e unidade.
- **C, modelo ou simulação:** estimativa com hipóteses declaradas.

Zero verdadeiro, dado indisponível, sigilo estatístico e município sem registro aparecem de forma diferente. Falta de dado é mostrada como falta de dado. Cada artefato traz proveniência, data de coleta e SHA-256 do arquivo de origem.

## Como rodar

Requisitos: Python 3.12 ou superior.

```powershell
git clone https://github.com/anuarmincache/napi-geoai.git
cd napi-geoai
python -m pip install -e ".[ui]"
python -m streamlit run app/Home.py
```

O portal abre em `http://localhost:8501`. Ele lê apenas os artefatos de `data/derived/`, sem baixar nada e sem banco de dados.

Para desenvolvimento:

```powershell
python -m pip install -e ".[dev,ui]"
ruff check .
pytest -q
```

Guia completo para Windows: [docs/INSTALACAO_WINDOWS.md](docs/INSTALACAO_WINDOWS.md).

Para o protótipo web (Node.js 20 ou superior):

```powershell
cd web
npm install
npm run dev
```

Detalhes em [web/README.md](web/README.md).

## Como os dados são gerados

Os dados brutos ficam fora do Git, em `data/raw/`. Cada script baixa da fonte oficial, valida e grava um artefato leve em `data/derived/`. Se uma etapa falha, nada é sobrescrito.

| Dado | Script | Artefato principal |
|---|---|---|
| Malha municipal IBGE 2025 | `scripts/prepare_parana_municipalities.py` | `parana_municipios_2025_presentation.geojson` |
| População IBGE 2026 | `scripts/prepare_population_parana.py` | `ibge_pr_population_2026_panel.json` |
| Usinas ANEEL SIGA | `scripts/prepare_siga_parana.py` | `siga_pr_energy_panel.json` |
| Geração distribuída ANEEL MMGD | `scripts/prepare_mmgd_parana.py` | `mmgd_pr_panel.json` |
| Lavouras e pecuária IBGE (PAM e PPM) | `scripts/prepare_agro_parana.py` | `agro_pr_panel.json` |
| Cobertura da terra MapBiomas | `scripts/inspect_mapbiomas_col11.py` e `scripts/prepare_mapbiomas_parana.py` | `mapbiomas_pr_landcover_panel.json` |
| Municípios-alvo do NDVI | `scripts/prepare_ndvi_targets.py` | `ndvi_targets_pr.json` |
| Plano do ciclo de NDVI | `scripts/plan_ndvi_targets.py` | `ndvi_plan_pr.json` |

## Arquitetura

```text
Fontes oficiais (IBGE, ANEEL, MapBiomas, Copernicus)
           ↓
Conectores e validação (geoai/connectors, geoai/quality)
           ↓
Processamento e agregação (geoai/energy, geoai/agriculture,
                           geoai/landcover, geoai/sentinel)
           ↓
Artefatos com proveniência (data/derived)
           ↓
Serviços de apresentação (geoai/portal)
           ↓
Interface Streamlit (app/)
```

As duas interfaces, o portal Streamlit em `app/` e o protótipo web em `web/`,
leem os mesmos artefatos pelos serviços de `geoai/portal` e não contêm regra de
negócio. PostgreSQL/PostGIS e FastAPI estão preparados para uso futuro e não são necessários para rodar o portal. Detalhes em [docs/ARQUITETURA.md](docs/ARQUITETURA.md) e [docs/ARQUITETURA_MODULAR.md](docs/ARQUITETURA_MODULAR.md).

Identidade visual: selo do NAPI Energia Zero-Carbono no topo do menu, marca EnergIA na capa e logotipos da Fundação Araucária, da Secretaria da Ciência, Tecnologia e Ensino Superior do Paraná e da UEM no fim do menu e na página Sobre o projeto. Ilustrações próprias em SVG. Ver [docs/STREAMLIT_UI.md](docs/STREAMLIT_UI.md).

## Histórico das entregas

| Etapa | Entrega | Documento |
|---|---|---|
| MVP 01 a 03 | Fundação Python, limites IBGE, catálogo de fontes e contratos de ingestão | [FONTES_OFICIAIS](docs/FONTES_OFICIAIS.md) |
| MVP 04 e 05 | PostGIS local, backup, restauração e auditoria | [OPERACAO_BANCO](docs/OPERACAO_BANCO.md) |
| MVP 06 a 08 | Arquitetura modular, interface Streamlit e preparo para a Community Cloud | [MVP08_DEPLOY](docs/MVP08_DEPLOY.md) |
| MVP 09 | Explorador dos 399 municípios | [MVP09_EXPLORADOR](docs/MVP09_EXPLORADOR.md) |
| MVP 10 | Painel de usinas ANEEL SIGA | [MVP10_ENERGIA](docs/MVP10_ENERGIA.md) |
| MVP 11 | População IBGE 2026 e ficha municipal | [MVP11_POPULACAO](docs/MVP11_POPULACAO.md) |
| MVP 12 | Meio Ambiente com MapBiomas Coleção 11 | [MAPBIOMAS_COLECAO11](docs/MAPBIOMAS_COLECAO11.md) |
| MVP 13 | Agricultura com IBGE PAM e PPM | [MVP13_AGRICULTURA](docs/MVP13_AGRICULTURA.md) |
| MVP 14 | Geração distribuída ANEEL MMGD | [MVP14_FASE2_RELATORIO](docs/MVP14_FASE2_RELATORIO.md) |
| Issue #38 | Calculadoras de consumo e fotovoltaico preliminar | [STREAMLIT_UI](docs/STREAMLIT_UI.md) |
| Issues #40 e #42 | Jobs geoespaciais e piloto Sentinel-2 em Maringá | [SENTINEL_PILOTO](docs/SENTINEL_PILOTO.md) |
| NDVI estadual | Lista de 97 municípios e plano otimizado do ciclo | [NDVI_CIDADES](docs/NDVI_CIDADES.md) |
| Portal | Home nova, ficha integrada e identidade NAPI EZC | [STREAMLIT_UI](docs/STREAMLIT_UI.md) |
| Termelétricas | Aba por combustível, com mapa, barras e separação entre rede e consumo próprio | [STREAMLIT_UI](docs/STREAMLIT_UI.md) |
| Publicação | Portal no ar no Streamlit Community Cloud | [MVP08_DEPLOY](docs/MVP08_DEPLOY.md) |
| Identidade | Renomeação para Napi EZC, capa EnergIA e logotipos das instituições | [STREAMLIT_UI](docs/STREAMLIT_UI.md) |
| Cobertura da terra | Mapa com linha do tempo no navegador, de 1985 a 2025 | [STREAMLIT_UI](docs/STREAMLIT_UI.md) |

## Limites conhecidos

- **Série de cobertura de cinco em cinco anos.** O painel guarda 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020 e 2025. O arquivo do MapBiomas tem os 41 anos; os demais continuam na tabela oficial. A cor do mapa caminha devagar entre um ano e o seguinte, mas nenhum valor intermediário é calculado.
- **NDVI fora do portal.** Saiu da navegação em 25/11/2026. Só Maringá chegou a ter cena medida (73,1% de pixels válidos) e nenhum mapa foi publicado. O motor continua no repositório, congelado, em `research/ndvi_congelado/`.
- **Cobertura da terra e área IBGE não coincidem exatamente.** Diferença mediana de 0,22% e máxima de 4,82%. Os hectares não são reescalados.
- **Mudança de cobertura não é desmatamento.** A página mostra diferença de estoque por classe entre dois anos.
- **Potência não é energia.** MW e GW são potência instalada, não geração em MWh.
- **MMGD e SIGA não se somam.** São cadastros diferentes.
- **Municípios parecidos é descritivo.** A semelhança vale só nas sete variáveis declaradas. Não é ranking de aptidão e não considera nada fora dessa lista.
- **Efetivo de rebanho não é resíduo disponível** para biodigestores.

## Equipe e reconhecimento

**Idealização e liderança técnica:** Anuar Mincache.

**Colaboradores científicos (participação confirmada pelo responsável do projeto):** Luiz Fernando Cotica; Ivair Aparecido Santos; Gustavo Sanguino Dias.

**Instituições:** NAPI Energia Zero-Carbono, Universidade Estadual de Maringá (UEM) e Fundação Araucária.

Veja [AUTHORS.md](AUTHORS.md). O projeto está hospedado nesta conta pessoal. Eventual vinculação ou transferência institucional dependerá de definição e autorização apropriadas.

## Licença

O projeto usa duas licenças, porque código e dados têm donos diferentes.

| O quê | Licença | Arquivo |
|---|---|---|
| Código, testes e documentação | MIT | [`LICENSE`](LICENSE) |
| Arquivos de `data/derived/` | ODbL 1.0 | [`LICENSE-DADOS.md`](LICENSE-DADOS.md) |

A ODbL nos dados não é escolha de estilo. Os dados abertos da ANEEL são
publicados sob ODbL, que tem cláusula de compartilhamento pelas mesmas
condições, então base derivada precisa sair sob ODbL. IBGE pede citação da
fonte e MapBiomas pede citação obrigatória. A aba Fontes e qualidade mostra a
licença de cada arquivo preparado, com data de coleta e impressão digital.

## Exemplos do que o portal entrega

Os valores abaixo foram lidos dos artefatos de `data/derived/` em 19/11/2026. São retratos datados, não dados em tempo real.

### 1. Ficha do município: Maringá (4115200)

| Indicador | Valor | Fonte | Classe |
|---|---:|---|:---:|
| População estimada | 432.635 hab | IBGE, estimativa de 01/07/2026 | A |
| Área | 487,9 km² | IBGE, malha municipal 2025 | A |
| Densidade | 886,7 hab/km² | população ÷ área | B |
| Usinas em operação | 9 | ANEEL SIGA | A |
| Potência fiscalizada das usinas | 20,6 MW | ANEEL SIGA | A |
| Instalações de geração distribuída | 18.163 | ANEEL MMGD, 11/2026 | A |
| Potência de geração distribuída | 320,6 MW | ANEEL MMGD, 11/2026 | A |
| Geração distribuída por habitante | 0,74 kW/hab | potência MMGD ÷ população | B |
| Bovinos | 4.226 cabeças | IBGE PPM 2025 | A |
| Suínos | 2.121 cabeças | IBGE PPM 2025 | A |
| Leite | 2.960 mil litros | IBGE PPM 2025 | A |
| Soja, área plantada | 25.000 ha | IBGE PAM 2025 | A |
| Agricultura na cobertura da terra | 58,6% da área mapeada | MapBiomas Coleção 11, 2025 | B |
| Área urbanizada | 21,5% da área mapeada | MapBiomas Coleção 11, 2025 | B |

### 2. Geração distribuída: maiores potências instaladas

| Município | Potência instalada | Instalações |
|---|---:|---:|
| Foz do Iguaçu | 401,9 MW | 23.165 |
| Maringá | 320,6 MW | 18.163 |
| Curitiba | 305,6 MW | 14.711 |
| Londrina | 238,1 MW | 13.482 |
| Toledo | 199,7 MW | 9.574 |
| **Paraná** | **6.901,8 MW** | **335.899** |

Fonte: ANEEL MMGD, retrato de 11/2026. Ordenação descritiva. Muitas instalações não provam saturação de mercado, demanda futura nem rentabilidade.

### 3. Geração distribuída por classe de consumo no Paraná

| Classe | Instalações |
|---|---:|
| Residencial | 234.600 |
| Rural | 50.994 |
| Comercial | 35.795 |
| Industrial | 8.685 |
| Outras classes | 5.825 |

Fonte: ANEEL MMGD, retrato de 11/2026.

### 4. Lavouras no Paraná

| Cultura | Área plantada | Quantidade produzida |
|---|---:|---:|
| Soja (em grão) | 5.842.842 ha | 21.292.721 t |
| Milho (em grão) | 3.117.175 ha | 20.415.302 t |
| Trigo (em grão) | 853.993 ha | 2.758.533 t |
| Feijão (em grão) | 519.617 ha | 865.664 t |
| Cana-de-açúcar | 505.594 ha | 36.204.786 t |
| Mandioca | 142.304 ha | 3.960.047 t |

Fonte: IBGE, Produção Agrícola Municipal 2025, tabela SIDRA 5457. Soma dos valores municipais publicados. Área plantada não é cobertura do solo.

### 5. Pecuária no Paraná

| Indicador | Valor |
|---|---:|
| Bovinos | 8.472.972 cabeças |
| Suínos | 7.047.439 cabeças |
| Galináceos | 463.493.696 cabeças |
| Leite | 4.800.865 mil litros |

Fonte: IBGE, Pesquisa da Pecuária Municipal 2025, tabelas SIDRA 3939 e 74.

### 6. Cobertura e uso da terra no Paraná

| Classe | 1985 | 2025 | Diferença | Parcela em 2025 |
|---|---:|---:|---:|---:|
| Agricultura | 4.340.089 ha | 6.882.775 ha | +2.542.686 ha | 34,5% |
| Floresta | 5.365.896 ha | 5.321.493 ha | −44.402 ha | 26,7% |
| Pastagem | 6.530.812 ha | 3.446.597 ha | −3.084.215 ha | 17,3% |
| Mosaico de usos | 2.333.808 ha | 2.011.050 ha | −322.758 ha | 10,1% |
| Silvicultura | 450.901 ha | 1.224.315 ha | +773.414 ha | 6,1% |
| Corpo d'água | 370.629 ha | 401.904 ha | +31.275 ha | 2,0% |
| Área urbanizada | 149.915 ha | 319.949 ha | +170.034 ha | 1,6% |
| Vegetação herbácea e arbustiva | 373.704 ha | 291.917 ha | −81.788 ha | 1,5% |
| Outras áreas não vegetadas | 11.231 ha | 26.985 ha | +15.754 ha | 0,1% |

Fonte: Projeto MapBiomas, Coleção 11 da Série Anual de Mapas de Cobertura e Uso da Terra do Brasil. Diferença de estoque entre os dois anos. Não é taxa de desmatamento.

### 7. Calculadoras

Exemplo de preenchimento. Todos os valores de entrada são do usuário.

| Calculadora | Entradas do exemplo | Resultado |
|---|---|---|
| Consumo de um motor | 1.500 W, 4 h por dia, 22 dias por mês | 132 kWh por mês |
| Consumo de iluminação | 10 lâmpadas de 40 W, 8 h por dia, 30 dias | 96 kWh por mês |
| Fotovoltaico preliminar | 450 kWh por mês, irradiação de 4,5 kWh/m²/dia, desempenho 0,75, módulos de 550 Wp | 4,44 kWp, 9 módulos, cerca de 501 kWh por mês |

Fórmulas: `E = P × h × d × n ÷ 1000` e `P = E ÷ (HSP × 30 × PR)`. A irradiação e a tarifa não têm valor padrão: o usuário informa. Resultado de simulação (classe C), não é projeto.

### 8. Municípios parecidos: quem é como Maringá

| # | Município | Distância | Parecido em |
|---:|---|---:|---|
| 1 | Arapongas | 1,65 | área, agricultura, floresta, pastagem, geração distribuída por habitante |
| 2 | Apucarana | 1,94 | área, agricultura, pastagem, geração distribuída por habitante |
| 3 | Cambé | 2,09 | área, floresta, pastagem, geração distribuída por habitante |
| 4 | Londrina | 2,13 | população, agricultura, pastagem, geração distribuída por habitante |
| 5 | Araucária | 2,20 | área, agricultura, floresta, pastagem |

Vizinho mais próximo em sete variáveis padronizadas: população, área, densidade, agricultura, floresta, pastagem e geração distribuída por habitante. População, área e densidade entram em logaritmo, porque variam por ordens de grandeza.

A potência de usinas fica de fora de propósito. No cadastro da ANEEL SIGA, 276 municípios aparecem como sem empreendimento, que significa nenhuma usina georreferenciada e vinculada, não ausência comprovada. Tratar isso como zero inventaria informação.

A distância também informa quando não há semelhante. Curitiba tem 3,08 para o vizinho mais próximo, contra 1,65 de Maringá, e a tela avisa que a lista traz os menos distantes, não equivalentes.

Indicador calculado. Não é ranking de aptidão e não diz que um município deveria seguir o outro.

