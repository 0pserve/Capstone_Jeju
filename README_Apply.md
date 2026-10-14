# Capstone_Jeju: original-UI-preserving Korean/English patch

This is **not** the older `Capstone_Jeju_English_patch.zip`. The older patch rewrote the UI; **do not use it**.

## What it changes

- Adds `frontend/src/i18n/` (self-contained React Context + Korean/English JSON dictionaries + a small floating language selector).
- Adds `tools/apply_english.py`, which surgically updates only the **displayed labels** in the original `App.js`, `SurveyPage.js`, `MapPage.js`, `WeatherBar.js`, and `PlaceCard.js`.
- Preserves `App.css`, all other CSS, JSX page structure, API request format, Korean survey state values, existing routing (`/` -> `/map`), Kakao map initialization, route optimization, and backend files.
- No `npm install` needed. Uses existing React (no i18next dependency) to avoid the earlier TypeScript conflict.
- Leaves the original Korean **place names and addresses**, because the source CSV is in Korean. It translates known static text and original backend messages only.

## Apply (Windows PowerShell)

1. Confirm the original UI has been restored and back up any local modifications.
2. Extract this ZIP. Copy only its `frontend` and `tools` directories into the **Capstone_Jeju project root**. Do **not** use the previous English patch.
3. From the `Capstone_Jeju` root (the folder containing `frontend` and `backend`), run:

   ```powershell
   python tools/apply_english.py
   cd frontend
   npm start
   ```

4. The new small `한국어 / English` menu appears at the **bottom-right** without moving the existing page elements. Switching language keeps your current survey selections.

## Restore just these changes

The script creates `english_original_backups` at the project root. To restore the original JSX files:

```powershell
# Run in the project root
Copy-Item -Path .\english_original_backups\* -Destination .\frontend\src\ -Recurse -Force
Remove-Item -Path .\frontend\src\i18n -Recurse -Force
```

After restoration, remove the added `tools/apply_english.py` if desired. Keep the backup until you confirm restoration.

## Notes / safeguards

- The script checks the structure and expected text against the original public GitHub source. If a required pattern is missing, it exits **before changing any of the original files**. This is deliberate; do not force changes if your local copy differs.
- On success, the script writes only the original files for which changes were necessary and saves a copy of each one first.
- No `PlansPage`, no new navigation, no changed CSS, no modified survey selection logic.
- Only the smaller bilingual text UI is included. Some original label fragments or unknown backend messages may remain in Korean; unknown content uses the Korean fallback rather than inventing translations.
- The original WeatherBar has hard-coded air quality/strong wind text. This patch translates that existing text **without changing weather behavior or asserting the forecast is accurate**.
- The patch script was tested against a structurally representative fixture; **it has not been run on your actual local files or built with your npm installation**. If it reports that the local source differs, your originals remain unmodified.

## Later languages

Add `frontend/src/i18n/locales/ja.json`, then import/register the dictionary in `i18n/index.js` and add an `<option>` to `LanguageSwitcher.jsx`.
