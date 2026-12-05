---
name: new-post
description: Turn a folder of field photos/videos plus rough notes into a kid-friendly journal post for the Antarctic outreach site, then preview and (with approval) publish it.
---

# /new-post

Use this when Eric says something like "make a post from these photos" or "/new-post <folder> <notes>".

If the photos come as Google Photos share links (`photos.app.goo.gl/...`) instead of a folder, don't download them or run `prep_media.py` on them. Hotlink them in the post body as described in CLAUDE.md, under "Photos from Google Photos links".

1. **Gather:** ask for or confirm these if they weren't given:
   - the media folder
   - the date (YYYY-MM-DD; the default is today)
   - a general location (e.g. "Scott Base" or "Dry Valleys", never exact sample-site coordinates)
   - tags (from: science, camp-life, animals, getting-ready, mailbag, travel, food, weather)
   - Eric's rough notes
2. **Process media:** `python scripts/prep_media.py "<folder>" --slug <short-slug> --title "<title>" --date <date> --location "<loc>" --tags <tags>`.
   - Report the size it prints. Warn if the total is over about 25 MB.
3. **Look at each photo** in `src/assets/media/<date>-<slug>-NN.jpg`, then write real `alt` text and short captions.
   - Flag any photo that shows a person's face or a recognizable person, so Eric can confirm consent.
   - Flag any photo that shows a screen, a document, or a GPS display, which could leak location or schedule details.
4. **Write the body** from Eric's notes in his voice. The audience is 3rd and 4th graders (ages 8-10). Grade-level vocabulary is fine; define science words the first time they appear:
   - Short paragraphs, **bold** key words.
   - One "Try this" or "Question to think about" at the end.
   - Follow every rule in `CLAUDE.md` under "Content rules".
   - Don't invent facts. Ask if unsure.
5. **Write the summary:** one sentence for the post card.
6. **Preview:** start `npm run dev` and give Eric the post URL. Leave `draft: true` until he approves.
7. **Publish only when Eric says so:**
   - set `draft: false`
   - `git add` the post, its photos, and its videos
   - commit with a short message
   - `git push`
   - tell him the site updates in about 2 minutes
8. If he mentions moving to a new stop, offer to update `currentStop`, `statusNote`, and `statusUpdated` in `src/data/site.json`.
