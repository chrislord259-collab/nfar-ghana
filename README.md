# Ghana Climate Intelligence (GCI) 🇬🇭

Climate, weather and agricultural intelligence for Ghana, built with **Python, Streamlit, Pandas, Plotly, Requests** and the free **Open-Meteo** weather APIs.

## Features

| Page | What it shows |
|---|---|
| 🏠 Overview | Current weather, 7-day forecast, total rainfall, highest/lowest temperature, average rain probability, alerts, seasonal and farming insights |
| 🌦️ Weather | Current conditions, 7-day forecast with descriptions, rainfall and temperature charts, daily table, all alerts with thresholds, CSV export |
| 🌾 Agriculture | Weather advisories, planting outlook for 11 crops with reasons, risk assessment (drought, excess rain, heat, crop damage), farmer messages |
| 🌧️ Rainfall | Daily, cumulative and share-of-week rainfall, highest/average rainfall, probability, comparison of up to 8 locations, CSV export |
| 🌡️ Temperature | Daily max/min/mean and feels-like, trend, heat-risk bands, comparison across locations, CSV export |
| 📈 Climate Insights | Historical (ERA5) seasonal cycle, annual rainfall and temperature, anomalies, trends, variability, drought and flood context |
| 🗺️ Locations | Map and directory of 37 locations in all 16 regions, filters, set active location |
| ℹ️ About & Methods | Data sources, alert thresholds, crop reference values and limitations |
| 🤖 AI Farm Assistant | Chat with "Akuafo AI" about crops, pests, planting and weather, in English or a Ghanaian language; listen to answers |
| 🌱 Crop Guides | Land preparation, planting, spacing, fertiliser, weeding, pests, harvest and storage for all 11 crops, plus AI advice for this week's weather |
| 📝 Farmer Registration | Farmers sign up with name, phone, nearest town, crops, language (set from the region) and SMS and/or voice calls |
| 📲 SMS & Voice Messages | This week's message, translated into the region's language, with SMS length and audio playback |
| 🔐 Farmers & Sending | Owner page: farmer list, CSV export, pause/remove, preview and send this week's SMS and phone calls, delivery log |

The **active location** (sidebar) controls every page.

## Requirements

- Windows 10 or 11
- Python 3.10, 3.11, 3.12 or 3.13 from https://www.python.org/downloads/ (tick **"Add python.exe to PATH"** during installation)
- Visual Studio Code with the **Python** extension (by Microsoft)
- An internet connection (weather data is loaded live from Open-Meteo; no API key needed for weather)
- For the AI features: a free Google Gemini API key (or an OpenAI key). See **Set up AI** below
- For automatic SMS and phone calls: a Twilio account (paid). See **Set up SMS and phone calls** below

The weather pages, crop guides and registration work without any keys.

## Installation on Windows (VS Code)

1. Unzip `ghana-climate-intelligence.zip`, for example to `C:\Users\<you>\Documents\ghana-climate-intelligence`.
2. Open VS Code → **File → Open Folder…** → choose the `ghana-climate-intelligence` folder.
3. Open a terminal: **Terminal → New Terminal** (PowerShell).
4. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell says running scripts is disabled, run this once and try again:

   ```powershell
   Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
   ```

   (Using Command Prompt instead? Activate with `.venv\Scripts\activate.bat`.)

5. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Run the application:

   ```powershell
   streamlit run app.py
   ```

   Your browser opens at http://localhost:8501. Stop the app with **Ctrl + C** in the terminal.

Next time, just open the folder, activate the environment (step 4, second command) and run `streamlit run app.py`.

## Set up AI (assistant, crop advice, translation, voice)

1. Get a free key at https://aistudio.google.com/apikey (sign in with Google → **Create API key**).
2. In the project folder, copy `.env.example` and rename the copy to `.env`.
3. Open `.env` in VS Code and paste the key after `AI_API_KEY=` (no spaces or quotes). Save.
4. Stop the app (Ctrl + C) and start it again. The sidebar now shows **🤖 AI: ready**.

To use OpenAI instead, set `AI_PROVIDER=openai` and put your OpenAI key in `AI_API_KEY`. Any other OpenAI-compatible
service works with `AI_PROVIDER=custom` plus `AI_BASE_URL` and `AI_MODEL`.

Languages: English, Twi, Fante, Ga, Ewe, Dagbani, Gonja, Mampruli, Gurene (Frafra), Dagaare and Hausa. Each region gets a
default language (Ashanti → Twi, Greater Accra → Ga, Volta → Ewe, Northern → Dagbani, …), and users can change it.
AI translations and voices for Ghanaian languages can contain mistakes: have a native speaker check messages before sending.

## Set up SMS and phone calls (Twilio)

Registrations are saved on your computer in `data/farmers.db` (created automatically, kept private by `.gitignore`).

1. Create an account at https://www.twilio.com, buy a phone number that can send SMS and make calls to Ghana, and note your
   **Account SID** and **Auth Token** (Twilio Console home page).
2. Put them in `.env`: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` (e.g. `+15551234567`).
3. Set `ADMIN_PASSWORD` in `.env` so only you can open **Farmers & Sending** (it shows phone numbers).
4. Restart the app, open **Farmers & Sending**, click **Preview this week (sends nothing)** to check the messages, then tick the
   confirmation box and click **Send this week's messages now**. Each farmer gets each message only once per week.

**Every Monday automatically:** double-click `schedule_weekly_messages.bat` once. It creates a Windows scheduled task that runs
`run_weekly_job.bat` every Monday at 06:00 (your PC must be on, online and set to Ghana time). Results go to `weekly_job.log`.
From a terminal you can also run `python weekly_job.py` (preview only) or `python weekly_job.py --send --force` (send now).

**Local-language audio on phone calls:** Twilio needs a public web link to play the recorded audio. Run `python serve_audio.py`,
then in a second terminal `ngrok http 8765` (free from https://ngrok.com), and paste the `https://…ngrok-free.app` link into
`PUBLIC_AUDIO_BASE_URL` in `.env`. Without it, calls read the English message aloud instead. Audio always plays on the website.

