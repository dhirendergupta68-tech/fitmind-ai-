# FitMind AI

A bilingual (English/Hindi) Python + Streamlit fitness, diet and wellness education website.

## Features
- English / Hindi navigation
- Fitness Q&A demo mode; optional OpenAI API-powered answers
- BMI and estimated calorie calculator
- Sample meal ideas for vegetarian, vegan, eggitarian and non-vegetarian preferences
- Workout video search library
- Local SQLite weight and activity tracking
- General education about vitamins and supplements with medical safety boundaries

## Run locally

1. Install Python 3.10+.
2. Open a terminal in this folder.
3. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the website:

   ```bash
   streamlit run app.py
   ```

5. Open the local URL shown in your terminal (usually http://localhost:8501).

## Enable AI answers

The app works without an API key using built-in demo responses. To enable AI-generated answers, set an OpenAI API key as an environment variable before starting the app.

macOS/Linux:
```bash
export OPENAI_API_KEY="your_api_key"
streamlit run app.py
```

Windows PowerShell:
```powershell
$env:OPENAI_API_KEY="your_api_key"
streamlit run app.py
```

API usage may incur separate charges. Never paste an API key into public source code or share it with others.

## Deploy online

You can deploy this Streamlit app using Streamlit Community Cloud or another Python hosting provider. Add `OPENAI_API_KEY` in the host's Secrets / environment-variable settings, not in the source file.

## Important safety and privacy notes
- This is an educational wellness app, not a medical device or clinical service.
- It does not diagnose, prescribe medicines, or calculate medicine doses.
- Calorie and BMI estimates are approximate and are not suitable for every person.
- Data entered in Progress Tracker is stored in `fitmind.db` on the machine/server running the app. Do not deploy with real users' sensitive health data until authentication, access controls, backups, encryption, consent and a privacy policy have been implemented.
- The workout video buttons open YouTube search results; they do not verify or endorse individual videos.
