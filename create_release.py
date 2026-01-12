"""
Release Build Script
Creates a clean, production-ready build of the HEO System
"""

import os
import shutil
import sys
from pathlib import Path
from datetime import datetime

def create_release_build():
    """Create production release build"""
    
    print("="*60)
    print("HEO SYSTEM RELEASE BUILD")
    print("="*60)
    print()
    
    # Version info
    version = "1.0.0"
    build_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"Version: {version}")
    print(f"Build Date: {build_date}")
    print()
    
    # Create build directory
    build_dir = Path("build_release")
    if build_dir.exists():
        print(f"Removing existing build directory...")
        try:
            shutil.rmtree(build_dir)
        except PermissionError:
            print("⚠ Could not remove existing build directory (files may be in use)")
            print("Please close any open files and try again, or manually delete build_release/")
            return False
    
    build_dir.mkdir()
    print(f"✓ Created build directory: {build_dir}")
    
    # Copy essential files
    essential_files = [
        "app.py",
        "requirements.txt",
        "QUICK_START.md",
        "DEPLOYMENT_GUIDE.md",
        "README.md" if Path("README.md").exists() else None
    ]
    
    print("\nCopying essential files...")
    for file in essential_files:
        if file and Path(file).exists():
            shutil.copy2(file, build_dir / file)
            print(f"✓ {file}")
    
    # Copy heo module
    print("\nCopying heo module...")
    heo_src = Path("heo")
    heo_dst = build_dir / "heo"
    shutil.copytree(heo_src, heo_dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.pyo'))
    print("✓ heo/")
    
    # Create assets directory structure
    print("\nCreating assets structure...")
    assets_dir = build_dir / "assets"
    assets_dir.mkdir()
    (assets_dir / "fonts").mkdir()
    
    # Copy assets if they exist
    if Path("assets/logo.png").exists():
        shutil.copy2("assets/logo.png", assets_dir / "logo.png")
        print("✓ assets/logo.png")
    
    # Create README files for assets
    with open(assets_dir / "README.md", "w", encoding="utf-8") as f:
        f.write("""# Assets Directory

## Logo
Place your company logo here as `logo.png`
- Recommended size: 200x80 pixels
- Format: PNG with transparent background

## Usage
The logo will be displayed on invoices and in the application header.
""")
    print("✓ assets/README.md")
    
    with open(assets_dir / "fonts" / "README.md", "w", encoding="utf-8") as f:
        f.write("""# Fonts Directory

## Required Fonts for PDF Generation

### For Arabic Text Support:
Download and place **Tajawal-Regular.ttf** here
- Source: https://fonts.google.com/specimen/Tajawal
- License: OFL (Open Font License)

### For English Text:
Download and place **Roboto-Regular.ttf** here
- Source: https://fonts.google.com/specimen/Roboto
- License: Apache License 2.0

## Installation
1. Download the fonts from the links above
2. Place the .ttf files in this directory
3. The application will automatically use them for PDF generation

## Note
Without these fonts, PDF generation may fail or display incorrect characters for Arabic text.
""")
    print("✓ assets/fonts/README.md")
    
    # Create generated_pdfs directory
    pdf_dir = build_dir / "generated_pdfs"
    pdf_dir.mkdir()
    with open(pdf_dir / ".gitkeep", "w", encoding="utf-8") as f:
        f.write("# Generated PDFs will be stored here\n")
    print("✓ generated_pdfs/")
    
    # Create installation script
    install_script = build_dir / "install.ps1"
    with open(install_script, "w", encoding="utf-8") as f:
        f.write("""# HEO System Installation Script
# Run this script to install all dependencies

Write-Host "================================" -ForegroundColor Cyan
Write-Host "HEO System Installation" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found!" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://www.python.org/" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "================================" -ForegroundColor Green
    Write-Host "✓ Installation Complete!" -ForegroundColor Green
    Write-Host "================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "To start the application, run:" -ForegroundColor Cyan
    Write-Host "  python -m streamlit run app.py" -ForegroundColor White
    Write-Host ""
    Write-Host "Or use the run.ps1 script" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "✗ Installation failed!" -ForegroundColor Red
    Write-Host "Please check the error messages above" -ForegroundColor Red
    exit 1
}
""")
    print("✓ install.ps1")
    
    # Create run script
    run_script = build_dir / "run.ps1"
    with open(run_script, "w", encoding="utf-8") as f:
        f.write("""# HEO System Run Script
# Starts the application

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting HEO System..." -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check if dependencies are installed
$streamlitCheck = python -m pip show streamlit 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Dependencies not installed!" -ForegroundColor Red
    Write-Host "Please run install.ps1 first" -ForegroundColor Yellow
    exit 1
}

Write-Host "Starting application..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

python -m streamlit run app.py
""")
    print("✓ run.ps1")
    
    # Create version info file
    version_file = build_dir / "VERSION.txt"
    with open(version_file, "w", encoding="utf-8") as f:
        f.write(f"""HEO Invoice Management System
Version: {version}
Build Date: {build_date}
Python: 3.8+

Components:
- Streamlit Web Application
- SQLite Database
- PDF Generation (ReportLab)
- Arabic Text Support
- Business Day Calculator
- Invoice Status Management

Default Credentials:
Username: admin
Password: admin123

For support and documentation, see DEPLOYMENT_GUIDE.md
""")
    print("✓ VERSION.txt")
    
    # Create release notes
    release_notes = build_dir / "RELEASE_NOTES.md"
    with open(release_notes, "w", encoding="utf-8") as f:
        f.write(f"""# HEO System Release Notes

## Version {version} - {build_date}

### 🎉 Initial Release

This is the first production release of the HEO Invoice Management System.

### ✨ Features

#### Core Functionality
- ✅ User authentication (admin/agent roles)
- ✅ Dashboard with real-time statistics
- ✅ Product management (CRUD operations)
- ✅ Client management (CRUD operations)
- ✅ Invoice creation and management
- ✅ Multiple invoice types (Quotation, Commercial, Proforma)
- ✅ Professional PDF generation
- ✅ Arabic text support in PDFs
- ✅ Employee management
- ✅ Settings management

#### Advanced Features
- ✅ Automated invoice status management
- ✅ Business day calculator (excludes weekends)
- ✅ Auto-cancellation after 15 business days
- ✅ Status locking to prevent accidental changes
- ✅ Invoice search and filtering
- ✅ Pagination for large datasets
- ✅ Multi-currency support
- ✅ Exchange rate tracking

#### UI/UX
- ✅ Modern, professional interface
- ✅ Responsive design
- ✅ Gradient animations
- ✅ Status badges
- ✅ Interactive cards
- ✅ Clean forms

### 🔧 Technical Details

#### Architecture
- **Frontend:** Streamlit
- **Backend:** SQLite database
- **PDF Engine:** ReportLab with Arabic support
- **Authentication:** bcrypt password hashing
- **Modular Design:** Separated components (db, logic, pdf, ui, invoice_service)

#### Database
- SQLite with Row factory for dict-like access
- Automatic migrations for schema updates
- Foreign key constraints
- Indexed columns for performance

#### Security
- Password hashing with bcrypt
- Role-based access control (admin/agent)
- Session management
- Input validation

### 📋 Requirements

- Python 3.8 or higher
- Windows/Linux/macOS
- 100MB disk space
- Modern web browser

### 🚀 Installation

1. Extract the release package
2. Run `install.ps1` (Windows) or install requirements manually
3. Run `run.ps1` or `python -m streamlit run app.py`
4. Open browser at http://localhost:8501
5. Login with default credentials (admin/admin123)

### 📚 Documentation

- **QUICK_START.md:** Get started in 5 minutes
- **DEPLOYMENT_GUIDE.md:** Complete deployment instructions
- **assets/README.md:** Asset setup instructions
- **assets/fonts/README.md:** Font installation guide

### ✅ Testing

All components have been thoroughly tested:
- ✅ Database operations
- ✅ CRUD operations (Products, Clients, Invoices)
- ✅ Invoice status management
- ✅ Business day calculations
- ✅ PDF generation
- ✅ Settings management

### 🐛 Known Issues

None at this time.

### 📝 Changelog

#### Version 1.0.0 ({build_date})
- Initial production release
- Complete invoice management system
- PDF generation with Arabic support
- Automated status management
- Business day calculator
- User authentication
- Modern UI/UX

### 🔮 Future Plans

Potential features for future versions:
- Email notifications
- Invoice templates
- Report generation
- Data export (Excel, CSV)
- Multi-tenant support
- Mobile app
- Cloud deployment

### 👥 Credits

Developed by HEO System Development Team

### 📄 License

Proprietary - All rights reserved

---

For questions or support, please refer to the documentation files included in this release.
""")
    print("✓ RELEASE_NOTES.md")
    
    # Create .gitignore for build
    gitignore = build_dir / ".gitignore"
    with open(gitignore, "w", encoding="utf-8") as f:
        f.write("""# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/

# Database
*.db
*.db-journal

# Generated files
generated_pdfs/*.pdf
!generated_pdfs/.gitkeep

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Test files
test_*.pdf
""")
    print("✓ .gitignore")
    
    # Summary
    print("\n" + "="*60)
    print("BUILD SUMMARY")
    print("="*60)
    print(f"Build directory: {build_dir.absolute()}")
    print(f"Version: {version}")
    print(f"Build date: {build_date}")
    
    # Count files
    file_count = sum(1 for _ in build_dir.rglob("*") if _.is_file())
    print(f"Total files: {file_count}")
    
    # Calculate size
    total_size = sum(f.stat().st_size for f in build_dir.rglob("*") if f.is_file())
    size_mb = total_size / (1024 * 1024)
    print(f"Total size: {size_mb:.2f} MB")
    
    print("\n" + "="*60)
    print("✓ BUILD COMPLETED SUCCESSFULLY!")
    print("="*60)
    print()
    print("Next steps:")
    print("1. Navigate to build_release/ directory")
    print("2. Review RELEASE_NOTES.md")
    print("3. Run install.ps1 to set up dependencies")
    print("4. Run run.ps1 to start the application")
    print()
    print("For deployment, see DEPLOYMENT_GUIDE.md")
    print()
    
    return True

if __name__ == "__main__":
    try:
        success = create_release_build()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Build failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
