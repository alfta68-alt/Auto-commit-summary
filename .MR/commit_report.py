"""Draft a Markdown report for the current staged changes."""

import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


REPORT_DIR = ".MR/reports"
REPORT_PATH = re.compile(
    r"\.MR/reports/(?:_(?P<timestamp>\d{8}-\d{6})-.+|commit-\d{8}T\d{6}Z-[0-9a-f]{8})\.md"
)
REPORT_HEADING = "# Change Report"
TITLE_PLACEHOLDER = "<Enter the report title here>"
STAGED_HEADING = "\n## Staged files\n"
PROMPTS = ("What changed?", "Why?", "How was it verified?")
TEMPLATE = f"{REPORT_HEADING}\n{TITLE_PLACEHOLDER}\n\n" + "\n".join(
    f"## {prompt}\n" for prompt in PROMPTS
)


def git(*args):
    result = subprocess.run(
        ["git", *args], check=True, stdout=subprocess.PIPE,
        encoding="utf-8", errors="replace",
    )
    return result.stdout


def prepare_draft(text):
    heading, _, body = text.partition("\n")
    title = body.partition("\n")[0]
    if heading.casefold() == REPORT_HEADING.casefold() and (not title.strip() or title.startswith("## ")):
        return f"{REPORT_HEADING}\n{TITLE_PLACEHOLDER}\n{body}"
    return text


def filename_title(text):
    heading, title, *_ = (text + "\n").split("\n", 2)
    title = title.strip()
    if heading != REPORT_HEADING or not title or title == TITLE_PLACEHOLDER or title.startswith("#"):
        return ""
    safe_title = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", title)
    return safe_title.encode("utf-8")[:120].decode("utf-8", errors="ignore").strip(" .-")


def report_is_complete(text):
    sections = re.split(r"^## (.+)$", text, flags=re.MULTILINE)
    answers = dict(zip(sections[1::2], sections[2::2]))
    return all(answers.get(prompt, "").strip() for prompt in PROMPTS)


def main():
    # Git uses a temporary index for a commit with an explicit path list.
    index_name = Path(os.environ.get("GIT_INDEX_FILE", "")).name
    if index_name.startswith("next-index-"):
        raise ValueError("Stage the intended files first, then run git commit without paths.")

    staged = git("diff", "--cached", "--name-status", "--", ".", f":(exclude){REPORT_DIR}/")
    if not staged:
        return

    additions = git("diff", "--cached", "--name-only", "--diff-filter=A", "-z", "--", REPORT_DIR)
    pending = [name for name in additions.split("\0") if REPORT_PATH.fullmatch(name)]
    if len(pending) > 1:
        raise ValueError("Multiple new commit reports are staged. Keep only the report for this commit staged.")

    draft = Path(git("rev-parse", "--git-path", "mr-report-draft.md").rstrip("\n"))
    if draft.is_file():
        previous = draft.read_text(encoding="utf-8")
    elif pending:
        previous = git("show", f":{pending[0]}")
    else:
        previous = TEMPLATE

    # Refresh the staged-file list while preserving the contributor's answers.
    text = prepare_draft(previous).partition(STAGED_HEADING)[0].rstrip()
    file_list = "".join(f"    {line}\n" for line in staged.splitlines())
    draft.write_text(f"{text}\n{STAGED_HEADING}\n{file_list}", encoding="utf-8")

    staged_tree = git("write-tree")
    subprocess.run(
        ["sh", "-c", 'code --wait "$1"', "commit-report", draft.resolve().as_posix()],
        check=True,
    )
    text = draft.read_text(encoding="utf-8-sig")
    title = filename_title(text)
    if not title:
        raise ValueError(f"Enter a title directly below {REPORT_HEADING}. Draft saved at {draft}.")
    if not report_is_complete(text.partition(STAGED_HEADING)[0]):
        raise ValueError(f"Fill in all three report sections and retry. Draft saved at {draft}.")
    if git("write-tree") != staged_tree:
        raise ValueError(f"The staged files changed while editing. Review them and retry. Draft saved at {draft}.")

    previous_report = pending[0] if pending else None
    timestamp = REPORT_PATH.fullmatch(previous_report)["timestamp"] if previous_report else None
    timestamp = timestamp or datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    report = Path(REPORT_DIR) / f"_{timestamp}-{title}.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    # Keep the original timestamp on retry, even when the title changes.
    if previous_report and previous_report != report.as_posix():
        git("mv", "--", previous_report, report.as_posix())
    with report.open("w" if pending else "x", encoding="utf-8", newline="\n") as output:
        output.write(text)
    git("add", "--", report.as_posix())
    draft.unlink()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Commit report: {error}", file=sys.stderr)
        sys.exit(1)
