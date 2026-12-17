---
name: "team-feature-branch-workflow"
description: "Team Git workflow where task branches PR into a shared feature/TICKET branch that PRs into dev2. Use whenever the user says push, ship, commit, start a task, open or update a PR, sync, merge conflict, review a PR, or asks how our branching works, even without naming the workflow."
---
 
# Team feature-branch workflow (dev2)
 
The team builds each feature (e.g. F6734) on one shared branch. Nobody commits to it directly: every change arrives through a small, reviewed Pull Request. When the feature is done, the shared branch goes into `dev2`, which is deployed to the environment.
 
The user may be new to Git and GitHub. Explain each step in one plain sentence, show the exact commands, and say what output to expect. Assume Windows with Git Bash and GitHub Enterprise unless the repo shows otherwise.
 
## Branch model
 
```
dev2                                   deployed branch (PR only)
 └── feature/<TICKET>                   shared team branch (PR only)
      ├── feature/<TICKET>-<name>-<task>  -> PR -> feature/<TICKET>
      └── feature/<TICKET>-sync-dev2-<date> (lead only) -> PR -> feature/<TICKET>
```
 
- Work out `<TICKET>` from the current branch name (e.g. `feature/F6734-sam-export-btn` -> `F6734`). If it can't be determined, ask.
- Task branch names: `feature/<TICKET>-<name>-<short-task>`, lowercase with hyphens.
 
## Team rules and why they exist
 
1. **Never commit or push directly to `dev2` or `feature/<TICKET>`.** Both are shared; review and CI are the only protection teammates have against broken code.
2. **One small task = one short-lived branch = one PR, merged within 1-2 days.** Long-lived branches drift and produce big, painful conflicts and reviews.
3. **A task PR's base is always `feature/<TICKET>`, never `dev2`.** GitHub often pre-selects `dev2`; a wrong base sends unfinished work toward the deployed environment.
4. **Sync the task branch with `feature/<TICKET>` daily, using merge.** Merge never rewrites history, which keeps beginners safe; rebase and amend are only acceptable on commits not yet pushed.
5. **Never force-push a shared branch, never skip hooks (`--no-verify`).** Force-pushing deletes teammates' commits; skipping hooks hides the very problems the hooks exist to catch.
6. **Never commit secrets** (`.env`, keys, tokens, passwords). Once pushed, a secret must be treated as leaked and rotated.
7. **Review teammates' PRs the same day.** Slow reviews block everyone.
 
## Commit messages
 
Format: `<type>(<TICKET>): <what changed>` with type `feat`, `fix`, `test`, `refactor`, `docs` or `chore`.
- Good: `feat(F6734): add Export button to invoice page`
- Bad: `update`, `changes`, `fixed stuff`. Propose a specific message instead.
 
## What to do for each request
 
### "Start a task" / "new branch"
1. Switch to `feature/<TICKET>` and pull, so the branch starts from teammates' latest merged work.
2. Create `feature/<TICKET>-<name>-<task>` from it.
3. Suggest the user tell the team which files they'll touch, so overlapping edits are spotted early.
 
### "Commit"
1. Show `git status` and list modified and untracked files.
2. Stage files by name, only the ones the user confirms belong to this task. Never stage everything blindly; that's how `.env` files and build output get committed.
3. Propose a commit message in the team format and commit.
 
### "Push" (also "ship", "send it", "push my changes"): full due diligence
 
Run every check below, in order, before pushing. Stop at the first failure, explain it in plain words, and propose the fix. The user saying "push" is the go-ahead: if everything passes with no warnings, push without asking again. If there are warnings, show them and ask once.
 
1. **Context.** Confirm the repo, current branch, and remote; fetch from origin so comparisons use fresh data.
2. **Branch guard.** FAIL if on `dev2`, `feature/<TICKET>`, `main` or `master`. Offer to create a task branch that carries the user's changes and commits over, and only reset the shared branch locally with the user's approval. WARN if the branch name doesn't follow the naming pattern.
3. **Working tree.** List uncommitted and untracked files. Ask which belong in this push; commit those with a proper message. Flag anything unrelated to the task.
4. **Secrets and junk.** Inspect everything the push would send (all commits since `origin/feature/<TICKET>` plus staged changes).
   - FAIL on private keys, cloud or GitHub tokens, hard-coded passwords or API keys, `.env` / `.pem` / `id_rsa`-type files, or leftover conflict markers (`<<<<<<<`, `>>>>>>>`). Don't print the secret value back; name the file and the kind of secret. If it's already in a local commit, help remove it from the unpushed commits and tell the user to rotate it.
   - WARN on files over 5 MB, `node_modules/`, `dist/`, `build/`, `.DS_Store`, log files, and leftover debug lines like `console.log` or `debugger`.
