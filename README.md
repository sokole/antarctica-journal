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

## Family page (for the boys)
```bash
npm run family          # reads family-src/*.md and asks for the password
git add public/family/index.html && git commit -m "Family page" && git push
```
`family-src/` is git-ignored. Only the encrypted page is published, at `/antarctica-journal/family/`. Use the **same password** every time.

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
