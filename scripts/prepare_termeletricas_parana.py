"""Painel das termelétricas do Paraná, separadas por combustível.

A ANEEL guarda o combustível em três níveis: origem (Biomassa ou Fóssil),
fonte (Agroindustriais, Floresta, Resíduos animais...) e nome da fonte
(Bagaço de Cana, Biogás - RA, Gás Natural...). O nível do nome é o único
em que o biogás aparece separado, então é ele que o painel usa.

O agrupamento em Biomassa, Biogás e Fóssil não é invenção desta
plataforma: sai da coluna de origem da própria ANEEL, com o biogás
destacado de dentro da biomassa porque é o objeto do NAPI.

Dois cadastros, que não se somam:

- SIGA, geração centralizada, a energia vai para a rede. Potência em MW.
- MMGD, geração distribuída, consumo próprio com crédito. Potência em kW.

O município de cada usina do SIGA vem do join espacial já validado em
``siga_pr_qgis_join_report.json``. Usina sem município associado fica
registrada como não associada, nunca é jogada em um município qualquer.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CSV_SIGA = RAIZ / "data" / "raw" / "aneel" / "siga-empreendimentos-geracao.csv"
JSON_MMGD = RAIZ / "data" / "raw" / "aneel" / "mmgd_pr_ute.json"
JOIN = RAIZ / "data" / "derived" / "siga_pr_qgis_join_report.json"
SAIDA = RAIZ / "data" / "derived"

FASE = "Operação"
UF = "PR"

URL_SIGA = (
    "https://dadosabertos.aneel.gov.br/dataset/"
    "6d90b77c-c5f5-4d81-bdec-7bc619494bb9/resource/"
    "11ec447d-698d-4ab8-977f-b424d5deee6a/download/"
    "siga-empreendimentos-geracao.csv"
)
URL_MMGD = (
    "https://dadosabertos.aneel.gov.br/dataset/"
    "5e0fafd2-21b9-4d5b-b622-40438d40aba2/resource/"
    "b1bd71e7-d0ad-4214-9053-cbd58e9564a7/download/"
    "empreendimento-geracao-distribuida.zip"
)
LICENCA = (
    "ODbL — Open Data Commons Open Database License (ANEEL Dados Abertos). "
    "Redistribuição e derivação sujeitas aos termos ODbL, mantendo "
    "atribuição e share-alike quando aplicável."
)

#: Nome da fonte da ANEEL para o grupo que a página mostra no primeiro nível.
GRUPO_POR_FONTE = {
    "Bagaço de Cana de Açúcar": "Biomassa",
    "Licor Negro": "Biomassa",
    "Resíduos Florestais": "Biomassa",
    "Lenha": "Biomassa",
    "Capim Elefante": "Biomassa",
    "Casca de Arroz": "Biomassa",
    "Carvão Vegetal": "Biomassa",
    "Biogás-AGR": "Biogás",
    "Biogás - RA": "Biogás",
    "Biogás - RU": "Biogás",
    "Biogás - Floresta": "Biogás",
    "Gás Natural": "Fóssil",
    "Óleo Diesel": "Fóssil",
    "Óleo Combustível": "Fóssil",
    "Gás de Refinaria": "Fóssil",
    "Outros Energéticos de Petróleo": "Fóssil",
    "Carvão Mineral": "Fóssil",
}


def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as fh:
        for pedaco in iter(lambda: fh.read(1 << 20), b""):
            h.update(pedaco)
    return h.hexdigest()


def _numero(bruto: object) -> float | None:
    """Converte o número da ANEEL. Vazio devolve None, nunca zero."""

    texto = str(bruto or "").strip().replace(",", ".")
    if not texto:
        return None
    try:
        return float(texto)
    except ValueError:
        return None


def _grupo(fonte: str) -> str:
    return GRUPO_POR_FONTE.get(fonte, "Não classificado")


def main() -> None:
    assinatura_siga = _sha256(CSV_SIGA)
    assinatura_mmgd = _sha256(JSON_MMGD)

    atribuicao = {
        a["CodCEG"]: a
        for a in json.loads(JOIN.read_text(encoding="utf-8"))["assignments"]
    }

    with CSV_SIGA.open(encoding="utf-8-sig", newline="") as fh:
        linhas_uf = [
            r
            for r in csv.DictReader(fh, delimiter=";")
            if (r.get("SigUFPrincipal") or "").strip() == UF
        ]
    termo = [
        r
        for r in linhas_uf
        if (r.get("DscFaseUsina") or "").strip() == FASE
        and (r.get("SigTipoGeracao") or "").strip() == "UTE"
    ]

    rede_fonte: dict[str, dict] = {}
    rede_mun: dict[str, dict[str, dict]] = defaultdict(dict)
    nomes: dict[str, str] = {}
    nao_associadas: list[dict] = []
    sem_potencia = 0

    for linha in termo:
        fonte = (linha.get("NomFonteCombustivel") or "").strip() or "Não informada"
        kw = _numero(linha.get("MdaPotenciaFiscalizadaKw"))
        if kw is None:
            sem_potencia += 1
        mw = (kw / 1000) if kw is not None else None

        alvo = rede_fonte.setdefault(
            fonte, {"grupo": _grupo(fonte), "n": 0, "mw": 0.0, "n_sem_potencia": 0}
        )
        alvo["n"] += 1
        if mw is None:
            alvo["n_sem_potencia"] += 1
        else:
            alvo["mw"] += mw

        atrib = atribuicao.get((linha.get("CodCEG") or "").strip())
        if not atrib or not atrib.get("matched"):
            nao_associadas.append(
                {
                    "nome": (linha.get("NomEmpreendimento") or "").strip(),
                    "fonte": fonte,
                    "municipio_declarado": (linha.get("DscMuninicpios") or "").strip(),
                }
            )
            continue
        codigo = str(atrib["CD_MUN"])
        nomes[codigo] = atrib["NM_MUN"]
        celula = rede_mun[codigo].setdefault(fonte, {"n": 0, "mw": 0.0})
        celula["n"] += 1
        if mw is not None:
            celula["mw"] += mw

    proprio_fonte: dict[str, dict] = {}
    proprio_mun: dict[str, dict[str, dict]] = defaultdict(dict)
    for item in json.loads(JSON_MMGD.read_text(encoding="utf-8")):
        fonte = (item.get("DscFonteGeracao") or "").strip() or "Não informada"
        kw = float(item.get("kw") or 0.0)
        alvo = proprio_fonte.setdefault(
            fonte, {"grupo": _grupo(fonte), "n": 0, "kw": 0.0}
        )
        alvo["n"] += 1
        alvo["kw"] += kw
        codigo = str(item.get("CodMunicipioIbge") or "").strip()
        if not codigo:
            continue
        nomes.setdefault(codigo, (item.get("NomMunicipio") or "").strip())
        celula = proprio_mun[codigo].setdefault(fonte, {"n": 0, "kw": 0.0})
        celula["n"] += 1
        celula["kw"] += kw

    painel = {
        "schema_version": 1,
        "uf": UF,
        "fase": FASE,
        "grupo_por_fonte": GRUPO_POR_FONTE,
        "municipios": nomes,
        "rede": {
            "cadastro": "ANEEL SIGA, geração centralizada",
            "unidade": "MW",
            "nota_pt": (
                "Potência fiscalizada das usinas de grande porte em operação. "
                "A energia vai para a rede."
            ),
            "por_fonte": rede_fonte,
            "por_municipio": rede_mun,
            "nao_associadas": nao_associadas,
        },
        "consumo_proprio": {
            "cadastro": "ANEEL MMGD, geração distribuída",
            "unidade": "kW",
            "nota_pt": (
                "Potência instalada das unidades de micro e minigeração. "
                "A energia é consumida na própria unidade, com crédito."
            ),
            "por_fonte": proprio_fonte,
            "por_municipio": proprio_mun,
        },
        "notices_pt": [
            "Os dois cadastros da ANEEL são separados e não se somam: um é "
            "geração centralizada em MW, o outro é geração distribuída em kW.",
            "Potência instalada não é energia gerada. Energia se mede em MWh "
            "e não está neste painel.",
            "Biodigestor que não gera eletricidade não aparece em nenhum dos "
            "dois cadastros. Gás queimado para calor ou purificado para "
            "biometano veicular fica fora deste retrato.",
        ],
    }

    agora = datetime.now(UTC).isoformat()
    proveniencia = {
        "source_id": "aneel.termeletricas.pr",
        "urls": {"siga": URL_SIGA, "mmgd": URL_MMGD},
        "license_note": LICENCA,
        "retrieved_at": agora,
        "siga_sha256": assinatura_siga,
        "siga_bytes": CSV_SIGA.stat().st_size,
        "mmgd_recorte_sha256": assinatura_mmgd,
        "mmgd_recorte_nota_pt": (
            "O arquivo da MMGD tem 1,58 GB descompactado. O recorte do Paraná "
            "foi extraído em fluxo, sem alterar valor nenhum."
        ),
        "spatial_reference": "siga_pr_qgis_join_report.json (join espacial validado)",
        "prepared_at": agora,
        "attribution_pt": (
            "ANEEL, Sistema de Informações de Geração (SIGA) e cadastro de "
            "micro e minigeração distribuída (MMGD), Dados Abertos (ODbL). "
            "Malha municipal IBGE 2025."
        ),
    }
    qualidade = {
        "product": "termeletricas_pr_quality",
        "generated_at": agora,
        "uf": UF,
        "siga_linhas_uf": len(linhas_uf),
        "siga_termeletricas_operacao": len(termo),
        "siga_com_municipio": len(termo) - len(nao_associadas),
        "siga_nao_associadas": len(nao_associadas),
        "siga_sem_potencia_declarada": sem_potencia,
        "mmgd_instalacoes": sum(v["n"] for v in proprio_fonte.values()),
        "mmgd_municipios": len(proprio_mun),
        "fontes_sem_grupo": sorted(
            f
            for f in set(rede_fonte) | set(proprio_fonte)
            if _grupo(f) == "Não classificado"
        ),
    }

    (SAIDA / "termeletricas_pr_panel.json").write_text(
        json.dumps(painel, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (SAIDA / "termeletricas_pr.provenance.json").write_text(
        json.dumps(proveniencia, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    (SAIDA / "termeletricas_pr.quality.json").write_text(
        json.dumps(qualidade, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(json.dumps(qualidade, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
