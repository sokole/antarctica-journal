# Antarctic Field Journal: project guide

Outreach site for elementary classes and Eric's two sons during the K026 / G-066-M Dry Valleys deployment (Dec 2026 to Jan 2027).
- Live site: https://sokole.github.io/antarctica-journal/
- Repo: sokole/antarctica-journal (public)

## Stack
- Astro 7 static site. GitHub Actions (`.github/workflows/deploy.yml`) deploys to GitHub Pages on every push to `main`.
- `base` is `/antarctica-journal`, so build internal links with `url()` from `src/lib/util.ts`, never with bare `/path`.
- Pages CMS (`.pages.yml`) is the browser and phone editor. Every save commits to `main`.

## Where things live
- **Posts:** `src/content/posts/YYYY-MM-DD-slug.md`. The schema is in `src/content.config.ts`. `draft: true` hides a post in production, but it still shows in `npm run dev`.
- **Photos:** `src/assets/media/`. Front matter references them as `../../assets/media/<file>.jpg`, and Astro resizes them at build.
- **Videos:** `public/media/video/<file>.mp4`, with an optional same-name `.jpg` poster. Front matter references them as `/media/video/<file>.mp4`.
- **Site status and settings:** `src/data/site.json`. This holds `currentStop`, `statusNote`, `statusUpdated`, `formUrl`, `albumUrl`, the trip `stops`, and the daily `facts`.
- **Family page:** built locally by `npm run family` from the git-ignored `family-src/` and encrypted with StatiCrypt to `public/family/index.html`.
  - **Never** commit `family-src/` or any unencrypted family content. The repo is public.

## Making a post
1. Run `python scripts/prep_media.py <folder> --slug <slug> --title "..." --date YYYY-MM-DD --location "..." --tags a,b`.
   - It resizes photos to 1600 px and strips EXIF/GPS.
   - It compresses videos to ≤30 s, 1280 px, H.264.
   - It writes a draft post.
2. Fill in the text, alt text, and captions. Set `draft: false`. Check it with `npm run dev`.
3. Commit and push to publish. Keep each post's media under about 25 MB, because of the Scott Base Starlink data cap.

## Writing style
- Readers are about 6 to 10 years old. Use short paragraphs, simple words, and **bold** key terms.
- End with a question or a "Try this" activity.

## Content rules (must follow)
- **No students:** no names, faces, or identifying work. In mailbag posts, write "a 2nd grader asked..."
- **Other people:** don't post them without their consent. Credit teammates' photos.
- **Timing:** no real-time or advance flight, camp-move, or field-schedule details. Post after the fact. Give locations only in general terms.
- **Drones:** only approved science imagery, no drone footage shot for scenery.
- **No commercial content:** no product promotion and no logos. Don't imply endorsement by Battelle, NEON, NSF, USAP, or Antarctica New Zealand.
- **Protected areas:** don't publish exact locations of sample sites or protected areas.

## Commands
- `npm run dev`: local preview at http://localhost:4321/antarctica-journal/, drafts included.
- `npm run build`: production build into `dist/`.
- `npm run family`: rebuild the encrypted family page. Use the same password every time.
