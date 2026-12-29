---
name: repo-consolidate
description: "Bring one Git repository to a single source of truth: check a handoff's claims, sync every machine's clone with GitHub, and land, archive or delete stale branches and worktrees. Not for reviewing a diff (code-review) or shipping one change."
---

# Repository consolidation

The end state is one branch on GitHub that holds all finished work, and one clean clone per machine that equals it. Everything else is either landed, archived where it can be restored, or deleted. Work in this order: verify, survey, classify, preserve, delete, land, prove. Never delete before the proof that nothing unique is lost.

## Before acting

- **Read-only until asked.** A review or a check deletes, merges and pushes nothing. Cleaning needs the owner's request.
- **A cleanup request covers merged work only.** Deleting a branch or worktree with commits that are on no merged pull request needs the owner's explicit choice. Ask once, with the options worked out and one recommended: archive then delete, delete part, or keep.
- **Scope is this repository.** Other repositories on the same machines have worktrees that belong to other sessions. Count them, report them, leave them.
- **Ignored files are not junk.** A clone can hold private records that Git ignores: exports, env files, accounting papers. `git ls-files --others --ignored --exclude-standard` lists them file by file. Never remove a clone or run a clean that would take them.
- **Never push an old branch to keep it.** Old snapshots often hold private records. Preserve them in a local bundle instead.
- **Find out what merging does.** Read the project's publishing notes. If merging publishes, the merge itself needs the owner's release approval.

## 1. Verify the handoff

Split the receipt into single claims and check each one yourself. Report three lists: confirmed, not checked, and contradicted.

- **Merged:** the pull request state is not enough. Compare the branch with what landed: `git diff --stat <branch> <merge commit>` must be empty.
- **Tested:** look for hosted checks on the pull request. Where there are none, rerun the project's own gate on the merged commit in a clean copy, in the background, and read its exit status and its last line.
- **Live claims:** rerun the read-only probes the project documents. Inspect a command before running it: no submissions, no sends, no receipts written into the repository.
- **Mail and messages:** count and date only. Keep contents out of the report.

## 2. Survey every machine

Run the survey on each machine in the owner's fleet record or inventory; if there is none, ask which machines to cover. Report any machine you cannot reach; never skip it silently. It prints every clone of the repository, with branch, uncommitted files, stashes, worktrees, commits behind `origin/main` and branches holding commits that are on no remote.

```sh
bash "$skill_dir/scripts/survey.sh" <owner>/<repo>
ssh -o BatchMode=yes <host> 'PATH=/opt/homebrew/bin:$PATH bash -s -- <owner>/<repo>' < "$skill_dir/scripts/survey.sh"
```

Set `skill_dir` to this skill's installed directory.

- **It changes nothing by default**, so its counts use each clone's last fetch. Add `--fetch` only when cleaning was requested: that runs `git fetch --prune origin`, which updates and removes remote-tracking refs and can add tags. It never removes a local tag.
- **Read its `coverage:` line.** It searches the home folder to depth 8, skips folders named `Library`, `node_modules`, `.Trash`, `.cache` and `.npm`, and counts paths it could not read. A clone outside that is not reported: widen with `--depth` or a second search root before calling a machine clean. Clones turn up in ignored state folders and tool caches.
- **It matches GitHub only**, by the address Git really contacts after any `insteadOf` rewrite. Pass `--host` for a repository kept elsewhere.

Also look for:

- **Stray clones** in evidence and scratch folders. A clean clone whose `HEAD` is on GitHub is junk; the logs beside it are evidence and stay.
- **Live sessions:** `lsof -a -d cwd | grep <repo folder>` on each machine. A worktree with a process in it is in use.
- **Deployed copies** on a server: compare checksums of installed files with the repository's tracked files. Report differences; change nothing there.

## 3. Classify every branch

Squash merges defeat `git branch --merged` and often `git cherry`. Use the pull request instead.

```sh
gh pr list --state all --limit 300 --json number,state,headRefName
gh pr view <n> --json state,mergedAt,commits --jq '.state, .mergedAt, .commits[-1].oid'
git rev-parse <branch>                              # must equal that last commit
```

The tip must be the last commit recorded on a pull request whose state is `MERGED`: that is the content that landed. Anything else on the branch goes to the content test below, including:

- a commit made or pushed after `mergedAt`, which was never merged even on the same branch name;
- an earlier commit of that pull request, because a later commit may have removed work before the merge.