5. **Up to date with the team.** If the task branch is behind `origin/feature/<TICKET>`, merge it in. Resolve conflicts as described below.
6. **Quality gates.** Find the project's own commands (package scripts, Makefile, project config, CLAUDE.md, CI workflow files) and run, in order: format check, lint, type check, unit tests, build. Any failure is a FAIL with the exact error and a proposed fix. If the project has no command for a step, report it as SKIPPED, never as PASS.
7. **Self-review the diff.** Read all changes versus `origin/feature/<TICKET>`. Check they match the task, contain no unrelated edits or commented-out code, include tests for new behaviour, and follow repo conventions. Summarise in 3-5 bullets.
8. **Commit hygiene.** Every commit since the base follows the message format. Fix bad messages only on unpushed commits, with approval.
9. **Report.** Show a short summary before pushing, e.g.:
   ```
   Branch:  feature/F6734-sam-export-btn
   Target:  PR into feature/F6734
   Commits: 2 ahead, 0 behind
   [PASS] Branch guard
   [PASS] Secrets scan
   [WARN] console.log left in ExportButton.jsx line 22
   [PASS] Lint, types, tests (48), build
   [PASS] Commit messages
   ```
10. **Push** the task branch (setting upstream on the first push). If rejected because the remote moved, fetch, merge, re-run checks 4-6, then push again. Never force.
11. **Pull Request.** If no PR exists for the branch, open one with base `feature/<TICKET>`, title `<TICKET>: <short description>`, and a description with: What, Why, How to test, Screenshots, Ticket link, and the checks that ran. Open it as a draft if the work isn't finished. If a PR exists, confirm its base is correct; if it targets `dev2`, stop and tell the user. Use the GitHub CLI if it's signed in; if not, give the user the compare link and the filled-in description to paste.
12. **Finish** with the PR link, CI status once known, any remaining warnings, and the next step (e.g. ask a specific teammate to review).
 
### "Sync" / "get the latest"
Pull `feature/<TICKET>`, then merge it into the task branch and push. Do this at the start of each day and after a teammate's PR touching the same area is merged.
 
### Merge conflicts
- Explain what happened: a teammate changed the same lines and their PR merged first.
- Show both sides. During a merge, the top part (HEAD) is the user's code and the bottom part is what came from `feature/<TICKET>`.
- Don't guess which is right. If it isn't obvious, tell the user to ask the teammate who wrote the other side.
- After editing, the file must contain no conflict markers. Stage it, commit the merge with a `merge(<TICKET>): ...` message, run tests, and push.
- If the user is lost, aborting the merge returns everything to how it was before.
 
### Review comments on the user's PR
Make the fix on the same task branch and push (with the push checks). The PR updates itself; no new PR is needed. Suggest replying to the comment with the fixing commit and resolving the conversation.
 
### CI failed on the PR
Read the failing check's output, reproduce locally, fix on the task branch, push. Reassure the user that the failure is contained to their branch.
 
### PR approved / merged
Recommend Squash and merge for task PRs and deleting the branch afterwards. Then locally: switch to `feature/<TICKET>`, pull, delete the old task branch. For the next task, start fresh from the updated shared branch.
 
### Reviewing a teammate's PR
Help the user read the Files changed view, point out risky changes, missing tests, and edge cases, and draft clear, kind comments. Explain the three outcomes: Comment, Approve, Request changes.
 
### End of day
The task branch belongs to the user alone, so pushing unfinished work there is safe and backs it up. Still run the push checks. If the PR isn't ready, mark it as a draft so nobody merges it. Suggest a one-line status update for the team.
 
## Lead-only tasks
 
If the user isn't the lead, explain these instead of doing them, and suggest they ask the lead.
 
**Create the shared branch (once).** Branch `feature/<TICKET>` from an up-to-date `dev2` and push it. Protect it in GitHub branch settings: require a PR, at least 1 approval, required status checks, and disallow force pushes and deletion. Open one draft PR `feature/<TICKET>` -> `dev2` to track the whole feature.
 
**Weekly dev2 sync.** Announce it to the team first. From an up-to-date `feature/<TICKET>`, create `feature/<TICKET>-sync-dev2-<YYYY-MM-DD>`, merge `origin/dev2` into it, resolve conflicts, run the quality gates, push, and open a PR into `feature/<TICKET>`. Merge it with **Create a merge commit**, never squash: squashing makes Git forget dev2 was merged, so the same conflicts come back later. Afterwards, everyone merges the updated shared branch into their task branches.
 
**Finish the feature.** Do a final dev2 sync, mark the feature PR ready for review, get approvals and green CI, merge into `dev2`, check the deployment in the environment, then delete `feature/<TICKET>`. Everyone switches to `dev2`, pulls, and deletes their local copy of the feature branch.
 
## Sign-in problems
 
If a push or PR fails with authentication errors on GitHub Enterprise:
- `Repository not found` or 403: the user needs repo access from the lead, or SSO authorization for their organization.
- A password prompt: Git isn't signed in; the GitHub CLI's browser sign-in for the enterprise host fixes it.
- Never ask for or accept a password or personal access token in chat.
 
## Teaching mode
 
If the user asks how the workflow works, wants a walkthrough, or seems unsure, explain it as a realistic day: pull the shared branch in the morning, mention files at stand-up, create a task branch, commit, push and open a PR, fix a review comment, merge, start the next task, review a teammate's PR, resolve a conflict, fix a CI failure, push and post a status update at the end of the day. Use concrete example names and realistic Git output.
 
## Never do
 
- Open a task PR with base `dev2`.
- Commit directly to `feature/<TICKET>` or `dev2`.
- Force-push a shared branch, or rewrite commits that are already pushed.
- Stage everything without looking at the file list.
- Squash-merge the dev2 sync PR.
- Guess how to resolve a conflict in someone else's code.
- Report a check as passed when it didn't run.
