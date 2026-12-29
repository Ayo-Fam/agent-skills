---
name: ai-image
description: "Generate still images (product shots, social posts, thumbnails, banners, mockups, textures). Not for video (ai-video), or logo and identity design (a design skill)."
user-invocable: true
argument-hint: "[use-case] [description] [output-dir]"
---

# AI Image Generator - verify the render, not the response

Generate stills for a stated business use case. Design intent before style; the file on disk is the
evidence, never the API's success.

## Steps

1. **Select an available image tool** and follow its contract. Require `GEMINI_API_KEY` only for
   the Gemini API path; a missing Gemini key does not block another authorized provider. If no
   authorized tool or credential exists, stop and report that blocker; do not substitute an
   unapproved paid provider or fake the image. Each generation is a paid call: one image per
   requested ratio is fine under an authorized provider, but get the owner's approval before a
   batch of 3+, stating image count and provider. Regeneration is a paid call: up to 2 regenerations
   are covered only when the approved budget includes them; otherwise ask.
2. **Build the prompt** from the matching template; fill every `[bracket]`. Define what the viewer
   should feel or do *before* choosing a style; elements serving no purpose are noise - cut them.
   If no template matches the use case, state the nearest template you will use, or ask for the
   aspect ratio when none is close.
3. **Set the aspect ratio** to the template's value for the placement.
4. **Generate** - a single call, or for 3+ images import `generate_batch` from the batch helper (it is a
   module with no command line; see Batch generation).
5. **Run the 10-second test** - a fresh viewer must name the one idea in ≤10s. If not, cut elements
   and regenerate. This is a human judgment check, not an automated one.

## Models

