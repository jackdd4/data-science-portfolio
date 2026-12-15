"""Out-of-fold estimates of a credit decision classifier and its baselines."""

from argparse import ArgumentParser
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

SEED = 42
DEFAULT_DATA = Path(__file__).with_name("crx.data")
NUMERIC_COLUMNS = ["A2", "A3", "A8", "A11", "A14", "A15"]


def load_applications(path: Path) -> tuple[pd.DataFrame, pd.Series]:
    features = pd.read_csv(path, header=None, na_values="?")
    if features.shape[1] != 16 or not features[15].isin(["+", "-"]).all():
        raise ValueError("Expected 15 UCI predictors and a +/- label")
    features.columns = [f"A{i}" for i in range(1, 17)]
    labels = features.pop("A16").eq("+").astype(int)
    if features.duplicated().any():
        raise ValueError("Resolve repeated predictor rows before splitting")
    features[NUMERIC_COLUMNS] = features[NUMERIC_COLUMNS].apply(pd.to_numeric)
    return features, labels


def build_models(columns: pd.Index, fold: int) -> dict:
    """Create fresh pipelines so estimator state cannot carry across folds."""
    preprocessing = ColumnTransformer(
        [
            (
                "numeric",
                make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
                NUMERIC_COLUMNS,
            ),
            (
                "category",
                make_pipeline(
                    SimpleImputer(strategy="most_frequent"),
                    OneHotEncoder(handle_unknown="ignore"),
                ),
                columns.difference(NUMERIC_COLUMNS).tolist(),
            ),
        ]
    )
    logistic = LogisticRegression(max_iter=2000)
    options = [
        {"model": [logistic], "model__C": [0.1, 1, 10]},
        {"model": [DecisionTreeClassifier(random_state=SEED)], "model__max_depth": [3, 6]},
        {
            "model": [RandomForestClassifier(n_estimators=100, random_state=SEED)],
            "model__min_samples_leaf": [1, 5],
        },
    ]
    search = GridSearchCV(
        Pipeline([("preprocessing", preprocessing), ("model", logistic)]),
        options,
        scoring="balanced_accuracy",
        error_score="raise",
        cv=StratifiedKFold(4, shuffle=True, random_state=100 + fold),
    )
    return {
        "majority": DummyClassifier(strategy="most_frequent"),
        "fixed logistic": make_pipeline(preprocessing, logistic),
        "inner CV winner": search,
    }


def predict_out_of_fold(features: pd.DataFrame, labels: pd.Series) -> pd.DataFrame:
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    predictions = []
    for fold, (train_indices, test_indices) in enumerate(outer.split(features, labels)):
        held_out = features.iloc[test_indices]
        for name, model in build_models(features.columns, fold).items():
            model.fit(features.iloc[train_indices], labels.iloc[train_indices])
            predictions.append(
                pd.DataFrame(
                    {
                        "model": name,
                        "row": test_indices,
                        "actual": labels.iloc[test_indices],
                        "predicted": model.predict(held_out),
                        "probability": model.predict_proba(held_out)[:, 1],
                    }
                )
            )
    return pd.concat(predictions, ignore_index=True)


def evaluate(path=DEFAULT_DATA) -> pd.DataFrame:
    features, labels = load_applications(path)
    predictions = predict_out_of_fold(features, labels)
    scores = {}
    for name, group in predictions.groupby("model", sort=False):
        if len(group) != len(features) or not group.row.is_unique:
            raise ValueError(f"Expected one prediction per row for {name}")
        actual, predicted = group.actual, group.predicted
        scores[name] = dict(
            accuracy=accuracy_score(actual, predicted),
            balanced=balanced_accuracy_score(actual, predicted),
            precision=precision_score(actual, predicted, zero_division=0),
            recall=recall_score(actual, predicted),
            F1=f1_score(actual, predicted),
            AUC=roc_auc_score(actual, group.probability),
        )
        scores[name].update(
            zip(
                ["TN", "FP", "FN", "TP"],
                confusion_matrix(actual, predicted).ravel(),
                strict=True,
            )
        )
    return pd.DataFrame.from_dict(scores, orient="index")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT_DATA)
    print(evaluate(parser.parse_args().path).round(4).to_string())
