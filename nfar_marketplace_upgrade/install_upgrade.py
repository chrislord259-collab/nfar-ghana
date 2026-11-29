from pathlib import Path
from datetime import datetime
import shutil, re, sys

ROOT = Path(__file__).resolve().parent
PROJECT = Path.cwd()
if not (PROJECT / 'app.py').exists() or not (PROJECT / 'modules').is_dir() or not (PROJECT / 'views').is_dir():
    print('ERROR: Open PowerShell in your existing ghana-climate-intelligence project folder first.')
    sys.exit(1)

app_path = PROJECT / 'app.py'
app_text = app_path.read_text(encoding='utf-8')
stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup = PROJECT / 'backups' / f'marketplace_upgrade_{stamp}'
backup.mkdir(parents=True, exist_ok=True)
shutil.copy2(app_path, backup / 'app.py')

for rel in ('modules/marketplace.py', 'views/marketplace.py'):
    src = ROOT / rel
    dst = PROJECT / rel
    if not src.exists():
        print(f'ERROR: Upgrade package is missing {rel}')
        sys.exit(1)
    if dst.exists():
        shutil.copy2(dst, backup / (rel.replace('/', '_') + '.bak'))
    shutil.copy2(src, dst)
    print(f'Installed: {rel}')

if 'marketplace.render' not in app_text:
    if not re.search(r'from\s+views\s+import\s*\(', app_text):
        print("ERROR: Could not find the expected 'from views import (' block in app.py.")
        print(f'Backup: {backup}')
        sys.exit(1)
    if not re.search(r'^\s*marketplace\s*,?\s*$', app_text, re.M):
        app_text = re.sub(r'(^\s*farm_services\s*,\s*$)',
                          r'\1\n    marketplace,', app_text, count=1, flags=re.M)
    nav_entry = '''    "Marketplace": [
        st.Page(marketplace.render, title="Farmer-to-Buyer Marketplace", icon="🛒", url_path="marketplace"),
    ],
'''
    if '"Marketplace":' not in app_text:
        marker = '    "Climate-Smart Food Systems": ['
        if marker in app_text:
            app_text = app_text.replace(marker, nav_entry + marker, 1)
        elif '    "Farm Management": [' in app_text:
            app_text = app_text.replace('    "Farm Management": [', nav_entry + '    "Farm Management": [', 1)
        else:
            print('ERROR: Could not find a known navigation insertion point.')
            print(f'Backup: {backup}')
            sys.exit(1)
    app_path.write_text(app_text, encoding='utf-8')
    print('Updated: app.py')
else:
    print('Marketplace navigation already appears in app.py; app.py left unchanged.')

print('SUCCESS: Farmer-to-Buyer Marketplace has been added to N-FAR.')
print(f'Backup: {backup}')
print('Your .env and existing databases were not replaced.')
print('Next: python -m streamlit run app.py')
