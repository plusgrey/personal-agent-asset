# Local assistant tasks

Three tasks share provider, state, and notification adapters. Use Python 3.11 or newer:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python -m automations.run research-radar --dry-run
python -m automations.run quant-interview --dry-run
python -m automations.run backtest-auditor --dry-run
```

## Research radar

Run the radar manually. It reads arXiv metadata from the last 14 days, then asks the configured model to choose up to three unseen papers. Each recommendation links to a retrieved paper and includes a reason, a limitation, and a next step. The radar rejects model outputs that cite IDs outside the retrieved candidates. It uses abstracts, not full-paper evidence.

```bash
python -m automations.run research-radar --topics 'market microstructure' 'agent evaluation'
python -m automations.run research-radar --dry-run --locale zh_cn
python -m automations.run research-radar --feedback 2402.03300 read
python -m automations.run research-radar --locale zh_cn
```

Replace the example ID with one from the digest. Use `read` for a topic you want to see more of or `skip` to suppress that ID and give the model a negative example. Feedback fetches only the selected paper's arXiv metadata; it does not call the model or send a notification. `--topics` replaces the saved topics, and running it with no values clears them. To go deeper, give the chosen arXiv link to the `arxiv-paper-reader` skill in your assistant.

`--dry-run` prints to the terminal without writing state or sending a Webhook, including when `NOTIFICATION_WEBHOOK_URL` is set. It is not offline: the radar still queries arXiv and can call the configured model. A run without `--dry-run` records the delivered paper IDs to avoid repeating them. The optional `ARXIV_SEARCH_QUERY` overrides the retrieval query; topics and feedback affect ranking, not retrieval.

## Configuration

Set values from `.env.example` in the shell; the program does not load `.env` files. The default provider is the official `anthropic` Python SDK, model `claude-opus-5-5`, with adaptive thinking. Set `AGENT_PROVIDER=command` and `EXTERNAL_AGENT_COMMAND='your command'` to use a local/external CLI; it receives the prompt on stdin and must print text on stdout. Recommendations send candidate abstracts and saved preferences to the configured provider.

The quant interview task generates question candidates and deduplicates them against its own automation state. It does not read or modify an external knowledge repository; review generated questions from stdout or your configured notification target before adding them.

State and `research-preferences.json` are stored outside the repository in `${XDG_STATE_HOME:-$HOME/.local/state}/personal-agent-asset/`. Set `AUTOMATION_STATE_DIR` to use a different directory. If you have state in the old `automations/state/` directory, move the JSON files to the new location to retain history. Stdout is the default notification target; `NOTIFICATION_WEBHOOK_URL` enables a generic JSON webhook for non-preview runs.

No task is triggered automatically by GitHub Actions. The existing workflow can be started explicitly via `workflow_dispatch` for `research-radar` or `backtest-auditor` and defaults to preview mode. It uses separate hosted state and does not use your local preferences.

## Checks

```bash
./scripts/validate.sh
python -m unittest discover -s tests -v
```
