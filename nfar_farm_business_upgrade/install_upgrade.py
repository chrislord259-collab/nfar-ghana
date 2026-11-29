from pathlib import Path
from datetime import datetime
import shutil
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = Path.cwd()
APP = PROJECT / "app.py"

if not APP.exists() or not (PROJECT / "modules").is_dir() or not (PROJECT / "views").is_dir():
    print("ERROR: Open PowerShell in your N-FAR project folder before running this installer.")
    sys.exit(1)

app_text = APP.read_text(encoding="utf-8")
backup_dir = PROJECT / "backups" / ("farm_business_upgrade_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
backup_dir.mkdir(parents=True, exist_ok=True)

files_to_copy = [
    (ROOT / "modules" / "farm_business.py", PROJECT / "modules" / "farm_business.py"),
    (ROOT / "views" / "farm_business.py", PROJECT / "views" / "farm_business.py"),
]
for source, destination in files_to_copy:
    if destination.exists():
        shutil.copy2(destination, backup_dir / destination.name)
    shutil.copy2(source, destination)
    print("Installed:", destination.relative_to(PROJECT))

if "farm_business," not in app_text:
    import_anchor = "    farm_services,\n"
    if import_anchor not in app_text:
        print("ERROR: Could not find the expected views import location. New files were copied, but app.py was not changed.")
        print("Backup folder:", backup_dir)
        sys.exit(2)
    app_text = app_text.replace(import_anchor, import_anchor + "    farm_business,\n", 1)

if 'url_path="farm-business"' not in app_text:
    nav_anchor = '        "Climate-Smart Food Systems": [\n'
    nav_insert = (
        '        "Farm Management": [\n'
        '            st.Page(farm_business.render, title="Farm Business & Profitability", '
        'icon="💰", url_path="farm-business"),\n'
        '        ],\n'
    )
    if nav_anchor not in app_text:
        print("ERROR: Could not find the expected navigation location. New files were copied, but app.py was not changed.")
        print("Backup folder:", backup_dir)
        sys.exit(3)
    app_text = app_text.replace(nav_anchor, nav_insert + nav_anchor, 1)

shutil.copy2(APP, backup_dir / "app.py")
APP.write_text(app_text, encoding="utf-8")
print("\nSUCCESS: Farm Business & Profitability has been added to N-FAR.")
print("Backup of app.py and any replaced feature files:", backup_dir)
print("Your .env and existing databases were not replaced.")
print("Next: restart Streamlit with: python -m streamlit run app.py")
