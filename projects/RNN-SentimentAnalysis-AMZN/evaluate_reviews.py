"""Five-star scale classification for reviews of previously unseen products."""

from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path

import pandas as pd
import tensorflow as tf
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline

SEED = 42
RATINGS = range(1, 6)
DEFAULT_DATA = Path(__file__).with_name("reviews.gz")


def sample_reviews(reviews: pd.DataFrame) -> pd.DataFrame:
    # Remove repeated normalized text before sampling to prevent copies across products.
    data = reviews.dropna(subset=["reviewText", "asin", "overall"]).copy()
    data["normalized_text"] = (
        data.reviewText.str.lower().str.replace(r"\W+", " ", regex=True).str.strip()
    )
    data = data[data.normalized_text.ne("")].drop_duplicates("normalized_text")
    if not data.overall.isin(RATINGS).all():
        raise ValueError("Expected ratings from 1 through 5")
    return data.sample(min(len(data), 25_000), random_state=SEED)


def split_products(rows: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    development, held_out = next(splitter.split(rows, groups=rows.asin))
    return rows.iloc[development], rows.iloc[held_out]


def partition(reviews: pd.DataFrame):
    development, test = split_products(sample_reviews(reviews))
    train, validation = split_products(development)
    for left, right in combinations((train, validation, test), 2):
        for column in ("asin", "normalized_text"):
            if not set(left[column]).isdisjoint(right[column]):
                raise ValueError(f"Overlapping {column} across partitions")
    return train, validation, test


def fit_baselines(train: pd.DataFrame) -> dict:
    models = {
        "majority": DummyClassifier(strategy="most_frequent"),
        "TF-IDF logistic": make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=20000),
            LogisticRegression(max_iter=500, solver="liblinear"),
        ),
    }
    for model in models.values():
        model.fit(train.reviewText, train.overall)

    return models


def fit_gru(train: pd.DataFrame, validation: pd.DataFrame) -> tf.keras.Model:
    # The same text layer runs during training, validation and inference.
    layers = tf.keras.layers
    vectorize = layers.TextVectorization(max_tokens=15000, output_sequence_length=80)
    training_text = tf.constant(train.reviewText.tolist())
    vectorize.adapt(tf.data.Dataset.from_tensor_slices(training_text).batch(256))
    network = tf.keras.Sequential(
        [
            layers.Input(shape=(), dtype=tf.string),
            vectorize,
            layers.Embedding(vectorize.vocabulary_size(), 32, mask_zero=True),
            layers.GRU(24),
            layers.Dense(5, activation="softmax"),
        ]
    )
    network.compile(optimizer="adam", loss="sparse_categorical_crossentropy")
    network.fit(
        training_text,
        train.overall.to_numpy() - 1,
        batch_size=128,
        epochs=5,
        verbose=0,
        validation_data=(
            tf.constant(validation.reviewText.tolist()),
            validation.overall.to_numpy() - 1,
        ),
        callbacks=[
            tf.keras.callbacks.EarlyStopping(
                monitor="val_loss", patience=1, restore_best_weights=True
            )
        ],
    )
    return network


def evaluate(path=DEFAULT_DATA):
    """Return aggregate metrics and true-by-predicted rating counts."""
    tf.keras.utils.set_random_seed(SEED)
    tf.config.experimental.enable_op_determinism()
    train, validation, test = partition(pd.read_json(path, lines=True, compression="infer"))
    models = fit_baselines(train)
    network = fit_gru(train, validation)
    predictions = {name: model.predict(test.reviewText) for name, model in models.items()}
    predictions["GRU"] = (
        network.predict(tf.constant(test.reviewText.tolist()), verbose=0).argmax(1) + 1
    )
    scores, matrices = {}, {}
    for name, predicted in predictions.items():
        actual = test.overall
        scores[name] = {
            "accuracy": accuracy_score(actual, predicted),
            "macro_F1": f1_score(
                actual, predicted, average="macro", labels=RATINGS, zero_division=0
            ),
            "MAE": mean_absolute_error(actual, predicted),
        }
        matrices[name] = confusion_matrix(actual, predicted, labels=RATINGS)
    return pd.DataFrame.from_dict(scores, orient="index"), matrices


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DEFAULT_DATA)
    metrics, matrices = evaluate(parser.parse_args().path)
    print(metrics.round(4).to_string())
    for name, matrix in matrices.items():
        print(name)
        print(matrix)