Twilio charges per SMS and per call minute. Messages are farm advice only and end with “Official warnings: GMet and NADMO.”

### Shortcuts

- **Double-click `run_app.bat`** (Windows): it creates the environment and installs everything the first time, then starts the app.
- **In VS Code press F5** (after step 5) and choose *Run Ghana Climate Intelligence (Streamlit)*.

## Running the tests

```powershell
python -m pytest
```

## Project structure

```
ghana-climate-intelligence/
├── app.py                  # Entry point: page config, sidebar, location selector, navigation
├── requirements.txt
├── README.md
├── run_app.bat             # Windows one-click start
├── .env.example            # Template for AI, Twilio and owner-password settings (copy to .env)
├── weekly_job.py           # Weekly SMS + calls from the command line
├── run_weekly_job.bat      # Used by the Monday scheduled task
├── schedule_weekly_messages.bat  # Creates the Monday 06:00 Windows scheduled task
├── serve_audio.py          # Optional: share recorded audio so phone calls can play it
├── pytest.ini
├── .streamlit/config.toml  # Green-and-white theme
├── .vscode/                # F5 launch config and Python settings
├── data/
│   └── locations.py        # 37 locations, 16 regions, zones, rainfall regimes, seasonal calendar
├── modules/
│   ├── api.py              # Open-Meteo client: timeouts, retries, validation, friendly errors
│   ├── data_service.py     # Streamlit caching (forecast 30 min, history 24 h)
│   ├── weather.py          # Weather codes, descriptions, summaries
│   ├── alerts.py           # Indicative alert thresholds and Low/Moderate/High levels
│   ├── agriculture.py      # Crops, advisories, planting outlook, risks, farmer messages
│   ├── rainfall.py         # Rainfall statistics, tables and location comparison
│   ├── temperature.py      # Temperature statistics and heat-risk bands
│   ├── climate.py          # Historical climate analysis (ERA5)
│   ├── analytics.py        # Shared statistics (dry spells, trends, variability)
│   ├── charts.py           # Plotly figures in the GCI style
│   ├── ui.py               # Styling, header, cards, alerts, footer, CSV downloads, listen button
│   ├── ai.py               # AI assistant, crop advice, translation and voice (Gemini / OpenAI)
│   ├── languages.py        # Ghanaian languages, region → language, phone numbers, SMS length
│   ├── crop_guides.py      # Practical guide for each of the 11 crops
│   ├── farmers_db.py       # Registrations and delivery records (SQLite, data/farmers.db)
│   ├── weekly_messages.py  # Weekly sending rules (Monday 06:00, once per farmer, official note)
│   └── messaging.py        # Twilio SMS + calls and the weekly job
├── views/                  # One file per page
└── tests/                  # pytest tests (no internet needed)
```

## Data sources and attribution

- Forecast and current conditions: Open-Meteo Forecast API — https://open-meteo.com/en/docs
- Historical weather: Open-Meteo Historical Weather API (ERA5 / ERA5-Land reanalysis, ECMWF / Copernicus) — https://open-meteo.com/en/docs/historical-weather-api
- Map tiles: © OpenStreetMap contributors

Open-Meteo data are licensed under CC BY 4.0 and are free for non-commercial use (about 10,000 requests per day). For commercial use, see Open-Meteo's pricing page.

## Important limitations

- Alerts use **indicative screening thresholds**; they are **not official warnings**. Official forecasts and warnings come from the Ghana Meteorological Agency (GMet), and disaster information from NADMO.
- AI answers, translations and voices can be wrong, especially for Ghanaian languages. Check important messages with a native speaker and an extension officer.
- Agricultural advice interprets the weather only and does not guarantee crop outcomes. Confirm decisions with agricultural extension officers.
- "Current conditions" are model estimates for a grid point, not station observations.
- The Climate Insights page uses historical data only; 7-day forecasts are never used to describe climate trends. ERA5 can differ from individual station records.

## Troubleshooting

| Problem | Fix |
|---|---|
| `'python' is not recognized` | Reinstall Python and tick "Add python.exe to PATH", then reopen VS Code |
| `streamlit : The term 'streamlit' is not recognized` | Activate the virtual environment first, or run `python -m streamlit run app.py` |
| "Could not connect to the Open-Meteo weather service" | Check your internet connection, then click **Refresh data** in the sidebar |
| "Request limit has been reached" | Wait a few minutes; Open-Meteo's free tier has a daily limit |
| Port 8501 already in use | `streamlit run app.py --server.port 8502` |
| "AI is not set up yet" | Create `.env` from `.env.example`, add `AI_API_KEY`, restart the app |
| "The AI service rejected the API key" | Copy the key again from https://aistudio.google.com/apikey, no spaces |
| "The AI is busy or your free limit is reached" | Wait a minute; free Gemini keys have per-minute and daily limits |
| "The AI model was not found" | Set a current model name in `AI_MODEL` / `AI_TTS_MODEL` (see your provider's model list) |
| "Twilio is not set up" | Fill in the three `TWILIO_…` lines in `.env` and restart |
| Twilio error 21408 / 21215 | Enable Ghana in Twilio Console → Messaging/Voice → Geo permissions |
| Trial account only reaches some numbers | Twilio trial accounts can only text/call verified numbers; upgrade the account |
