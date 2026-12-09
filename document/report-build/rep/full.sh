set -e
cd /workspaces/crowd-managment/document/report-build/rep
bash make.sh
python3 fill_toc.py pdf/report.pdf; cp toc.json toc_pre.json
rm -f report.docx; (cd u && zip -XrDy ../report.docx . >/dev/null)
rm -rf pdf2; mkdir pdf2; timeout 300 soffice --headless --convert-to pdf --outdir pdf2 report.docx >/dev/null 2>&1
python3 fill_toc.py pdf2/report.pdf
python3 -c "
import json;a=json.load(open('toc_pre.json'));b=json.load(open('toc.json'))
print('mismatches:',sum(x[2]!=y[2] for k in 'HFT' for x,y in zip(a[k],b[k])))"
rm -f report.docx; (cd u && zip -XrDy ../report.docx . >/dev/null)
cd /home/codespace/.claude/skills/synced/aac56f14-1192-470a-aa6e-fa22e3af6d4d_cc8b9794-aa4f-4332-9416-e11489437b55/docx
python3 scripts/office/validate.py /workspaces/crowd-managment/document/report-build/rep/report.docx --original /workspaces/crowd-managment/document/Graduation_Project_Template.docx 2>&1 | tail -1
