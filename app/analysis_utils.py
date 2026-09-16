"""Fonctions d'analyse complémentaires pour Togo Digital Access.

Ces fonctions utilisent uniquement les indicateurs déjà calculés dans le projet.
Elles produisent des signaux interprétables, sans modifier les données sources.
"""

from __future__ import annotations

import pandas as pd


REQUIRED_COLUMNS = {
    "population_worldpop",
    "agents_mm_pour_10000_hab",
    "antennes_opencellid",
    "score_priorite",
    "score_population",
    "score_deficit_mobile_money",
    "score_deficit_antennes",
}


def validate_analysis_columns(df: pd.DataFrame) -> list[str]:
    """Retourne les colonnes manquantes nécessaires aux analyses avancées."""
    return sorted(REQUIRED_COLUMNS.difference(df.columns))


def build_anomaly_signals(df: pd.DataFrame) -> list[dict]:
    """Détecte des signaux à vérifier à partir des distributions observées.

    Aucun signal ne prétend démontrer une absence réelle de couverture.
    """
    if df.empty:
        return []

    signals: list[dict] = []
    q75_pop = df["population_worldpop"].quantile(0.75)
    q25_mm = df["agents_mm_pour_10000_hab"].quantile(0.25)

    # 1. Forte population + faible densité Mobile Money.
    mask = (
        (df["population_worldpop"] >= q75_pop)
        & (df["agents_mm_pour_10000_hab"] <= q25_mm)
    )
    for _, row in df.loc[mask].sort_values(
        ["population_worldpop", "agents_mm_pour_10000_hab"],
        ascending=[False, True],
    ).head(5).iterrows():
        signals.append(
            {
                "type": "Priorité croisée",
                "territoire": row["prefecture"],
                "message": (
                    "Population élevée et densité Mobile Money faible "
                    "par rapport aux autres préfectures : signal à vérifier."
                ),
                "niveau": "Élevé",
            }
        )

    # 2. Population élevée + aucune antenne OBSERVÉE dans OpenCelliD.
    # Important : ce n'est pas une preuve d'absence réelle.
    mask = (
        (df["population_worldpop"] >= q75_pop)
        & (df["antennes_opencellid"] == 0)
    )
    for _, row in df.loc[mask].sort_values(
        "population_worldpop", ascending=False
    ).head(5).iterrows():
        signals.append(
            {
                "type": "Donnée à vérifier",
                "territoire": row["prefecture"],
                "message": (
                    "Population élevée mais aucune antenne recensée dans "
                    "OpenCelliD. Vérifier avec une source opérateur ou terrain."
                ),
                "niveau": "À vérifier",
            }
        )

    # 3. Score très élevé : identifier sa composante dominante.
    component_cols = [
        "score_population",
        "score_deficit_mobile_money",
        "score_deficit_antennes",
    ]
    weights = {
        "score_population": 0.40,
        "score_deficit_mobile_money": 0.40,
        "score_deficit_antennes": 0.20,
    }
    top = df.nlargest(5, "score_priorite")
    for _, row in top.iterrows():
        contributions = {
            col: float(row[col]) * weight for col, weight in weights.items()
        }
        dominant = max(contributions, key=contributions.get)
        label = {
            "score_population": "pression démographique",
            "score_deficit_mobile_money": "déficit Mobile Money",
            "score_deficit_antennes": "antennes observées",
        }[dominant]
        signals.append(
            {
                "type": "Score à expliquer",
                "territoire": row["prefecture"],
                "message": (
                    f"Le score est principalement porté par la dimension « {label} ». "
                    "Cette lecture permet de cibler le diagnostic complémentaire."
                ),
                "niveau": "Information",
            }
        )

    # 4. Qualité de couverture OpenCelliD : utile pour interpréter les zéros.
    zero_cells = int((df["antennes_opencellid"] == 0).sum())
    total = len(df)
    if total:
        share = zero_cells / total
        if share >= 0.5:
            signals.append(
                {
                    "type": "Qualité des données",
                    "territoire": "Togo",
                    "message": (
                        f"{zero_cells} préfectures sur {total} ({share:.0%}) "
                        "n'ont aucune antenne recensée dans OpenCelliD. "
                        "Cet indicateur doit donc être interprété comme un signal "
                        "de données disponibles, pas comme une mesure exhaustive "
                        "de la couverture réelle."
                    ),
                    "niveau": "À vérifier",
                }
            )

    return signals[:10]


