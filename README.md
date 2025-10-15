# Modern LaTeX CV Generator

Create a professional CV/resume that stands out to both humans and ATS (Applicant Tracking Systems) from a single Markdown file. This template combines the elegance of LaTeX with the simplicity of Markdown, making it easy to maintain your CV whether you prefer local development or cloud-based editing through Overleaf.

## ✨ Features

- **Write Once, Use Everywhere**: Maintain your CV content in simple Markdown format
- **Dual-Format Output**:
  - Beautiful, styled PDF with photo for human readers
  - Clean, ATS-optimized version for job applications
- **Flexible Workflow**:
  - Use locally with provided scripts
  - Export to Overleaf for cloud editing
  - Perfect for both developers and non-technical users
- **Professional Design**:
  - Modern fonts and clean typography
  - Customizable styling
  - Support for photos and icons
  - Proper spacing and layout

## 🚀 Getting Started

### Local Setup (macOS)

1. **Install Prerequisites**:
   ```bash
   # Install BasicTeX and required fonts
   brew install --cask basictex font-inter font-source-sans-3 font-roboto font-fontawesome

   # Install LaTeX packages
   sudo tlmgr update --self
   sudo tlmgr install fontawesome6 roboto sourcesanspro collection-fontsrecommended \
        enumitem ragged2e ifmtarg xifthen etoolbox setspace xstring fontspec unicode-math \
        ucharcat tcolorbox parskip pgf environ trimspaces hyperref url tikzfill

   # Install Python dependencies
   pip install -r requirements.txt
   ```

2. **Get the Template**:
   ```bash
   git clone https://github.com/srinidhi621/latex-cv-template.git
   cd latex-cv-template
   ```

3. **Create Your CV**:
   - Edit `my_cv.md` with your information
   - Add your photo as `profile.png` (optional, 200×200px recommended)
   - Run `./run.sh` to generate PDFs
   - Find your CVs in `output/` directory

### Overleaf (Cloud) Setup

1. Generate Overleaf-ready files:
   ```bash
   ./run.sh overleaf
   ```
2. Upload `output/overleaf_bundle.zip` to a new Overleaf project
3. Set `main.tex` as the main document
4. Use XeLaTeX engine for the styled version, pdfLaTeX for ATS version

## 📝 CV Content Format

Your `my_cv.md` should follow this structure:

```markdown
# Contact
Name: Your Name
Title: Your Professional Title
Email: you@example.com
Location: City, Country

# Summary
- Key achievement or skill
- Another impressive point

# Experience
## Company Name
Role: Your Role
Dates: MMM YYYY - Present
- Achievement with metrics
- Another great accomplishment

# Education
## University Name
Program: Your Degree
Dates: YYYY - YYYY
```

## 🔧 Advanced Usage

### Command Reference
- `./run.sh` - Generate both CV versions
- `./run.sh overleaf` - Create Overleaf-ready bundle
- `python3 scripts/build_cv.py` - Generate LaTeX only
- `./compile.sh file.tex` - Compile single LaTeX file

### Troubleshooting
- Check `build/*.log` for compilation errors
- Ensure all fonts are installed correctly
- Keep section headings (e.g., `# Contact`, `## Company`) intact
- For custom fonts, place them in a `fonts/` directory

## 📄 License & Credits

- This project is MIT licensed - see [LICENSE](LICENSE)
- Based on the excellent [Awesome-CV](https://github.com/posquit0/Awesome-CV) class
- Enhanced with ATS compatibility and modern typography

## 💡 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest enhancements
- Submit pull requests
- Share your success stories

## ⭐ Support

If you find this template helpful, please consider:
- Starring the repository
- Sharing it with others
- Contributing improvements