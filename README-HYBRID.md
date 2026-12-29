# First Snow chapter generation

This delivery is the website shell. No novel text has been imported.

The chapter catalog in `_data/novel.yml` records the prologue (number 0) and chapters 1–8 in two volumes. Pending entries appear as “Coming soon” and have no reading links.

The content import will map the full English Markdown into `EDIT_CHAPTERS_HERE/chapter_00/` through `chapter_08/`. Each folder will contain `front_matter.yml` and one HTML file per existing scene section. Keep the full Korean file as a private reference; it is not a published collection.

After the import, `python3 build_hybrid.py` builds full chapters in `_chapters/` and short-section pages in `_sections/`. Run this before committing content; GitHub Pages does not run Python. The script handles an empty shell and chapter 0, and discovers the imported chapter count.

Example URLs: `/first-snow/chapters/chapter-00/` and `/first-snow/sections/chapter-00/1/`.

The private content-mapping report records the verified source boundaries and remaining import decisions; it is kept outside the public repository.
