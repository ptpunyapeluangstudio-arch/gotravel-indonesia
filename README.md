# GoTravel Indonesia

Static website: HTML, CSS and a little JavaScript. `python3 build.py` (standard library only) builds `docs/` from `src/`.

## Before launch: replace the sample data

- [ ] `src/site.json`: legal name, domain, WhatsApp, phone, email and address (all placeholders now)
- [ ] `src/pages/about.html`: company story, licence and memberships
- [ ] `src/tours/*.md`: the client's real tours
- [ ] `docs/assets/img/photos/`: add the missing photos (entries in `src/photos.json` whose alt text starts with "Illustration:" are hidden), and confirm the right to use every photo
- [ ] `docs/assets/img/`: `logo.svg`, `favicon.png`, `apple-touch-icon.png` and `og.jpg`
- [ ] Social media links in the footer of `src/layout.html`
- [ ] `src/site.json`: set `domain` to the own domain and `preview` to `false`, so search engines can index the site; also remove `X-Robots-Tag: noindex` from `docs/_headers` if you use Netlify

## Edit the site

1. Change the content in `src/`, or the design in `docs/assets/`. The colours are at the top of `style.css`.
2. Run `python3 build.py`.
3. Commit everything, including `docs/`, and push to `main`.

After changing CSS, JavaScript or icons, raise `VERSION` in `build.py` so visitors get the new files.

- `src/layout.html`: header, footer and SEO tags
- `src/pages/*.html`: one file per page
- `src/shared/*.html`: blocks used on several pages
- `src/tours/*.md`: one file per tour; the file name becomes the address
- `src/fleet.json`: rental vehicles, with pictures in `docs/assets/img/fleet/`
- `src/photos.json`: caption, alt text and sizes of the pictures

Each day of a tour looks like this. `BLD` stands for breakfast, lunch and dinner:

```
## 2 | Borobudur and Prambanan | BL | Hotel name (optional)
What happens on this day.
```

## Preview locally

The links include the GitHub Pages folder, so serve the site under that name:

```bash
mkdir -p /tmp/preview && ln -sfn "$PWD/docs" /tmp/preview/gotravel-indonesia && python3 -m http.server 8000 -d /tmp/preview
```

Then open http://localhost:8000/gotravel-indonesia/

## Deploy

GitHub Pages publishes the `docs/` folder of `main` (Settings > Pages). Every push to `main` goes live.
`domain` in `src/site.json` must match the address of the site, because the links are built from it.