| Finding | Class |
| --- | --- |
| Tip is the last commit recorded on a merged pull request | Merged. Safe to delete |
| Tip is an ancestor of a remote branch | A copy. Safe to delete locally |
| Any other tip, or no pull request | Unique until the content test says otherwise |

**Content test for a unique branch.** For each file the branch added or changed since its merge base, compare with `origin/main`: identical, a later form on main, once on main and removed there on purpose, or never on main. Only "never on main" and changes whose intent is missing from main count as unmerged work. A file that differs because main moved on is not missing work. Read the never-on-main files: they are either real unfinished work or private records.

Merging an old snapshot into main regresses main. "All branches merged" means every piece of still-wanted work is on main, not that every branch was merged.

## 4. Preserve, then delete

Before deleting anything unique, write a bundle and prove it restores.

```sh
git bundle create "$A/<name>.bundle" <refs...>
git bundle verify "$A/<name>.bundle"
git bundle list-heads "$A/<name>.bundle"          # must match the saved tip list
git clone --mirror "$A/<name>.bundle" "$T/r" && git -C "$T/r" fsck --no-dangling
```

Keep the bundle and a `branch-tips.txt` (`<full commit> <branch>` per line) in the private archive folder of the machine that held the branches. For merged branches the tip list alone is enough.

Then delete, most recoverable first:

1. For each worktree, list every ignored file first: `git -C <path> ls-files --others --ignored --exclude-standard`. Removal deletes them without a word. Use this file-by-file list, not `git status --ignored`, which shows an ignored folder as one line and hides what is inside it. Read the whole list, dependency and build folders included, for env files, keys, certificates, exports and evidence, and move those to the private archive before removing. Only what is left, and can be rebuilt, goes with the worktree.
2. `git worktree remove <path>` without `--force`. A refusal means uncommitted work: stop and look.
3. `git branch -D` for each classified branch.
4. `git push origin --delete` for remote branches, only for the ones the owner's choice covers.
5. Stray clones, after checking they are clean, hold no ignored files worth keeping, and their `HEAD` is on GitHub.

Deleting a branch does not purge its files from GitHub. Say so when a branch held private records; a purge is a separate, owner-approved job.

## 5. Land real work

For a branch with wanted, unmerged work:

1. Create a worktree on a new branch from it and merge `origin/main` into it. Resolve each conflict by reading both sides; where main already contains the branch's addition, take main's.
2. Run the project's gate on the exact commit. For interface changes, build it and look at the changed pages at desktop and phone width.
3. Update the project's handoff in the same pull request. If main will now carry work that is not published, write that any publish from main ships it, and name the commit to build a fix from in the meantime.
4. Rerun the gate after the last commit. Merge with `gh pr merge <n> --squash --match-head-commit <checked commit>`.
5. Confirm `git rev-parse HEAD^{tree}` on main equals the tree of the checked commit. Remove the worktree.

## Done when

| Request | Observed proof |
| --- | --- |
| Verify a handoff | Each claim listed as confirmed, not checked or contradicted, with the gate's exit status on the merged commit |
| Clean the machines | On every machine: `HEAD` equals `origin/main`, one branch, one worktree, no uncommitted files, no stash, ignored-file count unchanged, except items the owner kept or a live session holds, each listed with the reason |
| Land or retire the branches | `git ls-remote --heads origin` lists the agreed branches only, no open pull request, each bundle restore-tested and its location reported |
| Any of them | The final report names what was not checked, where the archives are, and what was left alone and why |

## Traps

- **zsh on the far side** does not split `$var` into words, so a branch list becomes one argument. Send the script to `bash -s` on standard input.
- **Homebrew over ssh** is not on `PATH`. Set it in the command.
- **Classifying on stale refs.** Before deleting, the clone must have been fetched with `--prune`, or a branch can look like a copy of a remote branch that is gone.
- **Merging before the review arrives.** Where pull requests get an automatic review, wait for its verdict before merging.
- **`git cherry` showing no `+`** means patch-identical commits exist on main, not that the branch tip is contained in a pull request. It supports deletion of a branch only together with the content test.
- **Fast-forwarding a stale clone** leaves ignored files alone, but compare the ignored-file count before and after.
- **A long gate** run in the foreground times out. Run it in the background, write its exit status to the log, and poll for that line.
