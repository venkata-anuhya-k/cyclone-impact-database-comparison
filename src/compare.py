"""Compare EM-DAT and Wikimpacts 1.0 records for North Indian Ocean
tropical cyclones affecting India, 2020-2021.

Usage:
    python src/compare.py --emdat data/raw/emdat_export.xlsx \
                          --wikimpacts data/raw/wikimpacts_india_tc.csv \
                          --out results/
"""
import argparse
import re
from pathlib import Path

import pandas as pd

YEARS = (2020, 2021)


def norm_name(name: str) -> str:
    """Reduce an event name to the bare storm name, e.g.
    "Tropical cyclone 'Tauktae'" -> "tauktae"."""
    if not isinstance(name, str):
        return ""
    name = re.sub(r"(tropical\s+)?(cyclone|storm)", "", name, flags=re.I)
    return re.sub(r"[^a-z]", "", name.lower())


def load_emdat(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path)
    df = df[(df["Disaster Subtype"] == "Tropical cyclone")
            & df["Start Year"].isin(YEARS)].copy()
    df["key"] = df["Event Name"].map(norm_name)
    # EM-DAT reports damage in thousand USD
    df["emdat_damage_usd_adj"] = df["Total Damage, Adjusted ('000 US$)"] * 1e3
    return df[["key", "DisNo.", "Event Name", "Start Year",
               "Total Deaths", "emdat_damage_usd_adj", "Associated Types"]]


def load_wikimpacts(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df[df["Start_Date_Year"].isin(YEARS)
            & df["Event_Names"].str.contains("Cyclone", case=False, na=False)
            & ~df["Event_Names"].str.contains("season", case=False, na=False)
            ].copy()
    df["key"] = df["Event_Names"].map(norm_name)
    areas = df["Administrative_Areas_Norm"].fillna("")
    df["wiki_n_areas"] = areas.str.split(",").map(len)
    df["wiki_san_francisco_artefact"] = areas.str.contains("San Francisco")
    df["wiki_damage_usd_adj"] = df["Total_Damage_Min"].where(
        df["Total_Damage_Min"] > 0)
    return df[["key", "Event_Names", "Total_Deaths_Min",
               "wiki_damage_usd_adj", "wiki_san_francisco_artefact"]]


def classify(ratio: float) -> str:
    if pd.isna(ratio):
        return "not comparable"
    if 1 / 1.2 <= ratio <= 1.2:
        return "agree (within 20%)"
    if ratio >= 1.5 or ratio <= 1 / 1.5:
        return "substantial difference (factor 1.5 or more)"
    return "moderate difference (20-50%)"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--emdat", type=Path, required=True)
    p.add_argument("--wikimpacts", type=Path, required=True)
    p.add_argument("--out", type=Path, default=Path("results"))
    a = p.parse_args()

    em = load_emdat(a.emdat)
    wi = load_wikimpacts(a.wikimpacts)
    m = em.merge(wi, on="key", how="outer", indicator=True)
    m["in_emdat"] = m["_merge"].isin(["both", "left_only"])
    m["in_wikimpacts"] = m["_merge"].isin(["both", "right_only"])
    m["damage_ratio_wiki_to_emdat"] = (m["wiki_damage_usd_adj"]
                                       / m["emdat_damage_usd_adj"])
    m["damage_agreement"] = m["damage_ratio_wiki_to_emdat"].map(classify)

    table = m[["key", "in_emdat", "in_wikimpacts",
               "Total Deaths", "Total_Deaths_Min",
               "damage_ratio_wiki_to_emdat", "damage_agreement",
               "wiki_san_francisco_artefact"]].rename(columns={
                   "key": "cyclone",
                   "Total Deaths": "deaths_emdat",
                   "Total_Deaths_Min": "deaths_wikimpacts"})
    table = table.sort_values("cyclone")
    a.out.mkdir(parents=True, exist_ok=True)
    table.to_csv(a.out / "comparison_table.csv", index=False)

    both = table[table.in_emdat & table.in_wikimpacts]
    lines = [
        f"Cyclones in either database: {len(table)}",
        f"In both databases: {len(both)}",
        f"Only in EM-DAT: {', '.join(table[~table.in_wikimpacts].cyclone)}",
        f"Only in Wikimpacts: {', '.join(table[~table.in_emdat].cyclone)}",
        "Damage agreement among events in both:",
        both.damage_agreement.value_counts().to_string(),
        "Wikimpacts events with 'San Francisco' in affected areas: "
        f"{int(wi.wiki_san_francisco_artefact.sum())} of {len(wi)}",
    ]
    (a.out / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print()
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
