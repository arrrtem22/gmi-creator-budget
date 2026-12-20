"""Estimate short-form content batch costs from GMI's live model catalog."""
import argparse
import json
import os
import sys
from decimal import Decimal, InvalidOperation
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CATALOG = "https://api.gmi-serving.com/v1/models"
MODELS = (
    "Qwen/Qwen3.8-Flash",
    "google/gemini-3.5-flash-lite",
    "deepseek-ai/DeepSeek-V4-Flash",
)


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be greater than zero")
    return number


def fetch_pricing(api_key):
    request = Request(
        CATALOG,
        method="GET",
        headers={"Authorization": f"Bearer {api_key}", "User-Agent": "GMI-Creator-Budget/1.0"},
    )
    with urlopen(request, timeout=15) as response:
        return {model["id"]: model["pricing"] for model in json.load(response)["data"]
                if model.get("pricing")}


def estimate(prices, posts, input_tokens, output_tokens):
    return posts * (
        Decimal(prices["prompt"]) * input_tokens
        + Decimal(prices["completion"]) * output_tokens
        + Decimal(prices.get("request") or "0")
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--posts", type=positive_int, default=100)
    parser.add_argument("--input-tokens", type=positive_int, default=400, help="Per post")
    parser.add_argument("--output-tokens", type=positive_int, default=200, help="Per post")
    parser.add_argument("--model", action="append", help="Exact GMI model ID. Repeat to compare.")
    args = parser.parse_args()
    api_key = os.getenv("GMI_API_KEY")
    if not api_key:
        parser.error("Set GMI_API_KEY to a GMI Cloud inference key for catalog access.")

    try:
        catalog = fetch_pricing(api_key)
    except HTTPError as exc:
        print(f"GMI catalog returned HTTP {exc.code}.", file=sys.stderr)
        return 1
    except (URLError, OSError, ValueError, TypeError, KeyError):
        print("Could not read the GMI pricing catalog.", file=sys.stderr)
        return 1

    estimates = []
    for model in dict.fromkeys(args.model or MODELS):
        try:
            total = estimate(catalog[model], args.posts, args.input_tokens, args.output_tokens)
            if not total.is_finite() or total < 0:
                raise ValueError("Invalid catalog rate")
        except (KeyError, InvalidOperation, TypeError, ValueError):
            print(f"No usable token pricing for {model}.", file=sys.stderr)
            continue
        estimates.append((total, model))
    if not estimates:
        return 1

    print(f"{args.posts:,} posts  |  {args.input_tokens:,} input + {args.output_tokens:,} output tokens per post")
    print("GMI Cloud catalog estimates (USD)\n")
    for total, model in sorted(estimates):
        print(f"${total:>10.6f}  {model}")
    print("\nRead-only catalog request. No inference jobs submitted.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
