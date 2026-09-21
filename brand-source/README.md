# Brand source files

Inputs for `tools/make_assets.py`, which regenerates everything in
`site/assets/img/` and the favicons. Not served to visitors.

| File | What it is |
| --- | --- |
| `logo-mark-original.jpg` | The company logo mark as supplied by the owner. Traced into `site/assets/img/logo-mark.svg`. |
| `logo-full-original.jpg` | The full logo with wordmark and phone number, as supplied. Reference only — it is a phone screenshot, too low-resolution to use on the site, which is why the wordmark is re-set in Archivo. |
| `Archivo-*.ttf` | Static instances of [Archivo](https://fonts.google.com/specimen/Archivo), used to render the wordmark to outlines and to draw the social card. |

**Archivo** is © The Archivo Project Authors, licensed under the
[SIL Open Font License 1.1](https://openfontlicense.org/). The OFL permits
bundling, modification and redistribution with the font files; it does not
permit selling the font by itself.

The variable WOFF2 actually served to visitors is
`site/assets/fonts/archivo-variable-latin.woff2` (latin subset, 35 KB).
