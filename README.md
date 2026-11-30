# dykim.me

Personal site of DongYoung Kim, served by GitHub Pages from `docs/`.

- `src/*.html`: the body of each page (home, the LSMI, AID and CCMNet project pages, gallery).
- `build.py`: wraps each body in the shared head and top bar, and writes `sitemap.xml` and `robots.txt`.
- `docs/`: the built site, with `style.css`, `site.js`, `slider.html` and the images.

After editing a page body, run `python3 build.py` and commit `docs/` with it.
