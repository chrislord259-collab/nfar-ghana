# N-FAR Ghana — Farm Business & Profitability Upgrade

## What this adds
- Farm income and expense recording in Ghana cedis (GH₵).
- Automatic totals for income, expenses, net profit/loss and profit margin.
- Monthly income-versus-expense chart.
- Crop-level income, expenses and net result.
- CSV export of financial records.
- Record deletion with confirmation.
- Farmer-account-linked records for signed-in farmers.
- Guest records tied to the current browser session.

## Installation (Windows / PowerShell)

1. Stop Streamlit with `Ctrl + C`.
2. Extract this ZIP file.
3. Open PowerShell and move into your project folder:
   ```powershell
   cd "C:\Users\PAUL ABIL\OneDrive\Apps\N-FAR V2.AI\ghana-climate-intelligence"
   ```
4. Copy the extracted upgrade folder's contents into your project folder, or run the installer from the extracted folder while PowerShell's current directory is the project folder:
   ```powershell
   python "C:\PATH\TO\EXTRACTED\install_upgrade.py"
   ```
   Replace the path with the actual location where you extracted `install_upgrade.py`.
5. Restart:
   ```powershell
   python -m streamlit run app.py
   ```

The installer copies only `modules/farm_business.py` and `views/farm_business.py`, then adds one import and one navigation group to `app.py`. It creates a timestamped backup under `backups/`. It does not replace `.env`, existing databases, uploads, or other app modules.

## Important
- Signed-in farmers' records are linked to their farmer account.
- Guest-mode records are tied to the Streamlit session. For long-term records, sign in first.
- Profit calculations are based only on the income and expense records entered; they are not audited accounting statements.
