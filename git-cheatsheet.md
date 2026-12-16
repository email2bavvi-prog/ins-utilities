# Git Cheat Sheet — Daily Commands

Works the same in the VS Code integrated terminal and Git Bash — both just run the regular `git` CLI.

---

## 1. Create a New Branch

| Step | Command | Example | What Happens |
|---|---|---|---|
| 1 | `git status` | `git status` | Confirms your current branch is clean (no uncommitted changes) before branching off. |
| 2 | `git checkout -b <branch-name>` | `git checkout -b feature/login-page` | Creates a new branch starting from your current commit, and switches you onto it. Nothing on `main` is affected. |
| 3 | `git push -u origin <branch-name>` | `git push -u origin feature/login-page` | Pushes the new branch to GitHub for the first time. `-u` links your local branch to the matching remote branch, so later `git push` / `git pull` on this branch work with no extra arguments. |

---

## 2. Pull Changes

| Step | Command | Example | What Happens |
|---|---|---|---|
| 1 | `git status` | `git status` | Checks you have no uncommitted local changes that could get overwritten or conflict. |
| 2 | `git pull` | `git pull` | Runs two steps internally: `git fetch` (downloads new commits from GitHub into your local copy of the remote branch, e.g. `origin/main`), then `git merge` (combines those new commits into your current branch). |
| 3 | resolve conflicts, then `git add <file>` and `git commit` | `git add index.js` then `git commit -m "resolve merge conflict"` | Only needed if you and someone else changed the same lines. Git pauses the merge and marks the conflicting sections in the file for you to fix by hand. |

---

## 3. Commit and Push Changes

| Step | Command | Example | What Happens |
|---|---|---|---|
| 1 | `git status` | `git status` | Shows which files are modified, staged, or untracked. |
| 2 | `git add <file>` (or `git add .` for everything) | `git add server.js` | Moves the chosen changes into the "staging area" — the snapshot that will become your next commit. |
| 3 | `git commit -m "message"` | `git commit -m "fix: handle null user session"` | Saves the staged snapshot permanently into your branch's history, with a message explaining why. |
| 4 | `git pull` | `git pull` | Pulls down any new commits from the remote first, so you're not pushing on top of outdated history. |
| 5 | `git push` | `git push` | Uploads your new commit(s) to GitHub, updating the remote branch to match yours. |

---

## 4. Switch to a Branch and Pull Changes

| Step | Command | Example | What Happens |
|---|---|---|---|
| 1 | `git status` | `git status` | Confirms your current branch has no uncommitted changes (switching branches with uncommitted work can block the switch or carry the changes over unexpectedly). |
| 2 | `git branch -a` | `git branch -a` | Lists all branches (local and remote) so you can confirm the exact name of the branch you want. |
| 3 | `git checkout <branch-name>` | `git checkout feature/login-page` | Switches your working folder to that branch's latest committed snapshot. |
| 4 | `git pull` | `git pull` | Downloads and merges in any commits made to that branch on GitHub since you last had it. |

---

### Quick Reference

| Command | Example | Meaning |
|---|---|---|
| `git status` | `git status` | What's changed, staged, or untracked right now |
| `git branch -a` | `git branch -a` | List all branches (local + remote) |
| `git checkout -b <name>` | `git checkout -b feature/login-page` | Create and switch to a new branch |
| `git checkout <name>` | `git checkout feature/login-page` | Switch to an existing branch |
| `git pull` | `git pull` | Fetch + merge latest remote changes into current branch |
| `git add <file>` | `git add server.js` | Stage a change for the next commit |
| `git commit -m "msg"` | `git commit -m "fix: handle null session"` | Save staged changes as a new commit |
| `git push` | `git push` | Upload local commits to the remote branch |
| `git push -u origin <name>` | `git push -u origin feature/login-page` | Push a new branch and link it to the remote (first time only) |
