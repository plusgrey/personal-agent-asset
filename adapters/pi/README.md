# Personal Assistant on Pi

Use [Pi](https://pi.dev/docs/latest) as the runtime for this repository's portable Agent Skills. The same assistant can switch across GPT, Claude, Gemini, and DeepSeek without changing its skills. Nothing here requires a scheduler or an orchestration service.

## Start a Session

Install Pi and make sure `pi` is on `PATH`. From this repository:

```bash
./scripts/pi-assistant.sh -- --no-session
```

Inside Pi, use `/login` to connect a provider, `/model` to choose a model, and `/skill:assistant` to start a task. For example: `/skill:assistant Inspect this repository, identify one useful next change, and draft a verification checklist. Do not edit files.`

The launcher selects one locale (`--lang en` or `--lang zh_cn`) and uses the working directory you launched it from. Use its absolute path to work in another checkout. The default tool list is `read,grep,find,ls`; `--work` adds `edit,write,bash` for tasks that need implementation or benchmarks. Default flags turn off discovered skills, extensions, and MCP, and explicitly load this repository's skills. Arguments after `--` go to Pi, so only pass options you trust.

**Tool selection is not a sandbox.** Pi's readers can reach files accessible to the process, and its shell can run with your account's permissions. Use a sandbox or container before giving Pi shell access to unfamiliar code, and do not mount unrelated credentials or personal files. The default tools can review local sources; live literature search requires a separately configured retrieval tool or approved shell access. Pi still uses its own credentials and settings. It saves transcripts by default; `--no-session` avoids persisting that conversation locally.

## Choose a Model

| Goal | Provider in Pi | How to connect |
| --- | --- | --- |
| Claude | `anthropic` or `github-copilot` | Set `ANTHROPIC_API_KEY` or use `/login` with an API key. Pi's [subscription list](https://pi.dev/docs/latest/subscriptions) does not include Claude Pro/Max; `/login github-copilot` exposes Claude models included in your Copilot plan. |
| GPT via an eligible ChatGPT plan | `openai-codex` or `openai` | `/login openai-codex` for the Codex service and plan limits. Pi also documents a separate **Sign in with ChatGPT** option under `/login openai`, with a different model catalog. |
| GPT via the OpenAI API | `openai` | Set `OPENAI_API_KEY` or use the API-key option in `/login`. Usage is billed to your API account. |
| Gemini | `google-ai-ultra` or `google` | `/login google-ai-ultra` for an eligible Google AI Ultra plan, or set `GEMINI_API_KEY` / `/login` API key for direct Gemini API access. |
| DeepSeek | `deepseek` | Set `DEEPSEEK_API_KEY` or use the API-key option in `/login`. |
| Multi-model subscription | `opencode-go` | Create an OpenCode Go workspace key and run `/login opencode-go` (or set `OPENCODE_API_KEY`). Check the workspace catalog and privacy region settings for included models such as DeepSeek, Gemini, and Claude Haiku. |

You can also authenticate outside an interactive session with `pi auth login <provider>` and verify readiness with `pi auth check --provider <provider>`. Use `/model` or `pi --list-models` to inspect available models, or pass `-- --model provider/model-id` to the launcher. Do not put keys in this repository or pass them as command-line arguments.

## GPT in Pi Versus Codex

Using Pi's `openai-codex` provider connects to the Codex model service; it does not run the Codex harness. Even with the same model ID and reasoning effort, the harness supplies the instructions, tool interface, context, and session behavior, so tool use and results can differ. Pi gives you control over those pieces through [extensions and the SDK](https://pi.dev/docs/latest/sdk). [Codex](https://developers.openai.com/codex/cli/features) provides a ready-made coding workflow, including [sandboxing and approvals](https://developers.openai.com/codex/agent-approvals-security). Compare them on the same task and checkout, with the same available model, before drawing conclusions about quality or cost.

## Install Across Projects

```bash
./install.sh --dry-run pi
./install.sh pi
```

The optional installer links the selected skills and `AGENTS.md` into `~/.pi/agent`, or the directory set by `PI_CODING_AGENT_DIR`. Rerun it after a skill rename or removal to add current skills and prune obsolete links made by this repo. It leaves Pi's credentials, settings, and extensions untouched. Existing unmanaged files at the exact destinations are backed up by the shared installer. Use `./install.sh --uninstall pi` to remove this repo's links, including obsolete skill links. Plain `pi` uses the normal resource discovery of your active Pi configuration.
