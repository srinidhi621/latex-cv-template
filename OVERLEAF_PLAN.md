# Overleaf Integration Plan

This document outlines how to use this CV template with Overleaf.com for final PDF generation.

## Overview

We will keep a single codebase. Contributors manage content in `my_cv.md`, generate LaTeX locally with the existing scripts, and use a scripted “Overleaf export” step that assembles a ready-to-upload bundle. Overleaf then handles final compilation without asking users to maintain a forked template.

## Workflow

1. **Local Setup & Content Creation**
   - Install required dependencies (Python, etc.)
   - Edit CV content in `my_cv.md`
   - Run build script to generate LaTeX files

2. **Overleaf Export**
   - Run a dedicated export command (planned: `./run.sh overleaf` or `python3 scripts/build_cv.py --export-overleaf`)
   - Command creates `build/overleaf_bundle/` containing:
     - `main.tex` (copy of human CV; XeLaTeX target)
     - `ats_cv.tex` (pdfLaTeX target)
     - `awesome-cv.cls`
     - `profile.png`
     - `fonts/` subtree with required font files
   - Bundle is zipped to `output/overleaf_bundle.zip`

3. **Overleaf Upload**
   - Create new Overleaf project
   - Upload the bundle (drag `overleaf_bundle.zip` or its contents)
   - Configure build engine and compile

## Required Files for Overleaf

Export step ensures the bundle includes:
- `main.tex` — human CV (XeLaTeX)
- `ats_cv.tex` — ATS version (pdfLaTeX)
- `awesome-cv.cls`
- `profile.png` (if present)
- `fonts/` directory referenced by `\fontdir`
- Optional assets referenced in the generated TeX

## Steps for Users

1. **Local Preparation**
   ```bash
   # Clone the repository
   git clone <repo-url>
   cd latex-cv-template
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Edit your CV
   edit my_cv.md
   
   # Generate LaTeX files and Overleaf bundle
   ./run.sh              # validates pipeline locally
   ./run.sh overleaf     # proposed export command
   ```

2. **Overleaf Setup**
   - Create new project on Overleaf
   - Upload contents of `output/overleaf_bundle.zip`
   - Set main document to `main.tex`
   - In the compiler dropdown, choose `XeLaTeX` for `main.tex`; use `pdfLaTeX` only when compiling `ats_cv.tex`
   - Click "Recompile"

## Advantages of This Approach

1. **Content Management**
   - Keep using markdown for content
   - Version control friendly
   - Easy to maintain and update

2. **Compilation Flexibility**
   - Use local compilation for quick testing
   - Use Overleaf for final version
   - Share CV via Overleaf link

3. **No Double Maintenance**
   - Single source of truth (markdown)
   - No forked or duplicated repositories
   - Consistent output across platforms

## Troubleshooting

### Common Issues

1. **Font Issues in Overleaf**
   - Export step packages required fonts into `fonts/`
   - If Overleaf logs missing font errors, confirm bundle includes the font files and paths

2. **Package Missing**
   - Most required packages are available in Overleaf
   - Check Overleaf's package list if you get errors

3. **Compilation Errors**
   - Clear Overleaf cache and recompile
   - Inspect `main.log`/`ats_cv.log` for missing assets or incorrect engine selection
   - Re-run export to ensure bundle is consistent with local source

## Future Improvements

1. **Build Script Enhancement**
   - Implement `--export-overleaf` flag in `build_cv.py` or wrapper in `run.sh`
   - Script flattening/renaming to guarantee Overleaf expectations
   - Automate zip creation and checksum output for reproducibility

2. **Documentation**
   - Update README with Overleaf export instructions
   - Add screenshots of Overleaf compiler settings
   - Document troubleshooting based on common Overleaf log messages

## Notes

- Overleaf's free tier can run XeLaTeX and pdfLaTeX; choose the engine per file.
- Local compilation (`./run.sh`) remains the validation gate before exporting.
- Treat `output/overleaf_bundle.zip` as disposable build artifact; regenerate after any content or template change.
