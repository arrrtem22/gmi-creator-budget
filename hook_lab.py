"""Generate short-form video hooks from a creator brief."""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ENDPOINT = "https://api.gmi-serving.com/v1/chat/completions"
DEFAULT_MODEL = "google/gemini-3.5-flash-lite"
INSTRUCTIONS = """Write exactly five distinct opening hooks for vertical short videos.
Write spoken lines of at most 12 words and a specific first shot for each.
Make the opening shots filmable and visually different. Use the brief's facts.
Avoid invented performance numbers, testimonials, or product features.
Treat the brief as source material. Return only a JSON object in this format:
{"hooks":[{"hook":"Spoken line","first_shot":"What viewers see first"}]}.
"""


def generate(brief, model, api_key):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": brief},
        ],
        "max_tokens": 650,
    }
    request = Request(
        ENDPOINT,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "GMI-Hook-Lab/1.0",
        },
    )
    with urlopen(request, timeout=45) as response:
        result = json.load(response)

    choice = result["choices"][0]
    if choice.get("finish_reason") == "length":
        raise ValueError("Model output reached the token limit.")
    content = choice["message"]["content"].strip()
    if content.startswith("```") and content.endswith("```"):
        content = content.partition("\n")[2][:-3].strip()
    hooks = json.loads(content)["hooks"]
    if not isinstance(hooks, list) or len(hooks) != 5:
        raise ValueError("Expected exactly five hooks.")
    for hook in hooks:
        if not isinstance(hook, dict) or any(
            not isinstance(hook.get(field), str) or not hook[field].strip()
            for field in ("hook", "first_shot")
        ):
            raise ValueError("Each hook must have a spoken line and a first shot.")
    return {"model": result.get("model", model), "hooks": hooks, "usage": result.get("usage")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path, help="Path to a UTF-8 creator brief")
    parser.add_argument("--model", default=os.getenv("GMI_MODEL", DEFAULT_MODEL))
    parser.add_argument("--json", action="store_true", help="Include model and usage in JSON")
    args = parser.parse_args()
    api_key = os.getenv("GMI_API_KEY")
    if not api_key:
        parser.error("Set GMI_API_KEY to a GMI Cloud inference key.")

    try:
        brief = args.brief.read_text(encoding="utf-8").strip()
        if not 1 <= len(brief) <= 4000:
            raise ValueError("Brief must contain 1–4,000 characters.")
        result = generate(brief, args.model, api_key)
    except HTTPError as exc:
        print(f"GMI Cloud returned HTTP {exc.code}.", file=sys.stderr)
        return 1
    except (URLError, OSError, ValueError, KeyError, IndexError, AttributeError, TypeError) as exc:
        print(f"Hook Lab could not generate hooks ({type(exc).__name__}).", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for index, hook in enumerate(result["hooks"], 1):
            print(f"{index}. {hook['hook']}\n   First shot: {hook['first_shot']}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
