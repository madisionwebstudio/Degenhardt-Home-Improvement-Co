# Degenhardt Home Improvement: website

Static site for Degenhardt Home Improvement Co., Inc. (Madison, WI). Plain HTML and CSS, no framework, almost no JavaScript.

## Editing and building

All page content lives in `build.py`, and the homepage body lives in `src/home-main.html`. Styles live in `css/site.css`.

```
python3 build.py
```

This regenerates every page, plus `sitemap.xml`, `robots.txt` and `favicon.svg`. Don't hand-edit the generated `index.html` files; your changes will be overwritten.

## Pages

| Path | Page |
|---|---|
| `/` | Homepage |
| `/roofing/`, `/siding/`, `/windows/`, `/gutters/`, `/soffit-fascia/`, `/decks/` | Service pages |
| `/areas/` and `/areas/<city>-wi/` | Service-area index plus 10 city pages |
| `/about/`, `/contact/` | Company pages |
| `/privacy/`, `/thank-you/`, `/404.html` | Utility pages (thank-you and 404 are noindex) |

## Hosting

Upload the folder as-is to any static host (Netlify, Cloudflare Pages, GitHub Pages, cPanel). The estimate form uses Netlify Forms, which needs no setup on Netlify. On another host, set `FORM_ACTION` in `build.py` to your form handler (Formspree, for example) and rebuild.

## Before launch (search build.py and src/ for "REPLACE")

1. `SITE`: the real domain (used by canonical links, schema, sitemap and robots.txt).
2. `HOURS_ROWS` and `HOURS_SCHEMA`: must match the Google Business Profile exactly.
3. `GEO`: verify the coordinates in Google Maps.
4. `SAME_AS` and `REVIEW_URL`: the real Google and Facebook URLs.
5. Map embeds: in the homepage footer area and on the contact page.
6. Photos: replace every `.ph` placeholder with a real photo and keep the alt-text pattern (service + city). Add `/images/og-madison-roofing.jpg` (1200×630) and `/images/logo.png`.
7. Reviews: paste real Google reviews verbatim into the homepage slots. Never write or edit testimonials.
8. Owner review of copy: service details, materials offered, warranty wording, About-page history, license numbers and certifications.
9. City pages: add real local projects and reviews to each one. Local proof is what makes these pages rank and keeps them from reading as thin.
10. Submit `sitemap.xml` in Google Search Console.
