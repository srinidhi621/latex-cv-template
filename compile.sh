#!/bin/bash

# LaTeX Compilation Helper Script
# Usage: ./compile.sh [filename.tex]

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if LaTeX is installed
if ! command -v pdflatex &> /dev/null; then
    echo -e "${RED}Error: pdflatex not found${NC}"
    echo "Please install BasicTeX first:"
    echo "  brew install --cask basictex"
    echo "  eval \"\$(/usr/libexec/path_helper)\""
    exit 1
fi

# Get the input file
if [ -z "$1" ]; then
    TEX_FILE="test.tex"
    echo -e "${YELLOW}No file specified, using test.tex${NC}"
else
    TEX_FILE="$1"
fi

# Check if file exists
if [ ! -f "$TEX_FILE" ]; then
    echo -e "${RED}Error: File '$TEX_FILE' not found${NC}"
    exit 1
fi

# Compile the document
echo -e "${GREEN}Compiling $TEX_FILE...${NC}"
pdflatex -interaction=nonstopmode "$TEX_FILE"

# Check if compilation was successful
if [ $? -eq 0 ]; then
    BASENAME="${TEX_FILE%.tex}"
    echo -e "${GREEN}✓ Success! PDF created: ${BASENAME}.pdf${NC}"
    
    # Clean up auxiliary files
    rm -f "${BASENAME}.aux" "${BASENAME}.log" "${BASENAME}.out"
    echo -e "${GREEN}✓ Cleaned up auxiliary files${NC}"
    
    # Open the PDF if on macOS
    if [[ "$OSTYPE" == "darwin"* ]]; then
        open "${BASENAME}.pdf"
    fi
else
    echo -e "${RED}✗ Compilation failed. Check the errors above.${NC}"
    exit 1
fi

