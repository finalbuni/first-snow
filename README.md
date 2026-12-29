# First Snow website shell

A Jekyll reading site for First Snow (첫눈) by 보이시즌, with an English edition by finalbuni.

Website: https://finalbuni.github.io/first-snow/

## Included

- The existing design, responsive navigation, themes, reading settings, saved progress, search, and full/short reading modes.
- First Snow branding, author and publisher credits from the supplied source, a draft one-sentence introduction, two-volume chapter catalog, and a dedicated prologue.
- Home, About, Updates, and Disclaimer pages. All nine reading units are pending; novel text is not included.
- Independent `first-snow-*` browser storage keys. Optional analytics fields are blank. Novel-specific feedback embeds, surveys, store/review links, and old update history have been removed.

## Preview and publication

With Ruby and Bundler installed, run `bundle install`, then `PAGES_REPO_NWO=finalbuni/first-snow bundle exec jekyll serve`. Review at `http://127.0.0.1:4000/first-snow/`.

To publish, select Settings → Pages → Deploy from a branch → main → / (root).

## Content stage

No novel text has been imported yet. The planned structure is a prologue and eight chapters across two volumes, with 21 sections following the source scene breaks. Keep the full Korean and English Markdown masters outside the public repository. When implementing the importer, designate one editable source of truth so Markdown and HTML do not drift apart.

The project retains the original site’s fonts, general star favicon, and personal contact/support links. A First Snow cover/share image, synopsis wording, optional analytics IDs, and a dedicated feedback form can be supplied later.