Imagen is shut down in the Gemini API, and `gemini-3-pro-image-preview` is retired (Google image
docs and deprecations page, https://aistudio.google.com/docs/image-generation, checked 2026-12-08).
Current Nano Banana models:

| Model | Google's description |
|-------|----------------------|
| `gemini-nano-banana-3` | Nano Banana 3 - latest; Google says to use it for new projects |
| `gemini-nano-banana-2.1` | Nano Banana 2.1 - an update to Nano Banana 2 |
| `gemini-3.1-flash-image` | Nano Banana 2 (also offers a 512px size tier) |
| `gemini-3.1-flash-lite-image` | Nano Banana 2 Lite |
| `gemini-3-pro-image` | Nano Banana Pro |
| `gemini-2.5-flash-image` | Nano Banana, legacy (earliest shutdown 2027-03-15) |

Choice: keep the model the project already calls while the provider still lists it; otherwise use the newest listed model. Pick a cheaper or faster model from the table only when the request states a speed or cost limit, and name the model used in the report. When the request states no aspect ratio and no template fits it, ask for the ratio instead of defaulting.

Current examples call the Interactions API; Imagen migrations move to `generate_content`. Confirm
the ID, API and account access against current docs before submitting.

## Use-case prompt templates (fill every bracket)

- **Product** (3:4): `Professional e-commerce product photography of [product], placed on [surface], [brand aesthetic] style, studio lighting, clean [color] background, 4k quality`
- **Social** (1:1 feed / 9:16 story): `[Platform]-optimized visual of [subject], [mood] aesthetic, vibrant colors, engaging composition, [brand] style`
- **Hero/banner** (16:9): `Editorial [industry] photography, [subject], [lighting], [mood] atmosphere, magazine campaign quality, widescreen cinematic`
- **Lifestyle** (4:3 or 16:9): `Lifestyle photography of [person] using [product], [setting], natural lighting, authentic and aspirational`
- **Mockup** (varies): `Professional mockup of [item] with [design] displayed, [setting], photorealistic, clean presentation`
- **Texture** (1:1): `Seamless [material] texture, [palette], [style] aesthetic, tileable pattern, high resolution`

## Batch generation

Use [the batch helper](scripts/batch_images.py): `generate_batch(jobs, output_directory, render)` with jobs
like `{"filename": "hero.png", "prompt": "...", "ratio": "16:9"}` and a provider adapter
`render(prompt, ratio)` that returns bytes. It rejects an empty or malformed job list before any provider call,
consumes every Future, fully decodes with Pillow, checks the requested ratio (width/height within an absolute 0.01), publishes without
replacing existing files and journals each success/failure. A larger mismatch is kept as
`<stem>.ratio-mismatch.<ext>` with status `ratio_mismatch` (paid output is never deleted). Run the helper
and its caller through uv with Pillow pinned (uv fetches it into its own cache, nothing
is installed machine-wide, and Pillow 13 needs Python 3.11 or later, so not the macOS system Python):

```bash
uv run --no-project --python '>=3.11' --with pillow==13.0.0 python "<skill-dir>/scripts/batch_images.py" --check   # preflight: prints "Pillow 13.0.0 ready"
PYTHONPATH="<skill-dir>/scripts" uv run --no-project --python '>=3.11' --with pillow==13.0.0 python your_batch_driver.py                              # the driver imports generate_batch
```

Run the preflight before submitting paid work. Exit 1 with a `blocker:` line (Pillow not importable or another
version), or the shell reporting that `uv` is not found, stops the batch: a missing Pillow is a blocker to report, not a reason to
skip decoding or to install something else. Preflight one image per
requested ratio and record the provider's actual pixel size before batching. Preflight the provider's current model/schema; table IDs are examples, not
proof of account availability. A partial batch is not complete and is not automatically resubmitted.

After interruption, reconcile the manifest with actual output hashes before generating again.
An image published just before a crash may exist without its journal record. Do not overwrite it
or assume the absence of a record means no provider charge occurred.


Editing an existing image: pass the source image and edit prompt to an available authorized image-editing tool; verify its current contract.

## Design principles (apply, don't decorate)

- **Temporal flow** - Impact (highest-contrast element draws first) → Linger (supporting proof holds
  the eye) → Release (a low-density zone resets attention).
- **4-8-16 spacing** - 4px micro gaps, 8px element gaps, 16px section breathing room; multiples of 4
  read as intentional.
- **Ownability gap** - scan 10–20 competitor visuals, name the repeated pattern, then occupy space
  they haven't taken.
- **Functional color** - assign roles (Action = CTA, Communicator = key text, Anchor = structure,
  Neutral = breathing room), not taste.

For batches, consume every Future result and record per-item success/failure. Decode each complete image before success, publish through unique temporary files with no-overwrite behavior and retain a manifest for interrupted-run recovery.

## Output

The image file(s) at the output directory (default: cwd), named by use case, in the template's aspect
ratio and a web format. Report each file path, its model, its aspect ratio and its verified pixel size; for a batch, add per-job status (complete, ratio_mismatch, failed). State plainly if the render was not viewed or the check was blocked; when nothing was generated, say so and that no render was viewed or verified. A model ID is reported as the pick to confirm against the provider's current docs and the account, never as available. For a product shot, name the template used and fill its brackets from the product details supplied.

## Verify

```
file <output-image>      # identifies the file; it does not fully decode pixel data
uv run --no-project --python '>=3.11' --with pillow==13.0.0 python -c "import sys; from PIL import Image; im=Image.open(sys.argv[1]); im.load(); print(im.size)" <output-image>   # full decode; prints (width, height)
```

The second command must exit 0 and print a size whose width/height is within 0.01 of the requested ratio.

Pass = the file exists, is non-zero, decodes, its dimensions match the requested aspect ratio, and
the focal subject is the requested product with no garbled text or warped geometry. A base64 response
written to disk that does not decode is a FAIL - regenerate, don't ship it.

## Constraints

- NEVER claim an image is good without viewing the actual render - prompt inference is not evidence.
- NEVER ship an image that fails the 10-second test; an unreadable hierarchy is a failed deliverable.
- NEVER hardcode `GEMINI_API_KEY` or print it in logs or reports - read it from the environment.
- NEVER start a paid batch without the owner's approval of the count and provider. Regeneration is a paid call: up to 2 regenerations are covered only when the approved budget includes them; otherwise ask. A partial batch is reported, not silently resubmitted.
- NEVER use a real person's likeness or another brand's logo in a prompt unless the owner supplied it and has the rights.
- NEVER choose colors by taste when a functional role is available.
