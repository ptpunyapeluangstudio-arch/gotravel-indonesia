# GoTravel Indonesia

Static website: HTML, CSS and a little JavaScript. `python3 build.py` (standard library only) builds `public/` from `src/`.

## Before launch: replace the sample data

- [ ] `src/site.json`: legal name, domain, WhatsApp, phone, email and address (all placeholders now)
- [ ] `src/pages/about.html`: company story, licence and memberships
- [ ] `src/tours/*.md`: the client's real tours
- [ ] `public/assets/img/photos/`: the illustrations are placeholders for the client's photos
- [ ] `public/assets/img/`: `logo.svg`, `favicon.png`, `apple-touch-icon.png` and `og.jpg`
- [ ] Social media links in the footer of `src/layout.html`
- [ ] `public/_headers`: remove `X-Robots-Tag: noindex` so search engines can index the site

## Edit the site

1. Change the content in `src/`, or the design in `public/assets/`. The colours are at the top of `style.css`.
2. Run `python3 build.py`.
3. Commit everything, including `public/`, and push to `main`.

After changing CSS, JavaScript or icons, raise `VERSION` in `build.py` so visitors get the new files.

- `src/layout.html`: header, footer and SEO tags
- `src/pages/*.html`: one file per page
- `src/shared/*.html`: blocks used on several pages
- `src/tours/*.md`: one file per tour; the file name becomes the address
- `src/photos.json`: caption, alt text and sizes of the pictures

Each day of a tour looks like this. `BLD` stands for breakfast, lunch and dinner:

```
## 2 | Borobudur and Prambanan | BL | Hotel name (optional)
What happens on this day.
```

## Preview locally

```bash
python3 -m http.server 8000 -d public
```

## Deploy on Netlify

`netlify.toml` publishes `public/` without a build step.
