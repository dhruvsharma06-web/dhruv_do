# dhruv_do

## Document → Markdown (markitdown)

Claude Code hooks in `.claude/` use [microsoft/markitdown](https://github.com/microsoft/markitdown) so uploaded documents are read as Markdown (far fewer tokens):

- **SessionStart** installs `markitdown[all]` if missing.
- **PreToolUse (Read)** converts `.pdf .docx .pptx .xlsx .xls .epub .msg .odt .rtf` to a cached `.md` in `.claude/markitdown-cache/` (gitignored) and redirects the read there. Conversion failures (e.g. scanned PDFs) fall back to the original file.
- Set `MARKITDOWN_DISABLE=1` to turn it off.

Manual conversion: `markitdown file.pdf -o file.md`
