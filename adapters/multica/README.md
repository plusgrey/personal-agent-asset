# Multica Adapter

The workflow definitions are standard Agent Skills, not Multica-specific agent prompts. Start with one Personal Assistant agent and attach all three skills. Split them across specialists only when a real workflow benefits from a handoff.

| Skill | Use it for | Expected handoff |
| --- | --- | --- |
| `coding` | Build or fix software in an assigned workspace | Changed files, run instructions, and verification |
| `researching` | Compare options, investigate a question, or test a hypothesis | Decision, evidence, uncertainty, and next check |
| `organizing` | Triage daily tasks, coordinate logistics, or draft a reply | Prioritized actions, owners, and approvals still needed |

## Import and Attach

1. In Multica, create an agent on a connected runtime with an authenticated provider. This repository does not provision a runtime or create agents.
2. In [Workspace Skills](https://multica.ai/docs/skills), select **New skill > Import from local** and choose each skill folder under [`skills/en`](../../skills/en) or [`skills/zh_cn`](../../skills/zh_cn). Choose one locale because the variants use the same skill IDs.
3. Use **Add to agent** to attach `coding`, `researching`, and `organizing`. Use a separate agent per skill if you want to assign issues to specialists. Give each issue the goal, inputs, acceptance checks, and what external actions are authorized.

For CLI import, generate the three local bundles first:

```bash
python3 adapters/multica/export.py --lang en --output /tmp/personal-assistant-skills
```

The exporter packages only each workflow's self-contained `SKILL.md`. It does not call Multica or overwrite an existing bundle. To upload a bundle, confirm the active Multica workspace and explicitly run, for example:

```bash
multica skill import --file /tmp/personal-assistant-skills/coding.skill
```

Repeat for the other two bundles, then attach them as above. Local folder and archive imports are snapshots; re-import when the repository version changes. Other orchestrators can use the same Markdown files as their skills or task instructions.

## First Run

Manually assign an issue: “Compare CSV and SQLite for a local spending tracker, build a minimal importer, test duplicate handling, and draft a setup checklist. Do not deploy or push.” Look for an evidence-backed decision from Researching, a tested artifact from Coding, and an actionable checklist from Organizing. Check the run's **Context received** view if a skill appears to be missing.

For a follow-on issue, carry over the decision, evidence or file path, next action, and any outstanding approval. Do not include account credentials or personal records in the handoff. Skill instructions do not replace runtime permissions; grant access only to what the task needs. No Git triggers, Multica Autopilots, or workspace mutations are enabled by this adapter.
