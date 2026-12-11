# User guide source

`guide.html` is the source of `docs/Founder-Skills-User-Guide.pdf`. It uses the images in `docs/images/`.

Rebuild after editing (any Chromium-based browser works):

```bash
cd docs/guide
google-chrome --headless=new --no-pdf-header-footer --allow-file-access-from-files \
  --print-to-pdf=../Founder-Skills-User-Guide.pdf guide.html
```

The layout expects the Inter font; without it the browser falls back to Helvetica or Arial and page breaks may shift. Check every page after rebuilding.
