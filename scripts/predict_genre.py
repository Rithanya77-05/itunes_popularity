"""Predict FMA genres from a CSV of the exact 75 trained audio features."""

from __future__ import annotations

import argparse
from pathlib import Path

from artistpulse.modeling.inference import (
    load_genre_model,
    predict_from_csv,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Feature CSV input")
    parser.add_argument("--output", required=True, type=Path, help="Prediction CSV output")
    parser.add_argument(
        "--model",
        type=Path,
        default=Path("models/genre_classifier.joblib"),
        help="Saved joblib model path (default: models/genre_classifier.joblib)",
    )
    parser.add_argument(
        "--metadata",
        type=Path,
        default=Path("models/genre_classifier_metadata.json"),
        help="Model schema metadata path",
    )
    args = parser.parse_args()
    for name in ("model", "metadata", "input"):
        path = getattr(args, name)
        if not path.is_absolute():
            setattr(args, name, Path.cwd() / path)
    if not args.output.is_absolute():
        args.output = Path.cwd() / args.output
    if args.output.exists():
        raise FileExistsError(f"Refusing to overwrite prediction output: {args.output}")

    model, metadata = load_genre_model(args.model, args.metadata)
    predictions = predict_from_csv(args.input, model, metadata)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(args.output, index=False, float_format="%.10g")
    if not callable(getattr(model, "predict_proba", None)):
        print(
            "Note: this model does not provide class probabilities; output contains "
            "predicted genres only."
        )
    print(f"Saved {len(predictions)} predictions to {args.output}")


if __name__ == "__main__":
    main()
