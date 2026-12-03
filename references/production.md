# Production data and visual decisions

Keep project canon out of the reusable skill. Put per-story character names, costume states, places and seating in a local reference bible.

## Source-indexed storyboard

Index nonempty source blocks split on blank lines, including the title if present. Each beat records its source indices. Cover every block once or explain its treatment; multiple panels can cover one block, but a coverage count alone does not prove faithful adaptation.

```json
{
  "chapter": 1,
  "title": "Source chapter title",
  "characters": [{"key":"student-a","name":"Source name","ref":"refs/student-a-classroom.png"}],
  "segments": [{
    "id":"c001-s01",
    "source_paragraphs":[2,3],
    "panels":[{
      "beat":"A single instant/action and its narrative purpose",
      "art":"English staging description for wordless art",
      "characters":["student-a"],
      "location":"classroom-front",
      "dialogue":[{"speaker":"student-a","text":"Exact source speech","kind":"speech"}]
    }]
  }]
}
```

Use action→response→consequence rather than a sequence of attractive portraits. Preserve meaningful flashbacks as visual scenes when they explain an emotional turn. Distinguish actual events, memories and imagined wishes with color/framing; do not present a wish as an event that already happened.

## Reference input limits

Many image-generation tools cap the number of reference image paths per call (for example, five in Codex imagegen). Check the active tool's actual limit before a large batch. If a scene needs more references, lay out unchanged reference sheets in clearly labeled contact boards (up to four identities per board), preserving readable face and costume detail. Map every character to its board and tile in the prompt; retain the individual source paths in the manifest. Keep style and environment references distinct. Inspect the boards and never silently drop a recurring identity to satisfy the limit.

## Final-page annotations

After seeing the generated image and choosing native crop rectangles, record a mouth point and protected face/gesture rectangles for each visible speaking character. Transform coordinates consistently from raw image to crop to final page. Do not annotate a generic left/right side before seeing where the face actually landed.

```python
from balloon_geometry import render_balloon
g = render_balloon(
    "question", body=[40,80,460,220], mouth=[730,420],
    face=[660,320,170,210], obstacles=[[520,390,70,100]],
    out_dir="lettering")
# Place PNG at g['asset_box']; the text belongs inside the BODY box,
# not the enlarged asset box that includes its tail and transparent padding.
```

The helper's coordinate units are final page pixels. `mouth=None` makes a tail-free ellipse. An offscreen line uses a verified panel-edge/directional anchor and metadata naming the source speaker/panel. A group line uses an explicit group layout, not an arbitrarily chosen student mouth.

Protected-art rectangles are author-supplied observations, not computer-vision detections. If no unobstructed short tail is available, reposition the body. Do not drop the obstacle or fake a different face anchor merely to make the check pass.

## Typography and visual review

At a 1000px design width, 34px dialogue displays around 13px in a 390px reading column. Measure actual font metrics; add space or split a beat instead of shrinking dense dialogue. Check line breaks by words/phrases and preserve Vietnamese diacritics and source punctuation.

Review the final bubble silhouette too: a mathematically correct curve can still form an unattractive nub or ribbon. Correct body placement first. Reserve shout, whisper, jagged, black-fill and thought styling for a narrative reason; complexity alone is not quality.

Compare source speech units with concatenated rendered speech after normalizing linebreaks. Keep internal narration separate so added adaptation text is not accidentally presented as a character's spoken claim.

For physics, inspect joints and contact shadows, object grips, feet/chair support, motion direction, projectile continuity and light/shadow direction. Fantasy effects can be stylized while remaining spatially and temporally consistent.
