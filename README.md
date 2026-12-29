# First Snow

A Jekyll reading site for First Snow (첫눈) by 보이시즌, with an English edition by finalbuni.

Website: https://finalbuni.github.io/first-snow/

## Included

- The existing design, responsive navigation, themes, reading settings, saved progress, search, and full/short reading modes.
- First Snow branding, author and publisher credits from the supplied source, a draft one-sentence introduction, two-volume chapter catalog, and a dedicated prologue.
- The prologue and chapters 1–8 across two volumes, with full chapters and 21 shorter sections.
- Home, About, Updates, and Disclaimer pages.
- Rounded Kakao yellow outgoing messages, incoming bubbles, notification previews, draft-message fields, gray flashback text, and a subtle memo style.
- Independent `first-snow-*` browser storage keys. Optional analytics fields are blank. Novel-specific feedback embeds, surveys, store/review links, and old update history have been removed.

## Preview and publication

With Ruby and Bundler installed, run `bundle install`, then `PAGES_REPO_NWO=finalbuni/first-snow bundle exec jekyll serve`. Review at `http://127.0.0.1:4000/first-snow/`.

To publish, select Settings → Pages → Deploy from a branch → main → / (root).

## Editing chapters

Keep the full English Markdown as the editable master, outside this public repository. Run `import_first_snow.py` followed by `build_hybrid.py` to regenerate the reading pages. The importer validates chapter structure and compares the generated text back to the English master before writing. See README-HYBRID.md for commands. Keep the Korean full file as a private reference.

The project retains the original site’s fonts, general star favicon, and personal contact/support links. A First Snow cover/share image, synopsis wording, optional analytics IDs, and a dedicated feedback form can be supplied later.
