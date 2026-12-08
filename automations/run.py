#!/usr/bin/env python3
"""CLI entry point for proactive automations."""
from __future__ import annotations

import argparse
import json

from automations.config import Config
from automations.notifications import build_notifier
from automations.providers import build_provider
from automations.research_radar import record_feedback, set_topics
from automations.tasks import TASKS, run_task


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=TASKS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="preview on stdout without notifying or saving state")
    mode.add_argument("--topics", nargs="*", metavar="TOPIC", help="replace local research-radar topics (empty clears them)")
    mode.add_argument("--feedback", nargs=2, metavar=("ARXIV_ID", "read|skip"), help="record local paper feedback")
    parser.add_argument("--locale", choices=("en", "zh_cn"))
    args = parser.parse_args()
    preferences_only = args.topics is not None or args.feedback is not None
    if preferences_only and args.task != "research-radar":
        parser.error("--topics and --feedback are only available for research-radar")
    try:
        config = Config.from_env(dry_run=args.dry_run, locale=args.locale)
        if preferences_only:
            if args.topics is not None:
                set_topics(config.state_dir, args.topics)
            else:
                record_feedback(config.state_dir, *args.feedback)
            print(f"Updated {config.state_dir / 'research-preferences.json'}")
        else:
            provider = build_provider(config.provider, config.model)
            result = run_task(args.task, config, provider, build_notifier())
            print(json.dumps(result, indent=2))
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
