N-FAR GHANA — HARVEST TRACEABILITY & QR VERIFICATION UPGRADE

INSTALLATION

1. Stop Streamlit in the terminal with Ctrl + C.
2. Extract this ZIP.
3. Open VS Code PowerShell in your N-FAR project folder (the folder containing app.py).
4. Run the installer from the extracted package. Example:

   python "$HOME\Downloads\NFAR_Harvest_Traceability_Upgrade\nfar_harvest_traceability_upgrade\install_upgrade.py"

   If you extracted it to a different folder, adjust only that path.

5. If installation succeeds, restart N-FAR:

   python -m streamlit run app.py

6. Open the "Food Traceability" group, then "Harvest Traceability".

OPTIONAL QR SUPPORT
The page works without QR image support, but to generate downloadable QR images run:

   python -m pip install "qrcode[pil]"

Then restart Streamlit.

WHAT IT ADDS
- Register crop harvest batches with unique NFAR-XXXXXXXX codes.
- Generate and download a QR image for each batch (optional qrcode package).
- Verify a batch using its code.
- Record harvest, sorting, packaging, storage, transport and buyer receipt events.
- Browse and export a batch register as CSV.
- Stores its records in data/harvest_traceability.db, separate from existing databases.

IMPORTANT
- Run the installer from the project folder containing app.py.
- The installer backs up app.py and any replaced feature files.
- It does not replace .env or existing databases.
- QR codes currently encode the unique batch code. Buyers scan the code and enter it in the Verify Batch section of the N-FAR website. Public access requires N-FAR to be deployed online.
- This is an initial traceability register. Information is farmer-reported and should not be treated as independent certification or laboratory verification.
