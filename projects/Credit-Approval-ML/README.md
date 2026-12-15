# Predicting historical credit decisions

The [UCI Credit Approval archive](https://archive.ics.uci.edu/static/public/27/credit+approval.zip) has 690 headerless rows. Reading the first applicant as a header discarded a case. The corrected loader names all 15 features, retains incomplete records, and treats + as positive. Each training fold learns medians and scaling for numeric features and modes and one-hot categories for categorical features.

Five stratified outer folds provide one prediction per applicant per approach. Four inner folds select a model and hyperparameters by balanced accuracy, giving both classes equal weight. The search compares regularized logistic regression, trees and random forests. A fixed logistic model and training-majority rule use the same outer folds. The outer predictions never guide the inner search.

## Reference run

| Approach | Accuracy | Balanced accuracy | Positive F1 | ROC AUC |
|---|---:|---:|---:|---:|
| Majority | 55.51% | 50.00% | 0.0000 | 0.5000 |
| Fixed logistic | 86.09% | 86.17% | 0.8476 | 0.9296 |
| Inner CV selection | 86.09% | 85.95% | 0.8442 | 0.9235 |

Both learned approaches made 96 errors. Selection reduced false positives from 56 to 49 but increased false negatives from 40 to 47. The added search showed no accuracy gain here. These are pooled out-of-fold estimates on a previously studied dataset. A new external sample would be needed for independent confirmation. Anonymized predictors and historical labels cannot establish repayment risk, decision fairness or feature availability at application time.

## Visual findings

![Logistic regression made 56 false approvals and 40 false denials. Nested selection made 49 and 47 respectively.](results/approval-errors.png)

Read across each row to see how often the predictions match historical decisions. Both approaches made 96 errors, but they disagreed on the balance between approvals and denials.

![Pooled ROC curves nearly overlap. Logistic regression achieved 0.9296 AUC and nested selection achieved 0.9235.](results/approval-roc.png)

The curves track closely across most thresholds. Choosing an operating threshold would require weighing the costs of the two types of error.

## Reproducing

Extract crx.data from the linked ZIP into this directory. From this directory run `python -m pip install -r requirements.txt` then `python evaluate_credit.py crx.data`. See [evaluation code](evaluate_credit.py).

After installing the dependencies and preparing the inputs, run `python ../figures.py credit` here to regenerate the 300 dpi PNGs. The [figure script](../figures.py) checks input hashes and reference results before saving.
