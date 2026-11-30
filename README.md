# Academic Website — Version 18 (Pages CMS ready)

**Status: prepared locally; not yet uploaded or published to GitHub.**

This is the approved SFA-inspired purple academic site, reorganized so most recurring content can be updated from a graphical editor at [Pages CMS](https://app.pagescms.org/) without changing HTML.

## What the download contains

- `site/` — complete generated website, ready for preview; open `site/index.html` locally, or serve it from a local server.
- `templates/` — design/layout files that preserve the previously approved website appearance.
- `content/` — JSON files holding publications, presentations, research overview/cards, teaching appointments, mentorship, service, resource links, and biography.
- `.pages.yml` — Pages CMS editor configuration (a **hidden** filename; include it when uploading).
- `.github/workflows/publish-site.yml` — GitHub Actions workflow to rebuild the site after CMS saves and deploy it to GitHub Pages; also handles the previously planned monthly mathematics headlines.
- `assets/` — current CSS, mathematical images, resource thumbnails, news JSON and site JavaScript.
- `scripts/build_site.py` — creates the public `site/` folder from the CMS content and HTML templates.
- `scripts/check_site.py` — validates local links and the main CMS record counts.

The old on-site logistic calculator remains removed. Student tools are external links with thumbnails. The posters containing student contact information are not included. Cameron Johnson's research summary remains intentionally brief.

## One-time publication and editor setup

1. Create a **public** repository at [github.com/new](https://github.com/new), for example `academic-website`. You own and control the repository.
2. Upload **all contents** of this package to the root of the repository, including hidden `.pages.yml`, `.github/`, `templates/`, `content/`, `assets/`, and `scripts/`. Use the `main` branch. Do not upload the outer folder as a nested directory.
3. Go to GitHub repository **Settings → Pages → Build and deployment → Source: GitHub Actions**. The included `Build and publish academic website` workflow runs on pushes to `main`, builds the public pages from the content files, and publishes them. Your site URL will be listed by GitHub Pages once deployment succeeds.
4. Visit [app.pagescms.org](https://app.pagescms.org/), sign in using GitHub, and grant Pages CMS access to **this repository**. Select the repository and the `main` branch. Pages CMS should read `.pages.yml` and display the editable sections.
5. Open **Publications**, edit an existing publication (for example fix punctuation), and save. Pages CMS will commit the changed JSON file to GitHub. GitHub Actions should then rebuild and publish the website. Verify that the public site reflects the edit.

No paid server, database, or API key is needed for this arrangement. Pages CMS and GitHub may have account-specific service limits; consult their current plan descriptions before changing to a paid plan.

## Recurring updates

| CMS menu | What it edits | Where it appears |
|---|---|---|
| Publications | Titles, authors, DOI, year, source, featured checkbox | Publications page; selected homepage publications |
| Conference & Colloquium Talks | Talks, dates, venue, status, details, summary | Activities page; featured talks on web CV |
| Research Overview & Themes | Introductory text, four research cards and their tags | Research page |
| Teaching & Appointments | Teaching introduction and teaching employment timeline | Teaching page |
| Undergraduate Research | Public project summaries, student names, presentation highlights | Activities page |
| Professional Service & Outreach | Peer review, service and outreach items | Activities page |
| Student Resource Links | Link, category, description, thumbnail, target courses | Student Resources page |
| Homepage Biography | About Me paragraphs | Homepage |

**Editorial note:** Some less-frequently edited passages are still part of the page templates, e.g. the CV education section, grants, BIG SIGMAA panel card, research related-publications list, and some static homepage cards. These can be converted later or revised with ChatGPT. The above sections are genuinely CMS-driven, not just examples of fields.

## Monthly mathematics news

The publishing workflow checks the research-news sources on the **fifth of each month** and, if five suitable recent links are available, refreshes `assets/math-news.json`, commits it and publishes an updated site. If feeds fail, it retains the previous list. Automated selection is not independent verification of a mathematical breakthrough. The workflow also supports a manual **Run workflow** action.

## Local build and checks

Python 3.12 recommended:

```bash
python -m pip install -r requirements.txt
python scripts/build_site.py
python scripts/check_site.py
```

Then open `site/index.html` to preview. For full browser support, you can optionally run `python -m http.server 8000 --directory site` and visit `http://localhost:8000`.

## Security and privacy

- **Do not** upload private student records, email addresses, confidential manuscripts, or an unredacted CV.
- All JSON content and uploaded images in a **public GitHub repository** are public, even if not linked on the published website. A deleted file may remain in Git history.
- The CMS changes files in GitHub; it is not a private database or a separate hosting platform.
- Anyone with write access to your repository can change the live website; use GitHub's access controls accordingly.
- The monthly research-news headlines link to the original publishers rather than reproducing their articles.

## Current validation

- Static build runs with all eight pages.
- Local-file links and generated content counts pass `scripts/check_site.py`.
- A sample publication update was tested by regenerating the output and checking that the new entry appears.
- **Not yet verified live:** actual Pages CMS authentication and GitHub Pages deployment. Those require your GitHub authorization and repository.
