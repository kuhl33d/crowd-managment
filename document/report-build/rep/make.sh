set -e
cd /workspaces/crowd-managment/document/report-build/rep
python3 build_report.py
rm -f report.docx; (cd u && zip -XrDy ../report.docx . >/dev/null)
rm -rf pdf; mkdir pdf; timeout 300 soffice --headless --convert-to pdf --outdir pdf report.docx >/dev/null 2>&1
pdfinfo pdf/report.pdf | grep Pages
