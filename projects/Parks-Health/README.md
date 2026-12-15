# Park rankings and health estimates in 94 cities

Do cities with worse 2022 ParkScore ranks tend to have higher estimated prevalence of obesity and leisure-time physical inactivity? This revision of the team project uses one observation per matched place. Higher numerical ranks indicate worse park rankings.

| Age-adjusted adult measure | Cities | Spearman ρ |
|---|---:|---:|
| Obesity | 94 | 0.3277 |
| Physical inactivity | 94 | 0.4645 |

Both associations are positive. The stronger observed association is with inactivity. Spearman correlation allows tied ordinal rankings and does not assume equal differences between neighboring ranks.

## Visual findings

![Aggregate results for 94 cities show Spearman correlations of 0.3277 for obesity and 0.4645 for inactivity against park rank.](results/park-associations.png)

Each matched city contributes equally. The chart summarizes the [two reported correlations](results/associations.csv).

## Matching and limits

The locally generated match table retains all 99 numeric ranks in the supplied 2022 [ParkScore](https://www.tpl.org/park-data-downloads) file. Five city labels lacked an exact, unique CDC name and state match. We exclude those labels, keep CDC FIPS identifiers, and omit missing measures separately. Name matches do not guarantee identical boundaries.

The [CDC PLACES 2024 release](https://data.cdc.gov/d/hbpe-6r8n) provides model-based 2022 estimates for these two measures. The earlier workflow mixed crude and age-adjusted county estimates and averaged city ranks by state. Its results are superseded.

These are descriptive associations among selected places. Each place has equal weight. The calculation does not propagate uncertainty in CDC estimates, adjust for socioeconomic differences or spatial dependence, or establish individual effects or causality.

## Reproducing

Install `python -m pip install -r requirements.txt` here. Run `python ../figures.py parks-summary` to redraw the public preview from the saved statistics.

Full reproduction requires an authorized copy of the original `data/2022_ParkScoreRank.csv` matching [the reference hash](../../reference-inputs.sha256). The [2022 rankings PDF](https://parkserve.tpl.org/downloads/historic/2022_ParkScoreRank.pdf) is a reference, not a drop-in CSV. The [provider terms](https://parkserve.tpl.org/downloads/ParkServe_Terms_of_Use_May_2024.pdf) restrict redistribution. The source CSV, row-level matches and scatterplots stay local.

With that input, run `python scripts/compare.py` or install the optional workflow with `python -m pip install -r workflow.txt` and run `snakemake --cores 1`. The CDC extract is included. To refresh the [CDC extract](https://data.cdc.gov/resource/hbpe-6r8n.csv?$limit=50000&$select=stateabbr,locationname,placefips,obesity_adjprev,lpa_adjprev&$order=placefips), save it as `data/places.csv`. The 50,000-row limit exceeds the observed release size. The script requires 29,923 unique place IDs and fails if the snapshot changes size. Review any release change before updating this check.

After installing the dependencies and preparing the inputs, run `python ../figures.py parks` here to regenerate the 300 dpi PNGs. The [figure script](../figures.py) checks input hashes and reference results before saving.
