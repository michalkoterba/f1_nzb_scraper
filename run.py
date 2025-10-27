#!/usr/bin/env python
"""
Launcher script for Formula 1 NZB Scraper.
This script can be run directly from IntelliJ IDEA or command line.
"""
import sys
from pathlib import Path

# Add src directory to Python path
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Now import and run the main application
from f1_nzb_scraper.main import mainpreapare

if __name__ == "__main__":
    main()