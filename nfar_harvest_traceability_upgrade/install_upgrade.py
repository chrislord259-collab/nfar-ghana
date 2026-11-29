from __future__ import annotations

import re
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = Path.cwd()
APP = PROJECT / "app.py"
SOURCE_ROOT = ROOT


def fail(message: str):
    raise SystemExit(f"INSTALLATION STOPPED: {message}")


def main():
    if not APP.exists():
        fail(f"Run this installer from your N-FAR project folder. app.py was not found in: {PROJECT}")

    app_text = APP.read_text(encoding="utf-8")
    import_match = re.search(r"from\s+views\s+import\s*\((.*?)\)", app_text, flags=re.S)
    if not import_match:
        fail("Could not safely locate the 'from views import (...)' block in app.py. No files were installed.")

    nav_marker = re.search(r'(?m)^\s*"Climate-Smart Food Systems"\s*:\s*\[', app_text)
    if not nav_marker:
        fail("Could not safely locate the Climate-Smart Food Systems navigation group in app.py. No files were installed.")

    module_src = SOURCE_ROOT / "modules" / "harvest_traceability.py"
    view_src = SOURCE_ROOT / "views" / "harvest_traceability.py"
    if not module_src.exists() or not view_src.exists():
        fail("The upgrade package is incomplete. Re-extract the ZIP and try again.")

    modules_dir = PROJECT / "modules"
    views_dir = PROJECT / "views"
    if not modules_dir.exists() or not views_dir.exists():
        fail("The N-FAR modules or views folder is missing.")

    import_block = import_match.group(1)
    already_imported = re.search(r"(?m)^\s*harvest_traceability\s*,?\s*$", import_block) is not None
    already_page = '"Harvest Traceability"' in app_text or "'Harvest Traceability'" in app_text

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = PROJECT / "backups" / f"harvest_traceability_upgrade_{timestamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(APP, backup_dir / "app.py")
    for target in (modules_dir / "harvest_traceability.py", views_dir / "harvest_traceability.py"):
        if target.exists():
            shutil.copy2(target, backup_dir / target.name)

    shutil.copy2(module_src, modules_dir / "harvest_traceability.py")
    print("Installed: modules/harvest_traceability.py")
    shutil.copy2(view_src, views_dir / "harvest_traceability.py")
    print("Installed: views/harvest_traceability.py")

    if not already_imported:
        start, end = import_match.span(1)
        new_block = import_block.rstrip() + "\n    harvest_traceability,\n"
        app_text = app_text[:start] + new_block + app_text[end:]
    if not already_page:
        # Insert a separate navigation group immediately before Climate-Smart Food Systems.
        nav_marker = re.search(r'(?m)^(\s*)"Climate-Smart Food Systems"\s*:\s*\[', app_text)
        indent = nav_marker.group(1)
        page_group = (
            f'{indent}"Food Traceability": [\n'
            f'{indent}    st.Page(harvest_traceability.render, title="Harvest Traceability", '
            f'icon="🔎", url_path="harvest-traceability"),\n'
            f'{indent}],\n'
        )
        app_text = app_text[:nav_marker.start()] + page_group + app_text[nav_marker.start():]

    APP.write_text(app_text, encoding="utf-8")
    print("Updated: app.py")
    print("SUCCESS: Harvest Traceability & QR Verification has been added to N-FAR.")
    print(f"Backup: {backup_dir}")
    print("A separate data/harvest_traceability.db will be created when the page first opens.")
    print("Your .env and existing databases were not replaced.")
    print("Next: python -m streamlit run app.py")


if __name__ == "__main__":
    main()
