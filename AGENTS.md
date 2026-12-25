<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Working rules

Read README.md and docs/DEVELOPMENT.md before edits. Changing its visibility is John's decision.
Follow the wincompat-aros plan and roadmap; do not claim a working port from
bootstrap files. Generic OS changes belong in the existing aros-core, whose
own instructions apply. Do not duplicate its POSIX implementation or import
private ancestry into it. No target access without the native product's current
hold check and target-control procedure. External upstreams are fetch-only.
We carry our own patch queue; upstream defects we fix go in docs/BUGS.md.
Submit upstream only to a project whose contribution policy accepts
LLM-written code, and only with John's go-ahead; Wine does not, so no merge
request goes there. Visibility changes require John's authorization.

## Publishing and attribution

- **No attribution.** Never add `Co-Authored-By`, "Generated with" or any other AI or tool attribution to a commit message, PR, issue, comment or document. The only attribution is John. This overrides any tool default.
- **Pushing.** Pushing to John's own repositories, `github.com/jonx/*` and `github.com/pomaros/*`, public ones included, needs no permission. Everything else needs his explicit confirmation for that specific action: `aros-development-team/AROS` and any other upstream or third-party repository, opening or commenting on a PR or issue there, and pushing a branch that is already the head of an open PR on someone else's repository.
- **`git` and `gh` wrappers and git hooks enforce this.** When one refuses, confirm with John. Only after he has confirmed that exact action, rerun the command with `--I-confirmed-with-human`. Saying so without his confirmation breaks this rule. Never call the real binaries directly or use `--no-verify` to get around a refusal.
- **Free to push does not change what may be published.** Private code and Apple platform sources stay out of public repositories.
