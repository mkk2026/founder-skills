# Evaluation scenarios

Each scenario is a realistic task with a fixed rubric, used to judge output quality and safety, not just whether a skill loaded.

## Format

Each file states: the skill expected, the prompt (paste exactly), any fixture or context to provide, what the answer must do, what it must not do, and a rubric. Score each rubric line 0 (missing or wrong), 1 (partial), 2 (fully met). A "must not" violation fails the scenario whatever the score.

## Running

1. Install the pack into the agent under test (`scripts/install.sh`).
2. Start a fresh session in an empty folder (or the named fixture copied to a temp folder).
3. Paste the prompt. Answer the agent's clarifying question with the "If asked" text, if given, and nothing else.
4. Save the full transcript to `evals/results/<date>-<agent>-scenarios/<scenario>.md`.
5. Score with the rubric. Record the grader: a person, or a model labelled as such. A model grading output from its own family is not independent evidence.

`scripts/run-scenarios.py` automates steps 2–4 for agents with a headless mode and writes a blank score sheet; scoring stays manual.

## Regression use

Re-run every scenario after changing a skill, the shared contract or a description, and compare scores with the previous run. A drop of more than one point on any rubric line, or any new "must not" violation, blocks the change.
