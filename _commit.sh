#!/bin/bash
cd /mnt/e/KLTN || exit 1
exec > /mnt/e/KLTN/_commit.log 2>&1
echo START
git add docs/paper_draft_lncs.tex docs/paper_draft_lncs.bib docs/paper_draft_lncs.pdf
echo paper_add_exit=$?
git commit -m "docs(paper): add LNCS manuscript draft"
echo paper_commit_exit=$?
git add -A
echo rest_add_exit=$?
git commit -m "chore(eval): refresh llm cache and update eval summaries"
echo rest_commit_exit=$?
git -c core.pager=cat log --oneline -4
git diff --cached --stat
git ls-files --others --exclude-standard
echo SCRIPT_DONE
