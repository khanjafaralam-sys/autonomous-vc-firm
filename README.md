# Autonomous VC Firm

Seven AI agents review a startup pitch and give a yes or no. The language model runs on your own computer. The research is live.

| Agent | Job | Looks at |
|---|---|---|
| Financial auditor | Pulls out the valuation, the ask and the product | The pitch |
| Market researcher | Finds similar launched products | Hacker News launches |
| Technical engineer | Checks the claimed technology exists in public code | GitHub search |
| Social analyst | Finds what people say about the company | Hacker News comments |
| Risk director | Lists the red flags | All of the above |
| Memo writer | Writes the investment memo | All of the above |
| Managing partner | Decides yes or no | The memo |

## What I fixed

In the first version, the three research tools returned the same fixed sentences for every startup. A café-booking site was marked down for "combining blockchain and quantum computing", which it had never mentioned. The model also invented figures, such as a "-0.73 sentiment index".

- **The tools now do real searches.** Different startups get different evidence, with links.
- **Finding nothing is reported as finding nothing.** An unknown company is "unknown", not "unpopular". A failed search is reported as a failed search.
- **Every number in the memo is checked by plain code.** Any figure found in neither the pitch nor the research is listed under the report as probably invented.

## Run it

Install [Ollama](https://ollama.com), then:

```
ollama pull llama3.2
pip install -e .
streamlit run app.py
```

Or from the terminal, with your pitch in `startup_pitch.txt`: `vc_firm`

Set `VC_MODEL` and `VC_BASE_URL` to use a different model. Run the tests with `pip install -e .[dev]` and `pytest`.

## Limits

- Hacker News and GitHub lean towards software and the US. A good local business may not show up at all.
- The company name, category and technology terms are sent to those two sites as searches. The full pitch is only sent to your model.
- The number check catches invented figures, not invented claims in words.
- The automated tests use a scripted model. Output quality with Llama 3.2 has not been measured for this version.
- Llama 3.2 is a small model. Treat the verdict as a starting point for questions, not as investment advice.

Second version built with Claude Code as a coding partner.
