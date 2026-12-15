# Jack Damhorst | Data Science & Analytics

I use Python and SQL to study how data collection and modeling choices affect decisions. My projects range from matching public health records across geographies to evaluating whether a neural network can predict customer ratings.

B.S. in Information Sciences & Data Science · University of Illinois Urbana-Champaign
[LinkedIn](https://www.linkedin.com/in/damhorst/) · [Email](mailto:damhorstjack@gmail.com)

## Featured projects

### [Parks and public health](projects/Parks-Health/)

How do park rankings relate to adult obesity and inactivity? I revisited a team project using age-adjusted CDC place estimates. Among [94 matched cities](projects/Parks-Health/results/associations.csv), worse park rankings were more strongly associated with inactivity (Spearman ρ = 0.4645) than obesity (ρ = 0.3277). These comparisons are descriptive.

![Aggregate results for 94 cities show Spearman correlations of 0.3277 for obesity and 0.4645 for inactivity against park rank.](projects/Parks-Health/results/park-associations.png)

### [Food sales analysis](projects/Food-Data-Analysis/)

[Eleven SQL queries](projects/Food-Data-Analysis/fooddata.sql) compare revenue, demand and pricing. Window functions retain tied product leaders, and monthly comparisons separate calendar years. A small SQLite fixture tests the calculations.

### [Credit approval classification](projects/Credit-Approval-ML/)

Can model tuning improve on logistic regression for historical credit decisions? Across 690 applications, both approaches reached 86.09% out-of-fold accuracy. The tuned workflow traded seven fewer false positives for seven more false negatives. The target records historical approvals, not repayment outcomes.

![Logistic regression made 56 false approvals and 40 false denials. Nested selection made 49 and 47 respectively.](projects/Credit-Approval-ML/results/approval-errors.png)

### [Amazon review rating prediction](projects/RNN-SentimentAnalysis-AMZN/)

On 5,195 reviews of held-out products, TF-IDF logistic regression reached 63.52% accuracy, ahead of a recurrent network (58.61%) and the majority baseline (56.88%). All three struggled with minority ratings.

![TF-IDF logistic regression identified 95.1% of five-star reviews and only 2.6% of two-star reviews.](projects/RNN-SentimentAnalysis-AMZN/results/rating-errors.png)

## Additional work

[Instagram network analysis](additional-projects/Instagram-SNA/Instagram-SNA.ipynb) explores how accounts appear together in posts from a campus community. I used NetworkX to examine centrality and connections across account roles.

The [academic archive](academic-archive/) contains earlier work on video game sales, review scores, used prices, and bird migration.

## Exploring the repository

Each featured project includes instructions and an evaluation summary. The credit and Amazon projects link to external datasets. Parks includes a CDC snapshot, aggregate results and a workflow that requires a separate ParkScore input. The sales queries include synthetic checks because the original database is unavailable.

## Reproducing the analyses

Use Python 3.12 from the repository root. Install only the projects you intend to run. The project requirements reference shared version pins in [requirements](requirements/). SQL checks use the Python standard library.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r projects/Parks-Health/requirements.txt
python projects/figures.py parks-summary
python projects/Food-Data-Analysis/check_queries.py
```

For the ML projects, follow the [credit](projects/Credit-Approval-ML/README.md#reproducing) and [reviews](projects/RNN-SentimentAnalysis-AMZN/README.md#reproducing) download instructions first. Keep the extracted credit file and compressed review file beside their respective scripts. Verify the reference inputs from the repository root.

```sh
grep -v 2022_ParkScoreRank reference-inputs.sha256 | shasum -a 256 -c -
python -m pip install -r projects/Credit-Approval-ML/requirements.txt
python projects/Credit-Approval-ML/evaluate_credit.py
python -m pip install -r projects/RNN-SentimentAnalysis-AMZN/requirements.txt
python projects/RNN-SentimentAnalysis-AMZN/evaluate_reviews.py
```

Rebuild the ML figures with `python projects/figures.py credit` and `python projects/figures.py amazon`. The [figure script](projects/figures.py) saves 300 dpi PNGs. The Parks preview uses saved aggregates. Recomputing those statistics and generating the private scatterplots requires the [original ParkScore input](projects/Parks-Health/README.md#reproducing).

To run notebooks, install `ipykernel` in the same environment, select it in your notebook editor and start in the notebook directory. The saved Markdown tables describe reference runs. Rerunning uses the same Python modules as the command line. TensorFlow results can vary across platforms.

For code checks, install `python -m pip install -r requirements/dev.txt` and run `ruff check .` and `ruff format --check .`. These checks exclude preserved coursework.
