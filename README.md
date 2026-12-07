# Auto-commit-summary

Auto-commit-summary is a Git hook that opens a Markdown report in VS Code when
you commit staged changes. Clone the tool once and enable it in each project
where you want reports. Each project tracks its own reports in `.MR/reports/`.

## Install on Windows

You need Git for Windows, Python 3 with the `py` launcher, and VS Code with the
`code` command on PATH.

1. Open PowerShell in the folder where you want to keep the shared clone.

   ```powershell
   git clone https://github.com/alfta68-alt/Auto-commit-summary.git
   cd Auto-commit-summary
   ```

2. Run the installer once for each project. Replace the example path with
   the project folder.

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\install.ps1 -Repository 'C:\path\to\your-project'
   ```

   `RemoteSigned` applies only to the PowerShell process running the installer.

The installer sets each project's local `core.hooksPath` to the shared clone's
`.MR/hooks` directory. Keep the clone at the same path. If you move it, remove
the old setting in each project and run the installer from the new location.

### Projects with existing hooks

Git uses one hooks directory per repository. If a project already has a
custom hooks path or hooks installed, keep that setup and add a call to the
shared report hook from its existing `pre-commit` hook or hook manager. For
example, in a shell hook:

```sh
"C:/path/to/Auto-commit-summary/.MR/hooks/pre-commit" || exit $?
```

This keeps the report hook's ability to stop a commit when the report needs
more work.

## Write a report

1. Stage changes with `git add`.
2. Run `git commit` or `git commit -m "Short commit summary"`. VS Code opens
   a draft that lists the staged files.
3. Replace the title placeholder directly below `# Change Report`. Fill in
   what changed, why, and how you verified it. Save and close the editor tab.
   Git stages the report as `_YYYYMMDD-HHMMSS-Title.md` using a UTC timestamp.
   With plain `git commit`, Git then opens the usual commit-message editor.
4. Push as usual to share the commit and its report.

If you close an incomplete report, the hook stops the commit and keeps the
draft for your next attempt. If you cancel at the commit-message step, the
next attempt reopens the staged report. Use `git commit --no-verify` to skip
the hook for one commit.

## Update or disable

Run `git pull` in the shared clone to update the hook for every enabled
project.

To disable commit reports in a project configured by the installer, run:

```powershell
git -C 'C:\path\to\project-one' config --local --unset core.hooksPath
```

If you integrated the tool into an existing hook, remove the call from that
hook instead.
