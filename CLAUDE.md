# guides.10boot.com

Text guides for Old School RuneScape that should rank in Google. Wiki-like in layout, but tailored and structured instead of an information dump.

## Adding a guide

Whenever a guide is written in the project, it is published here too:

1. Copy `guides/_template.md` to `guides/<web-address>.md` and fill in everything. `guides/scurrius.md` is the model.
2. Look up every number (levels, max hits, drop rates) and list the pages used under `sources`. Say what couldn't be confirmed instead of guessing.
3. If 10Boot has a video on the subject, add it under `video` and keep the advice consistent with it. The videos are in `src/data/feed.json` of the 10boot-website repository.
4. Link to other guides where it helps, as `[Scurrius](/scurrius/)`, and add a link back from those.
5. Run `pip install -r requirements.txt` and `python3 src/build.py`. It stops with a list of fixes if the format is broken.
6. Commit to `main`. GitHub publishes it. The menu, home page, category page, Contents list, sitemap and Google data are all made from the guide file.

Changing a guide: update the text and the `updated` date. Don't rename the file, because that changes its web address.

## How guides are written

- Work from 10Boot's own words, such as a video transcript or notes, and keep how they put things. Text that reads like AI isn't wanted.
- `placeholder: true` marks a guide that still has stand-in text. Remove it when the real text is in, or Google will keep skipping the page.
- Plain English for beginner and mid-level players. Explain a term the first time.
- Answer first. Someone who reads only "The short version" should manage.
- Recommend. Give one starter choice and one upgrade, not a list of eight.
- Leave out what doesn't change what the reader does.
- Own words. The OSRS Wiki's text is licensed, so use it for facts and link to it.
