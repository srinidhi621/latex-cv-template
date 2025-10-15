# Modern LaTeX CV Generator

Generate a polished, human-readable CV and an ATS-friendly PDF from one Markdown source. This repository bundles the Awesome-CV layout, parsing scripts, and an Overleaf-ready export so teammates can choose local or cloud compilation without forking the template.

## Key Capabilities
- Single source of truth: edit `my_cv.md` and keep headings like `# Contact`/`## Company`.
- Dual outputs: XeLaTeX human CV with photo + pdfLaTeX ATS variant.
- One-command Overleaf bundle: `./run.sh overleaf` prepares a zip with TeX, fonts, class file, and assets.

## Prerequisites (macOS example)
- Python 3.8+, Git, BasicTeX/TeX Live.
- Install fonts and LaTeX packages once:
  ```bash
  brew install --cask basictex font-inter font-source-sans-3 font-roboto font-fontawesome
  sudo tlmgr update --self
  sudo tlmgr install fontawesome6 roboto sourcesanspro collection-fontsrecommended \
       enumitem ragged2e ifmtarg xifthen etoolbox setspace xstring fontspec unicode-math \
       ucharcat tcolorbox parskip pgf environ trimspaces hyperref url tikzfill
  pip install -r requirements.txt
  ```

## Local Workflow
1. Clone and enter the project:
   ```bash
   git clone https://github.com/yourusername/latex-cv-template.git
   cd latex-cv-template
   ```
2. Paste/update your content in `my_cv.md`.
3. Drop a headshot named `profile.png` in the repo root (200×200 px recommended).
4. Run the pipeline:
   ```bash
   ./run.sh
   less build/human_cv.log
   ```
5. Collect PDFs in `output/` (`<name>_human.pdf` and `<name>_ats.pdf`).

## Overleaf Workflow
```bash
./run.sh overleaf          # Builds TeX and outputs output/overleaf_bundle.zip
```
- Upload the zip (or unpacked contents) to a new Overleaf project.
- Set `main.tex` as the master file.
- Choose `XeLaTeX` for `main.tex`; switch to `pdfLaTeX` whenever compiling `ats_cv.tex`.
- Re-run the export each time `my_cv.md` or assets change to keep Overleaf in sync.

## Sample Markdown
```markdown
# Contact
Name: Jane Doe
Title: Staff Engineer
Email: jane@example.com
Location: Austin, TX

# Summary
- Scale backends serving 1B+ req/day
- Lead platform teams across time zones

# Experience
## Acme Corp
Role: Senior Platform Engineer
Dates: Jan 2020 - Present
- Cut tail latency 35% by redesigning edge services
- Mentored five engineers through promotion

# Education
## State University
Program: B.S. Computer Science
Dates: 2012 - 2016
```

## Repository Layout
```
.
├── my_cv.md                 # Markdown source of truth
├── profile.png              # Production headshot (optional)
├── awesome-cv.cls           # Custom Awesome-CV class
├── scripts/build_cv.py      # Markdown → LaTeX generator
├── run.sh                   # Full pipeline + Overleaf export
├── build/                   # Generated TeX, logs, Overleaf bundle (ignored)
└── output/                  # Final PDFs and overleaf_bundle.zip
```

## Helpful Commands
- `python3 scripts/build_cv.py` — regenerate LaTeX without compiling PDFs.
- `python3 scripts/build_cv.py --export-overleaf` — generate LaTeX and Overleaf bundle without PDF compilation.
- `xelatex -output-directory build build/human_cv.tex` — debug the human CV only.
- `pdflatex -output-directory build build/ats_cv.tex` — refresh the ATS PDF.
- `./run.sh overleaf` — generate LaTeX, compile PDFs, and export Overleaf bundle.
- `./compile.sh file.tex` — compile a single LaTeX file (helper script for testing).

## Troubleshooting
- Inspect `build/human_cv.log` / `build/ats_cv.log` for overfull boxes or missing fonts.
- Ensure fonts referenced in `awesome-cv.cls` exist locally or inside the Overleaf bundle.
- Keep Awesome-CV headings intact so `scripts/build_cv.py` can map sections correctly.
- If using custom fonts, create a `fonts/` directory in the project root—it will be automatically included in the Overleaf bundle.

## License & Credits
- MIT licensed — see [LICENSE](LICENSE).
- Built on [Awesome-CV](https://github.com/posquit0/Awesome-CV) with ATS-friendly and typography tweaks tailored for this project.
