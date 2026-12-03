# AutoManga integration notes

Use an existing healthy local instance or inspect the installed app before assuming ports/paths. Do not configure image-generation services or copy credentials when images are supplied by built-in imagegen.

Machine-facing operations used by this workflow:

- `POST /api/agent/projects` with `name` creates a separate production.
- `POST /api/assets/file` multipart `file`, `kind`, `project_id` stores an image without assigning it to a storyboard panel; response contains `url`.
- `POST /api/assets/upload/{project}/{panel}` binds a stored image to an existing panel.
- `POST /api/projects/save` accepts native `panels`, `composerPages`, and `settings`.
- `GET /api/agent/projects/{project}/pages/{page}/preview.png?scale=1` renders a native preview.
- `POST /api/agent/export` with `project_id`, `format:"both"`, `scale`, `page_numbers:false` writes native PNG/PDF/ZIP.

Read installed code if an endpoint differs. Work inside the authorized project and preserve previous accepted versions.

## Geometry and editable elements

Pages have pixel `width`/`height`. Element `x`,`y`,`width`,`height` are percentages of the PAGE, not image pixels. A `cropArea` is fractions of the SOURCE image (`x`,`y`,`width`,`height` in 0–1). Native crop rectangles let one wordless strip supply several independently placed panels without editing its raster pixels.

Text elements use `content`, `fontFamily`, `fontSize`, `textAlign`, `direction:"horizontal"`, `color`, `zIndex`. Speech body and tail can be a transparent image element; text remains a separate native element above it. Keep its text bounds within the body; do not use the entire alpha image's bounds as the text box.

Current native bubble presets can use inverted `top`/`bottom` tail semantics, default CJK fonts and automatic text shrinking. Avoid guessing these behaviors. For precise ownership use custom geometry; for Vietnamese use a font verified in the exporter and do not count autoshrunk text as fitting.

The Pillow image resolver does not import SVG directly. Keep original SVG assets and rasterize to transparent PNG before upload. Check alpha survives native export.

## Export and reader

Inspect native exports rather than assuming the narrow Composer canvas matches the final aspect ratio. Save a native project backup and verify actual TEXT properties in the app.

A very tall concatenated WebP cannot exceed 16383px on either edge. Full chapters should be streamed as multiple reader images or split files, not forced into one overlong WebP. A continuous HTML reader can display chunks without artificial page gaps while keeping a per-segment PDF for sharing.

Verify actual reader image loads, no horizontal overflow, readable 390px content column, chapter navigation and optional raw-art view. For PDFs, rasterize and inspect every page after the final update. Preserve both technical checks and honest visual findings.
