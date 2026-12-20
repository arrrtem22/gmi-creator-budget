# Hook Lab

Turn a creator brief into five short-form video hooks. Each comes with a spoken opener and a first shot you can film. One request runs on [GMI Cloud](https://www.gmicloud.ai/).

## Run it

Requires Python 3.10+ and a [GMI Cloud inference key](https://console.gmicloud.ai/). Set `GMI_API_KEY` in your environment; the script uses it only for the GMI endpoint.

```sh
python3 hook_lab.py brief.txt
```

Replace `brief.txt` with your product, audience, and video goal. Add `--json` for structured output, model ID, and usage. The default model is `google/gemini-3.5-flash-lite`.

The included example is for [Outnumber](https://useoutnumber.com). Use Hook Lab for the opener, then take the idea into your social publishing workflow.
