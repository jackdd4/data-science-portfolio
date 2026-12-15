# Predicting star ratings for unseen products

The [Stanford Amazon cell phone reviews](https://snap.stanford.edu/data/amazon/productGraph/categoryFiles/reviews_Cell_Phones_and_Accessories_5.json.gz) contain 194,439 rows, consistent with the earlier notebook. The original input is unavailable for byte comparison. Remove empty and repeated normalized texts, then sample 25,000 reviews with a fixed seed. Split by product ID into 15,796 training, 4,009 validation and 5,195 test reviews. Assertions check text and product separation. Reviewers can recur, so this tests new products within this corpus, not new reviewers or future reviews.

Replace the mismatched 0–5 VADER conversion with training-majority and TF-IDF logistic baselines. All models receive raw text. Each vocabulary is learned on training text alone. A gated recurrent unit (GRU) replaces the simple recurrent layers. Its embedded vectorizer handles inference identically. Early stopping restores the lowest validation loss. Compare the three prespecified approaches on identical test rows. Macro F1 weights each rating equally and mean absolute error measures distance in stars.

## Reference run

| Approach | Accuracy | Macro F1 | Mean absolute error |
|---|---:|---:|---:|
| Majority | 56.88% | 0.1450 | 0.8308 |
| TF-IDF logistic | 63.52% | 0.3678 | 0.6013 |
| GRU | 58.61% | 0.2865 | 0.6766 |

TF-IDF logistic performed best on this split but identified only 7 of 273 two-star reviews. The GRU never predicted two stars. These are single-run results. Further tuning requires a fresh final evaluation. Confusion matrices returned by the evaluator use true ratings as rows and predictions as columns in ascending order.

## Visual findings

![TF-IDF logistic regression identified 95.1% of five-star reviews and only 2.6% of two-star reviews.](results/rating-errors.png)

Of the 273 two-star reviews, 153 received a five-star prediction. Overall accuracy hides how often the model misses dissatisfied customers.

![TF-IDF logistic regression led both the GRU and majority baseline on accuracy, macro F1 and mean absolute error.](results/rating-models.png)

The best model missed the true rating by 0.60 stars on average. Macro F1 gives each rating equal weight, so it also reflects the poor results on rarer ratings.

## Reproducing

Save the linked gzip file as reviews.gz in this directory. The script also accepts uncompressed JSON Lines. From this directory run `python -m pip install -r requirements.txt` then `python evaluate_reviews.py reviews.gz`. See [evaluation code](evaluate_reviews.py).

After installing the dependencies and preparing the inputs, run `python ../figures.py amazon` here to regenerate the 300 dpi PNGs. The [figure script](../figures.py) checks input hashes and reference results before saving.
