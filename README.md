# Haesong Seo — homepage

A small static academic website. Publications, talks, and teaching are generated from `CV/myresume.tex`; the introductory text is in `scripts/build.py`.

## Update

1. Edit `CV/myresume.tex`. Keep the existing section names, year headings, and `\resumeSubItem{}{...}` / `\resumeItem{}{...}` format. The generator supports the LaTeX commands currently used in these sections; unsupported commands cause an error rather than silently dropping content.
2. Run `python3 scripts/build.py` to refresh the HTML pages. Open `index.html` in a browser to preview.
3. To refresh the local PDF, run `pdflatex -interaction=nonstopmode -halt-on-error -output-directory=CV CV/myresume.tex` twice (requires a LaTeX installation with the packages used by the CV).
4. Commit and push the changes to `main`. The GitHub Actions workflow compiles the PDF and generates the pages again, then publishes them with GitHub Pages. Enable GitHub Pages with **Settings → Pages → Build and deployment → Source: GitHub Actions** first.

The published PDF is built from the TeX source during deployment. The checked-in PDF is not automatically updated by GitHub Actions; rebuild and commit it locally when you want the repository copy to match. The public repository exposes all committed files and history, including the CV source.

To update the home page's biography or interests, edit the `home` variable in `scripts/build.py` and rerun the generator.
