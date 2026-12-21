# SafeSteps staging site

**Staging link (once GitHub Pages is on): https://aeroassistindustries.github.io/safesteps-staging/**

Static website for SafeSteps, the free nonprofit personal safety app.

## Pages

| Page | Path |
| --- | --- |
| Home | `/` |
| Features | `/features/` |
| Android early access (real app screens), English and Spanish | `/early-access/`, `/es-acceso-anticipado/` |
| Travel mode | `/travel/` |
| Room Monitor | `/room-monitor/` |
| Connected Camera | `/connected-camera/` |
| How it works | `/how-it-works/` |
| App screens | `/app/` |
| Who it is for | `/who-its-for/` |
| Launch cities | `/cities/` |
| For agencies | `/agencies/` |
| Agency FAQ and glossary | `/agency-faq/` |
| Campus programs | `/campus/` |
| Safe-place partners + staff guide | `/safe-places/`, `/safe-place-guide/` |
| Volunteer | `/volunteer/` |
| About | `/about/` |
| Support SafeSteps | `/support/` |
| Privacy promise | `/safety/` |
| Safety guides (index + 9 guides) | `/guides/`, `/guide-*/` |
| Interactive demo | `/demo/` |
| Safety plan builder | `/safety-plan/` |
| Safety check quiz | `/safety-check/` |
| Family sharing agreement | `/family-agreement/` |
| Search | `/search/` |
| Spanish (home, help lines, privacy promise, night-walk guide, waitlist) | `/es/`, `/es-*/` |
| Help lines | `/resources/` |
| FAQ | `/faq/` |
| Press and brand | `/press/` |
| Contact | `/contact/` |
| Waitlist | `/waitlist/` |
| Privacy policy | `/privacy/` |
| Terms of use | `/terms/` |
| Community guidelines | `/community-guidelines/` |
| Government requests | `/government-requests/` |
| Security | `/security/` |
| Accessibility | `/accessibility/` |

## How it is built

Page content lives in `src/pages/*.html` (a few header lines, then the page body). `src/site.css` and `src/site.js`
are shared by every page. `tools/build.py` adds the header, footer, page title, description, breadcrumbs,
structured data, `sitemap.xml` and `robots.txt`, and writes the finished site.

    python3 tools/build.py https://YOUR-DOMAIN/ OUTPUT_FOLDER                 # hidden from search engines
    python3 tools/build.py https://YOUR-DOMAIN/ OUTPUT_FOLDER public pretty   # live: searchable, clean /page/ links

Edit files in `src/`, then rebuild. Do not edit the built pages by hand.

## Not connected yet

- The waitlist, contact, agency, safe-place and volunteer forms open the visitor's email app addressed to info@safesteps.app. They do not save sign-ups.
- There is no online donation checkout. The Support page asks donors to write in.
- The app-store links do not exist yet; every call to action goes to the waitlist.

## Launch switches

1. Rebuild with the real domain plus `public pretty`.
2. Connect the forms to an email or form service and update the "Opening your email app" message in `src/site.js`.
3. Have counsel review `privacy`, `terms`, `community-guidelines` and `government-requests`, then update the "Last updated" dates.
4. Add retention periods to the privacy policy before the app launches.
5. Add the EIN and a donation link to the Support page.
