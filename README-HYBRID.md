# First Snow: Markdown to reading pages

The full English Markdown is the editable master. Keep it and the Korean reference outside the public repository. The chapter catalog is `_data/novel.json`.

## Check an import

```bash
python3 import_first_snow.py "/path/to/First-Snow-Full-English.md" --all --check
```

This validates chapter titles, section boundaries, markup, and message structure. It reads the generated HTML back and compares each prose/message unit with the English master before writing. Sender labels become message metadata; unread markers move beside bubbles. No prose is rewritten. This is a conversion check against the English master, not a Korean translation audit.

## Import and build

```bash
python3 import_first_snow.py "/path/to/First-Snow-Full-English.md" --all
python3 build_hybrid.py
```

For a smaller edit, use `--chapters 3` or `--chapters 3 4` instead of `--all`. Chapters not selected are left alone. Optional `--preview` adds a preview notice and omits imported chapters from the sitemap; normal imports do not use that flag.

The importer produces `EDIT_CHAPTERS_HERE/chapter_XX/front_matter.yml` and numbered `section_YY.html` files. These are derived from the Markdown master. Do not edit prose in them: reimporting replaces them.

The builder creates `_chapters/` and `_sections/`. Commit the importer output and generated collections together. GitHub Pages runs Jekyll, so run both Python steps before pushing content changes.

## Reading components

- `→[sender]` and `→{message}`: incoming chat bubbles.
- `←{message}`: outgoing Kakao yellow bubbles.
- `↓[sender]` and `↓{message}`: notification previews outside the chat.
- `[...]{message}`: an unsent draft in a neutral input field.
- Group-chat terminal counts: unread markers beside bubbles.
- `<gray-text>` and `<em>`: softer flashback text and source emphasis.
- `<memo>`: a note with the approved subtle blue-gray surface.
- `✻ ✻ ✻`: a section boundary; a single `✻` appears in the full chapter.

Components use `assets/css/novel-content.css`; text size follows the reader setting. Chats, draft fields, and notification stacks span the reading column. At viewport widths of 600px and above, the reading column uses 84% of the viewport, capped at 760px, to give tablets proportional side gutters. Phone gutters retain the existing layout. No timestamps are added.

## Check and preview

```bash
python3 -m unittest discover -s tests
PAGES_REPO_NWO=finalbuni/first-snow bundle exec jekyll serve
```

The importer and tests use Python's standard library. Local site preview uses the existing Ruby/Bundler setup. Structural comparison notes and full source masters remain private.
