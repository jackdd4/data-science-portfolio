"""Compare ranked cities with unambiguous, same-name CDC places."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]


def match(parks: pd.DataFrame, places: pd.DataFrame) -> pd.DataFrame:
    if len(places) != 29_923 or places.placefips.isna().any() or not places.placefips.is_unique:
        raise ValueError("Expected the complete 29,923-place release with unique FIPS codes")
    parks = parks[["City", "Rank"]].copy()
    parks["Rank"] = pd.to_numeric(parks.Rank.replace("n.a.", np.nan), errors="raise")
    parks = parks.dropna(subset=["Rank"])
    if parks.City.isna().any() or not parks.City.is_unique:
        raise ValueError("Missing or repeated ranked city")
    places = places.assign(City=places.locationname + ", " + places.stateabbr)
    match_counts = places.City.value_counts()
    unique_places = places[~places.City.duplicated(keep=False)]
    city_matches = parks.merge(unique_places, on="City", how="left", validate="one_to_one")
    city_matches["matches"] = city_matches.City.map(match_counts).fillna(0).astype(int)
    return city_matches


def summarize_associations(city_matches: pd.DataFrame) -> pd.DataFrame:
    results = []
    for measure in ["obesity_adjprev", "lpa_adjprev"]:
        observations = city_matches.loc[city_matches.matches == 1, ["Rank", measure]].dropna()
        if (
            len(observations) < 3
            or not observations[measure].between(0, 100).all()
            or observations[measure].nunique() < 2
        ):
            raise ValueError(f"Invalid estimates for {measure}")
        correlation = spearmanr(observations.Rank, observations[measure]).statistic
        results.append(
            dict(measure=measure, cities=len(observations), spearman_rho=round(correlation, 4))
        )
    return pd.DataFrame(results)


def main() -> None:
    parks = pd.read_csv(ROOT / "data/2022_ParkScoreRank.csv", header=7)
    places = pd.read_csv(ROOT / "data/places.csv", dtype={"placefips": str})
    city_matches = match(parks, places)
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    city_matches.to_csv(output / "city_matches.csv", index=False)
    print("Ranked cities:", len(city_matches))
    print("Excluded names:", city_matches.loc[city_matches.matches != 1, "City"].tolist())
    summary = summarize_associations(city_matches)
    print(summary.to_string(index=False))
    summary.to_csv(output / "associations.csv", index=False)


if __name__ == "__main__":
    main()
