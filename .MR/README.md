# Commit reports

The hook adds an editable Markdown report to a commit containing staged changes.
Commit reports live in `.MR/reports/` where anyone with a clone can read them.

## Enable the hook

On Windows, make sure the Python launcher (`py`) and VS Code's `code` command
are on PATH. From the root of the clone, run the following once.

```powershell
git config --local core.hooksPath .MR/hooks
```

If the clone already uses a custom hooks directory, integrate this hook there
so the existing hooks can keep running.

## Write a report

1. Stage the changes you want to commit.
2. Run `git commit` or `git commit -m "Short commit summary"`. VS Code opens a
   report showing the staged files.
3. Replace the title placeholder on the line directly below `# Change Report`.
   Fill in what changed, why, and how you verified it. Save and close the tab.
   Git stages the report as `_YYYYMMDD-HHMMSS-Title.md` and continues with the
   commit. The timestamp is UTC. With plain `git commit`, Git then opens the
   usual commit-message editor.
4. Run your usual `git push` to publish the commit with its report.

Closing the report without a title or with an unanswered section stops the
commit and keeps the
draft for the next attempt. If you cancel at the later commit-message step, the
next attempt reopens the staged report for review.

Stage changes with `git add` before committing. Git's `--no-verify` flag bypasses
the report hook for a commit. Keep the review diff out of the files you stage.
