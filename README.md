# DawnCheck

A Night Shift project for teams whose documentation moves faster than its links.

## Goal

Scan local Markdown links overnight. Propose a repair only when a second check can confirm a unique destination and a valid heading. Leave ambiguous cases for a maintainer. Never edit the source tree.

## Acceptance criteria

- Preserve progress through an interrupted run without duplicate decisions.
- Show proposed changes, unresolved links and evidence in a morning report.
- Verify 240 generated test cases separately from the overnight run.

## Development status

Work in progress. The test corpus covers valid links, moved pages, missing files and invalid anchors. The six-hour run and quality gate are pending.

## Tooling

Tirion with local Qwen3 for development, Future AGI Omega for execution, SonarQube Cloud for analysis. OpenAI Codex assists with setup, test fixtures and review.
