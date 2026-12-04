# ARSHAB Phase 1 – Quiz Engine Update

This is an overlay patch for the existing ARSHAB repository. It contains only the files changed for the Quiz Engine; it does not replace the full project or touch deployment settings, database files, environment files, or Git history.

## Changes
- Expanded the randomized question bank from 10 to 20 questions each for Python, JavaScript, and Java (60 total).
- Added Mixed / Easy / Medium / Hard selection to the Coding Challenge Arena.
- Fixed the randomized challenge progress indicator so it tracks answered questions and never divides by zero.
- Connected randomized challenge attempts to the existing quiz history endpoint and UI.
- Added consistent result metadata for randomized and legacy quiz modes.
- Added tests for randomized quiz history and the 20-question banks / difficulty filters.

## Apply
Extract this ZIP into the root of the existing `arshab-project` folder and allow the four included files to overwrite their matching paths. No other files should be replaced.

Then run backend tests from `backend/`:

```bash
python -m pytest tests -q
```

Then run the frontend build from `frontend/`:

```bash
npm run build
```

Do not commit or deploy until both checks pass locally.
