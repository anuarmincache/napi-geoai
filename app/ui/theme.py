# ruff: noqa: E501
"""Folha de estilo do portal. Cores derivadas do logotipo NAPI Energia Zero-Carbono."""

from __future__ import annotations

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&family=Source+Sans+3:wght@400;600;700&display=swap');

:root {
  --ezc-forest: #2f4a33;
  --ezc-green: #455b40;
  --ezc-moss: #5b8a3a;
  --ezc-leaf: #73a535;
  --ezc-lime: #a8cf5f;
  --ezc-sun: #fcc817;
  --ezc-ink: #1f2a24;
  --ezc-muted: #55655a;
  --ezc-paper: #f6f8f3;
  --ezc-card: #ffffff;
  --ezc-line: rgba(47, 74, 51, 0.14);
  --ezc-focus: #0b7285;
  /* nomes antigos, mantidos para as páginas existentes */
  --napi-navy: var(--ezc-forest);
  --napi-accent: var(--ezc-moss);
  --napi-ink: var(--ezc-ink);
  --napi-muted: var(--ezc-muted);
}

html, body, [class*="css"] {
  font-family: "Source Sans 3", "Segoe UI", system-ui, sans-serif;
  color: var(--ezc-ink);
}

.stApp {
  background:
    radial-gradient(900px 380px at 100% -8%, rgba(252, 200, 23, 0.10), transparent 60%),
    radial-gradient(1000px 420px at -6% -10%, rgba(115, 165, 53, 0.14), transparent 58%),
    linear-gradient(180deg, #f6f8f3 0%, #eef3e8 46%, #f7f9f4 100%);
}

.block-container { padding-top: 2.2rem; max-width: 1280px; }

h1, h2, h3, h4, h5 {
  font-family: "Montserrat", "Source Sans 3", sans-serif;
  color: var(--ezc-forest);
  letter-spacing: -0.015em;
  line-height: 1.18;
}
h2 { font-weight: 700; }
h3, h4, h5 { font-weight: 600; }

a { color: #2f6b1f; }

a:focus-visible, button:focus-visible, [role="button"]:focus-visible,
input:focus-visible, select:focus-visible, textarea:focus-visible,
.stSlider:focus-within {
  outline: 3px solid var(--ezc-focus) !important;
  outline-offset: 2px !important;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation: none !important; transition: none !important;
    scroll-behavior: auto !important;
  }
}

/* ---------- Cabeçalho de página ---------- */
.ezc-header {
  position: relative; display: flex; align-items: center; gap: 1.2rem;
  padding: 1.5rem 0 1.5rem 1.8rem; margin: 0 0 1.1rem 0; border-radius: 18px;
  color: #f4f8ef; overflow: hidden;
  background:
    radial-gradient(520px 240px at 96% 0%, rgba(252, 200, 23, 0.26), transparent 62%),
    linear-gradient(120deg, #2a4430 0%, #3d5a3a 52%, #547f36 100%);
  box-shadow: 0 16px 34px -24px rgba(31, 60, 36, 0.85);
}
.ezc-header .txt { flex: 1 1 auto; min-width: 0; }
.ezc-header .eyebrow {
  font-family: "Montserrat", sans-serif; font-size: 0.72rem; font-weight: 700;
  letter-spacing: 0.16em; text-transform: uppercase; color: var(--ezc-sun);
  margin: 0 0 0.35rem 0;
}
.ezc-header h1 {
  color: #ffffff; font-size: clamp(1.5rem, 2.6vw, 2.15rem); font-weight: 700;
  margin: 0; padding: 0; line-height: 1.12;
}
.ezc-header p.lead {
  color: #dfead6; margin: 0.5rem 0 0 0; font-size: 1.04rem; line-height: 1.5;
  max-width: 46rem;
}
.ezc-header img.art {
  /* Encosta na borda do cabeçalho, como a arte foi desenhada: a imagem já
     tem a esquerda desvanecida, então funde no fundo sem emenda visível. */
  flex: 0 0 auto; align-self: stretch; width: 44%; max-width: 420px;
  margin: -1.5rem 0; object-fit: cover; object-position: center right;
}
/* Etiquetas do que a página cobre. Cada uma afirma algo, então a redação
   precisa corresponder ao que a página mostra de fato. */
.ezc-chips {
  display: flex; flex-wrap: wrap; align-items: center;
  gap: 0 0.85rem; margin: 0.75rem 0 0 0;
}
.ezc-chips span {
  font-size: 0.86rem; font-weight: 600; color: rgba(255,255,255,0.93);
  padding: 0.1rem 0; white-space: nowrap;
}
.ezc-chips span { position: relative; }
.ezc-chips span + span::before {
  content: ""; position: absolute; left: -0.47rem; top: 0.18em; bottom: 0.18em;
  border-left: 1px solid rgba(252,200,23,0.45);
}

/* ---------- Capa da Home ---------- */
.napi-capa {
  border-radius: 24px; overflow: hidden; margin-bottom: 1.2rem;
  box-shadow: 0 22px 46px -28px rgba(31, 60, 36, 0.9);
}
.napi-capa img { display: block; width: 100%; height: auto; }
/* Texto que existe para leitor de tela e para a busca, não para a vista.
   Não usa display:none nem visibility:hidden, porque esses dois também
   escondem do leitor de tela, que é justamente quem precisa do texto. */
.napi-fora-da-vista {
  position: absolute !important; width: 1px; height: 1px; padding: 0;
  margin: -1px; overflow: hidden; border: 0; white-space: nowrap;
  clip: rect(0, 0, 0, 0); clip-path: inset(50%);
}

/* herói antigo (páginas que ainda o usam) */
.napi-hero {
  padding: 1.3rem 1.5rem; border-left: 6px solid var(--ezc-leaf);
  background: #ffffff; border-radius: 0 14px 14px 0; margin-bottom: 1.1rem;
}
.napi-hero p { margin: 0; color: var(--ezc-muted); line-height: 1.5; }

/* ---------- Cartões ---------- */
.napi-kpi {
  background: var(--ezc-card); border: 1px solid var(--ezc-line);
  border-radius: 16px; padding: 1.05rem 1.15rem 0.95rem 1.15rem; height: 100%;
  box-shadow: 0 10px 24px -20px rgba(31, 60, 36, 0.7);
  border-top: 5px solid var(--kpi, var(--ezc-leaf));
}
.napi-kpi .k-label {
  font-family: "Montserrat", sans-serif; font-size: 0.72rem; font-weight: 700;
  letter-spacing: 0.1em; text-transform: uppercase; color: var(--ezc-muted);
  margin: 0;
}
.napi-kpi .k-value {
  font-family: "Montserrat", sans-serif; font-size: 2rem; font-weight: 700;
  color: var(--ezc-forest); line-height: 1.15; margin: 0.3rem 0 0.1rem 0;
  letter-spacing: -0.02em;
}
.napi-kpi .k-sub { font-size: 0.96rem; color: var(--ezc-ink); margin: 0 0 0.45rem 0; }
.napi-kpi .k-src { font-size: 0.78rem; color: #6b7a70; margin: 0; line-height: 1.35; }

/* Cartões do bloco de versão. A faixa colorida no topo separa o que já se
   pode citar do que ainda muda, sem precisar ler para notar a diferença. */
.napi-beta-card {
  border: 1px solid var(--ezc-line); border-top: 3px solid var(--ezc-line);
  border-radius: 14px; padding: 1rem 1.1rem; height: 100%;
  background: #fff; margin-bottom: 0.4rem;
}
.napi-beta-card.ok { border-top-color: #4f7a3a; }
.napi-beta-card.muda { border-top-color: var(--ezc-sun); }
.napi-beta-card.falta { border-top-color: #b35309; }
.napi-beta-card h4 {
  font-family: "Montserrat", sans-serif; font-size: 0.95rem; font-weight: 700;
  color: var(--ezc-forest); margin: 0 0 0.4rem 0;
}
.napi-beta-card p {
  font-size: 0.88rem; line-height: 1.55; color: var(--ezc-ink); margin: 0;
}
.napi-beta-card a { color: #2f6b4f; }

.napi-card {
  background: var(--ezc-card); border: 1px solid var(--ezc-line);
  border-radius: 16px; padding: 1.15rem 1.2rem; height: 100%;
  margin-bottom: 0.4rem;
  /* Os três cartões ficam lado a lado com textos de tamanhos diferentes.
     A altura mínima alinha os links que vêm logo abaixo de cada um. */
  min-height: 310px;
}
.napi-card h4 { margin: 0 0 0.35rem 0; font-size: 1.05rem; padding: 0; }
.napi-card p { margin: 0; color: var(--ezc-muted); font-size: 0.97rem; line-height: 1.5; }
.napi-card .icon { font-size: 1.5rem; display: block; margin-bottom: 0.35rem; }
.napi-card img.art {
  width: 100%; height: 128px; object-fit: cover; border-radius: 12px;
  margin-bottom: 0.7rem;
  background: linear-gradient(120deg, #2f4a33, #547f36);
}

.napi-section-title { margin: 2rem 0 0.2rem 0; }
.napi-section-sub { color: var(--ezc-muted); margin: 0 0 0.9rem 0; font-size: 1.02rem; }

.napi-steps { display: flex; flex-wrap: wrap; gap: 0.45rem; margin: 0.4rem 0 0.2rem 0; }
.napi-steps span {
  background: #ffffff; border: 1px solid var(--ezc-line); border-radius: 999px;
  padding: 0.34rem 0.9rem; font-size: 0.9rem; color: var(--ezc-forest);
  font-weight: 600;
}
.napi-steps span b {
  display: inline-block; min-width: 1.35rem; margin-right: 0.4rem;
  padding: 0 0.3rem; border-radius: 999px; text-align: center;
  background: var(--ezc-sun); color: #3a2f00;
}

/* métricas nativas como cartão */
[data-testid="stMetric"] {
  background: rgba(255, 255, 255, 0.72); border: 1px solid var(--ezc-line);
  border-radius: 14px; padding: 0.7rem 0.9rem;
}
[data-testid="stMetricLabel"] p { color: var(--ezc-muted); font-weight: 600; }
[data-testid="stMetricValue"] {
  font-family: "Montserrat", sans-serif; color: var(--ezc-forest);
  font-weight: 700; font-size: 1.7rem;
}

/* botões e abas */
.stButton > button, .stDownloadButton > button {
  border-radius: 10px; font-weight: 600; border-color: var(--ezc-line);
}
.stButton > button[kind="primary"] {
  background: var(--ezc-moss); border-color: var(--ezc-moss); color: #ffffff;
}
.stButton > button[kind="primary"]:hover { background: var(--ezc-forest); }
[data-baseweb="tab-list"] { gap: 0.4rem; }
[data-baseweb="tab"] { font-weight: 600; }
[data-testid="stExpander"] details {
  border-radius: 12px; border-color: var(--ezc-line); background: rgba(255,255,255,0.6);
}
[data-testid="stPageLink"] a { border-radius: 10px; }

/* selos de status */
.napi-badge {
  display: inline-block; padding: 0.18rem 0.6rem; border-radius: 999px;
  font-size: 0.78rem; font-weight: 700; margin-right: 0.35rem;
  border: 1px solid transparent;
}
.badge-partial { background: #fff4c7; color: #5c4500; border-color: #f0d875; }
.badge-planned { background: #e9eee6; color: #3d4b41; border-color: #d3dccf; }
.badge-available { background: #dff0cf; color: #24481a; border-color: #bcdc9f; }

.napi-meta { font-size: 0.92rem; color: var(--ezc-muted); line-height: 1.45; }

/* ---------- Barras de comparação ----------
   Duas cores conferidas no validador de paleta: separação para daltonismo
   e contraste contra o fundo claro passam nos dois sentidos. O valor é
   sempre escrito ao lado, porque a razão entre dois municípios chega a mil
   vezes e uma barra minúscula sozinha não informa nada. */
.napi-barras { margin: 0.2rem 0 0.4rem 0; }
.napi-barras .linha {
  display: grid;
  grid-template-columns: minmax(7rem, 11rem) 1fr auto;
  align-items: center;
  gap: 0.6rem;
  margin-bottom: 2px;
}
.napi-barras .nome {
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--ezc-ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.napi-barras .trilho {
  background: rgba(47, 74, 51, 0.07);
  border-radius: 4px;
  height: 1.35rem;
  overflow: hidden;
}
.napi-barras .preenche {
  height: 100%;
  min-width: 3px;
  border-radius: 0 4px 4px 0;
}
.napi-barras .valor {
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--ezc-ink);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.napi-barras .titulo {
  font-size: 0.86rem;
  font-weight: 700;
  color: var(--ezc-muted);
  margin: 0.6rem 0 0.25rem 0;
}
@media (max-width: 640px) {
  .napi-barras .linha { grid-template-columns: 1fr auto; }
  .napi-barras .trilho { grid-column: 1 / -1; }
}

/* ---------- Rodapé institucional ---------- */
.napi-footer {
  margin-top: 2.6rem; padding: 1.3rem 1.5rem; border-radius: 18px;
  background: #ffffff; border: 1px solid var(--ezc-line);
  display: flex; flex-wrap: wrap; align-items: center; gap: 1.4rem;
  color: var(--ezc-muted); font-size: 0.88rem; line-height: 1.5;
}
.napi-footer img.logo { height: 62px; width: auto; border-radius: 10px; }

/* Faixa das instituições. No corpo da página os três ficam lado a lado e
   alinhados pela altura. Na barra lateral não cabem em linha, então empilham
   e passam a ser alinhados pela largura, que é o que mantém o peso parecido
   entre marcas de proporções bem diferentes. */
.napi-apoio {
  display: flex; flex-wrap: wrap; align-items: center;
  gap: 1.1rem 2rem; margin: 0.4rem 0 0.2rem 0;
}
.napi-apoio img { height: 58px; width: auto; }
section[data-testid="stSidebar"] .napi-apoio {
  flex-direction: column; align-items: center; gap: 1.1rem;
  margin: 1.4rem 0 0.6rem 0;
}
section[data-testid="stSidebar"] .napi-apoio img {
  height: auto; width: 100%; max-width: 138px;
}
.napi-footer .who { flex: 1 1 22rem; }
.napi-footer .who strong { color: var(--ezc-forest); }
.napi-footer .inst {
  display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.5rem;
}
.napi-footer .inst span {
  border: 1px solid var(--ezc-line); border-radius: 999px;
  padding: 0.18rem 0.75rem; color: var(--ezc-forest); font-weight: 600;
  background: var(--ezc-paper);
}

/* ---------- Barra lateral ---------- */
section[data-testid="stSidebar"] {
  background: #ffffff; border-right: 1px solid var(--ezc-line);
}
section[data-testid="stSidebar"] img.side-logo {
  width: 100%; max-width: 210px; height: auto; display: block;
  margin: 0.2rem 0 0.6rem 0; border-radius: 10px;
}
section[data-testid="stSidebar"] .napi-side-brand {
  font-family: "Montserrat", sans-serif; font-size: 1.2rem; font-weight: 800;
  color: var(--ezc-forest); margin: 0; letter-spacing: -0.02em;
}
section[data-testid="stSidebar"] .napi-side-brand em {
  font-style: normal; color: var(--ezc-leaf);
}
section[data-testid="stSidebar"] /* Marca de versão ao lado do nome. Pequena de propósito: informa sem virar
   aviso, porque o detalhe do que é beta fica logo abaixo, no menu. */
.napi-beta {
  display: inline-block; margin-left: 0.45rem; vertical-align: 0.22em;
  font-family: "Montserrat", sans-serif; font-size: 0.6rem; font-weight: 700;
  letter-spacing: 0.1em; text-transform: uppercase;
  color: #2f4a33; background: var(--ezc-sun);
  padding: 0.08rem 0.36rem; border-radius: 999px;
}
.napi-side-tag {
  font-size: 0.86rem; color: var(--ezc-muted); margin: 0.1rem 0 0.4rem 0;
  line-height: 1.35;
}
section[data-testid="stSidebar"] .napi-side-group {
  font-family: "Montserrat", sans-serif; font-size: 0.68rem; font-weight: 700;
  letter-spacing: 0.14em; text-transform: uppercase; color: var(--ezc-moss);
  margin: 1rem 0 0.1rem 0;
}

@media (max-width: 900px) {
  .napi-capa { border-radius: 16px; }
  .napi-card { min-height: 0; }
  .ezc-header { padding: 1.2rem 1.2rem; }
  .ezc-header img.art { display: none; }
  .napi-kpi .k-value { font-size: 1.6rem; }
  [data-testid="stMetricValue"] { font-size: 1.35rem; }
}
</style>
"""
