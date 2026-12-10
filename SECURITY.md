# Security

## Reporting a vulnerability

Please report privately, not in a public issue. Use the repository's private vulnerability reporting ("Report a vulnerability" under the Security tab). Include what you found, how to reproduce it and the impact. We aim to acknowledge within 7 days.

## What counts

- A script (`install.sh`, `uninstall.sh`, `validate.py`, the runners) that can delete, overwrite or expose files outside what it documents.
- Skill instructions that lead an agent to take an R2 or R3 action (send, spend, deploy, publish, delete, change permissions) without explicit approval, or to leak secrets or context files.
- Prompt-injection paths: content a skill tells the agent to read that could redirect it.
- Credentials or private data committed to the repository.

## Design safeguards

- Every skill follows `shared/operating-contract.md`: outward-facing or irreversible actions need the user's explicit approval in the current conversation.
- Skills contain no company data; private context stays in user-owned, git-ignored files.
- `install.sh` never overwrites without `--force` and backs up first; `uninstall.sh` removes only folders it installed.
- `validate.py` scans for credential-shaped strings and for terms from a private list.

The skills support decisions; they are not a security audit. Have critical systems reviewed by qualified people.
