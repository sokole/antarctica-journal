# Notes from the Coldest Desert

Eric Sokol's Antarctic field journal: an outreach site for 3rd and 4th grade classes and family during the 2026–27 McMurdo Dry Valleys deployment.

**Live:** https://sokole.github.io/antarctica-journal/

## Three ways to post

### 1. From a phone or any browser (Pages CMS)
1. Go to https://app.pagescms.org, sign in with GitHub, and open **sokole/antarctica-journal**.
2. Under **Journal posts**, choose **Add an entry**.
3. Fill in the title, date, and text. Add photos under **Photos**.
4. Uncheck **Draft** and save. The site updates in about 2 minutes.
5. To update the "Where is Eric now?" box, use **Where am I now? / Site settings**.

Pages CMS uploads photos at full size, so this costs more data. Use it for 1–3 photos. For bigger posts, use option 2.

### 2. From the laptop (best on a data cap)
```bash
python scripts/prep_media.py "D:/DCIM/today" --slug moss-hunting --title "Hunting for moss" --date 2026-12-20 --location "Dry Valleys" --tags science
#   shrinks photos (~300 KB each), strips GPS, compresses clips (≤30 s), creates a draft post
npm run dev            # preview at http://localhost:4321/antarctica-journal/
# edit the post, set draft: false
git add -A && git commit -m "Post: Hunting for moss" && git push
```
You can prepare posts offline at camp and push them later, whenever you're online.

### 3. With Claude Code
Open this folder in Claude Code and type `/new-post`, or say "make a post from the photos in X".

## Preview before you push
Every push to `main` goes live in about a minute, so check changes locally first.

**In VS Code (easiest):**
1. **Terminal → Run Task… → Preview site.** It opens a "Preview site" terminal tab with the server logs. The status-bar spinner stops when it's ready.
2. Open http://localhost:4321/antarctica-journal/ in a browser. Or press Ctrl+Shift+P → **Simple Browser: Show** and paste that address to view it next to your editor.
3. Edit and save. The page reloads on its own. Build errors show up in the "Preview site" tab.
4. To stop it, click the trash-can icon on the "Preview site" tab, or use **Terminal → Terminate Task**.

**From any terminal (PowerShell or Git Bash):** `cd` into this repo folder first, then run `npm run dev`. Press Ctrl+C to stop.

Notes:
- Drafts (`draft: true`) show in the preview but not on the live site.
- Only one preview can use port 4321. If it's taken, Astro picks another port and prints it.
- "npm is not recognized" means the terminal started before Node was on PATH. Restart VS Code.
- To check the production build exactly, run `npm run build`. Errors there will also fail the GitHub deploy.

## Family page (for the boys)
Run these in a regular terminal, like PowerShell or VS Code's terminal, from this repo folder. Claude Code's `!` prompt can't take the password.
```bash
npm run family          # reads family-src/*.md and asks for the password (shown as you type)
git add public/family/index.html && git commit -m "Family page" && git push
```
`family-src/` is git-ignored. Only the encrypted page is published, at `/antarctica-journal/family/`. Use the **same password** every time.
- Re-run `npm run family` after **every** note edit. The push only carries the encrypted page, so edits made after the last build won't show.
- To preview it, start the preview (above) and open http://localhost:4321/antarctica-journal/family/.
- `family-src/` exists only on this laptop. Back it up somewhere private.

## Setup on a new machine
```bash
npm install
pip install pillow pillow-heif
winget install Gyan.FFmpeg
```
Requires Node 22+ and Python 3.10+.

## Files
- `src/content/posts/`: journal posts (Markdown)
- `src/assets/media/`: photos
- `public/media/video/`: video clips
- `src/data/site.json`: current location, form and album links, trip stops, daily facts
- `src/assets/maps/`: map images (regenerate with `python scripts/make_maps.py`, needs `pip install cartopy pykdtree`)
- `docs/`: Google Form setup, teacher handout, field posting checklist
- `CLAUDE.md`: conventions and content rules
