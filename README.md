# Creator Budget

Compare what it would cost to draft hooks, captions, or scripts for a batch of short videos. Creator Budget reads current token rates in GMI Cloud’s model catalog. It only sends a read-only request and never submits inference jobs.

## Run it

Requires Python 3.10+ and a GMI Cloud API key for catalog access. Set `GMI_API_KEY` in your environment.

```sh
python3 creator_budget.py --posts 100 --input-tokens 400 --output-tokens 200
```

Token counts are per post. Repeat `--model` with exact GMI model IDs to compare other text models. Estimates use listed uncached token rates and any per-request fee. Actual token counts, discounts, and media charges may differ.

Built for creators planning content batches with [Outnumber](https://useoutnumber.com).

## Live catalog example

![Cost comparison from a live GMI model catalog read](demo.png)