def build_dynamic_insights(df: pd.DataFrame) -> list[str]:
    """Produit quelques constats courts, calculés sur le sous-ensemble affiché."""
    if df.empty:
        return ["Aucun territoire ne correspond aux filtres sélectionnés."]

    insights: list[str] = []
    n = len(df)

    top = df.nlargest(1, "score_priorite").iloc[0]
    bottom = df.nsmallest(1, "score_priorite").iloc[0]
    insights.append(
        f"**Priorité la plus élevée : {top['prefecture']}** "
        f"(score {top['score_priorite']:.3f}). "
        f"Le score le plus faible du périmètre est celui de {bottom['prefecture']} "
        f"({bottom['score_priorite']:.3f})."
    )

    low_mm = df.nsmallest(1, "agents_mm_pour_10000_hab").iloc[0]
    high_mm = df.nlargest(1, "agents_mm_pour_10000_hab").iloc[0]
    insights.append(
        f"**Écart Mobile Money :** {low_mm['prefecture']} est à "
        f"{low_mm['agents_mm_pour_10000_hab']:.2f} agents/10 000 hab., "
        f"contre {high_mm['agents_mm_pour_10000_hab']:.2f} pour "
        f"{high_mm['prefecture']}."
    )

    forte = int(df["niveau_priorite"].eq("Forte").sum())
    insights.append(
        f"**Priorité forte : {forte}/{n} territoires** "
        f"({forte/n:.0%}) dans le périmètre filtré."
    )

    zero = int(df["antennes_opencellid"].eq(0).sum())
    if zero:
        insights.append(
            f"**OpenCelliD : {zero}/{n} territoires** n'ont aucune antenne "
            "recensée dans la donnée disponible ; cela doit être vérifié "
            "avant toute conclusion sur la couverture réelle."
        )

    high_pop = df.nlargest(max(1, min(3, n)), "population_worldpop")
    if not high_pop.empty:
        pop_share = high_pop["population_worldpop"].sum() / max(
            df["population_worldpop"].sum(), 1
        )
        insights.append(
            f"Les {len(high_pop)} territoires les plus peuplés concentrent "
            f"environ {pop_share:.0%} de la population du périmètre."
        )

    return insights[:5]


def score_breakdown(row: pd.Series) -> pd.DataFrame:
    """Retourne les contributions réelles des trois dimensions au score."""
    rows = [
        ("Population", float(row["score_population"]), 0.40),
        ("Déficit Mobile Money", float(row["score_deficit_mobile_money"]), 0.40),
        ("Déficit antennes", float(row["score_deficit_antennes"]), 0.20),
    ]
    result = pd.DataFrame(rows, columns=["Dimension", "Indice", "Poids"])
    result["Contribution"] = result["Indice"] * result["Poids"]
    result["Contribution_%"] = result["Contribution"] * 100
    return result


def recommendations_for_row(
    row: pd.Series, national_mm: float
) -> list[str]:
    """Génère des orientations prudentes à partir du profil observé."""
    recs: list[str] = []

    if row["agents_mm_pour_10000_hab"] < national_mm:
        recs.append(
            "Examiner en priorité la densité Mobile Money, inférieure à la moyenne "
            "des préfectures analysées."
        )
    else:
        recs.append(
            "La densité Mobile Money est au-dessus de la moyenne ; surveiller "
            "son évolution plutôt que conclure à un déficit."
        )

    if row["antennes_opencellid"] == 0:
        recs.append(
            "Aucune antenne n'est recensée dans OpenCelliD pour ce territoire : "
            "vérifier ce signal avec des données opérateurs ou une validation terrain."
        )
    else:
        recs.append(
            "Des antennes sont recensées dans OpenCelliD ; compléter par une analyse "
            "de couverture et de qualité de service avant décision."
        )

    recs.append(
        "Utiliser le score comme outil de présélection, puis confirmer les "
        "besoins par des données réseau officielles et des observations terrain."
    )

    return recs
