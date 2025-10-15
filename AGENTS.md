# Repository Guidelines

## Project Structure & Module Organization
- Canonical CV content lives in `my_cv.md`; preserve all Awesome-CV headings so `scripts/build_cv.py` can map sections like `# Contact` and `## Company`.
- Generated TeX falls under `build/`; treat everything there as disposable cache. Finished PDFs belong in `output/` and should remain limited to the current `human_cv.pdf` and `ats_cv.pdf`.
- Update reusable LaTeX helpers in `awesome-cv.cls`. Keep per-entry markdown fragments in `sections/` only when sharing content across pages.
- Use `profile.png` for the production headshot. Keep `photo.png` experimental and ensure it never leaks into exports.

## Build, Test, and Development Commands
- `./run.sh` regenerates LaTeX, runs `xelatex` twice for the human CV, `pdflatex` once for the ATS version, and refreshes `output/`.
- `python3 scripts/build_cv.py` performs a fast structural check; inspect `build/human_cv.tex` or `build/ats_cv.tex` afterward before compiling.
- `xelatex -output-directory build build/human_cv.tex` isolates Awesome-CV rendering issues.
- `pdflatex -output-directory build build/ats_cv.tex` rebuilds just the ATS artifact.

## Coding Style & Naming Conventions
- Keep Python code in the standard library, use snake_case, and add brief intent comments when logic is non-obvious.
- Markdown headings must stay ordered and minimal; avoid inline HTML unless essential.
- Store reusable LaTeX macros in `awesome-cv.cls` and reference them from generated templates.
- Shell scripts remain POSIX-compatible and should call explicit paths (e.g., `build/human_cv.tex`).

## Testing Guidelines
- Always run `./run.sh`; confirm it exits cleanly and that `output/human_cv.pdf` and `output/ats_cv.pdf` show fresh timestamps.
- Review `build/human_cv.log` and `build/ats_cv.log` for overfull boxes, missing glyphs, or package errors; resolve warnings before publishing.
- When adjusting `build_cv.py`, prototype with a temporary stub function, assert on parsed fields, then delete the scaffold.

## Commit & Pull Request Guidelines
- Use Conventional Commit prefixes (`feat:`, `fix:`, `docs:`, `chore:`) and scope each commit to a single logical change.
- PR descriptions must list surfaces touched (markdown, scripts, templates), link related issues, and detail new dependencies in `requirements.txt`.
- Summarize PDF diffs or visual changes and note any environment or LaTeX package updates so reviewers can reproduce the pipeline.

## Assets & Outputs
- Never commit files from `build/`; treat the directory as a cache.
- Keep `output/` clean—retain only the current human and ATS PDFs.
- Remove stray assets or draft exports before opening a PR to preserve a tidy review surface.
