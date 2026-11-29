N-FAR GHANA — FARMER-TO-BUYER MARKETPLACE UPGRADE

INSTALLATION
1. Extract this ZIP into Downloads (not into the project folder).
2. Open the existing ghana-climate-intelligence project in VS Code.
3. Open Terminal > New Terminal.
4. Run:
   cd "C:\\Users\\PAUL ABIL\\OneDrive\\Apps\\N-FAR V2.AI\\ghana-climate-intelligence"
5. Run:
   python "$HOME\\Downloads\\NFAR_Farmer_Buyer_Marketplace_Upgrade\\nfar_marketplace_upgrade\\install_upgrade.py"
6. If SUCCESS appears, run:
   python -m streamlit run app.py

FEATURES
- Browse and search farmer produce listings.
- Signed-in farmers can publish produce with price, quantity and location.
- Buyers can send purchase requests and contact details.
- Farmers can review requests and update their status.
- Data is stored in the existing N-FAR portal database.

IMPORTANT
- Do not extract this ZIP over your project folder.
- The installer backs up app.py and replaced marketplace files.
- It does not replace .env or existing database files.
- Farmers must sign in through Farmer Portal to publish produce.
- Buyers can browse and request produce without signing in; guest requests are not attached to a buyer account.
- Test with sample listings before using it for real transactions.
