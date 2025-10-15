# How to prepare and upload this project to GitHub

Follow these steps to safely upload this project to GitHub. The steps avoid committing secrets (like `.env`) and local virtual environments.

1. Initialize git (if not already):

   git init

2. Make sure `.gitignore` exists (we've added one). It excludes `.env`, `.venv`, and common local files.

3. Remove any accidentally committed secrets (if you committed `.env` earlier). To remove from history:

   git rm --cached .env
   git commit -m "Remove local .env from repo"

4. Add files and commit:

   git add .
   git commit -m "Initial commit - AI Customer Support Bot"

5. Create a remote repository on GitHub and add it as origin. For example:

   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git branch -M main
   git push -u origin main

6. Add repository secrets (like the GEMINI API key) via GitHub Actions secrets or your hosting environment — do NOT commit `.env`.

Notes
- Keep `.env` out of the repository. Use GitHub Secrets or your deployment environment to inject `GEMINI_API_KEY` and other secrets.
- The `requirements.txt` already lists required Python packages; include it so others can install dependencies.
- If you'd like, create a small README with usage instructions (I can add one).
