# Project photos

Drop finished-project photos in this folder and re-run `python3 tools/build.py`
(or just push — Netlify runs the build). The gallery page picks them up
automatically; no code changes needed.

**Accepted formats:** `.jpg` `.jpeg` `.png` `.webp` `.avif`

**Naming:** the filename becomes the caption, so name them descriptively —
`kitchen-remodel-lower-burrell.jpg` renders as "Kitchen Remodel Lower Burrell".

**Custom captions:** create `captions.json` in this folder to override any of
them:

```json
{
  "kitchen-remodel-lower-burrell.jpg": "Full kitchen gut renovation — Lower Burrell, PA",
  "tile-shower-plum.jpg": "Curbless tile shower — Plum, PA"
}
```

**Before uploading:** resize to about 1600px on the long edge and save at
~80% quality. Phone photos straight from the camera are 4–8 MB each and will
slow the page down badly. The gallery displays them at a 4:3 crop.
