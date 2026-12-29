---
disable-model-invocation: true
name: video-produce
description: "Produce finished video through AI generation, FFmpeg assembly, formatting, and packaging. Publishing is approval-gated. Excludes raw clip generation, deterministic rendering, and retention strategy."
user-invocable: true
argument-hint: "[brief-description] [format: reel|demo|ad|hero]"
---
# Video Produce - an assembled cut, never concatenated raw clips

Generate clips with AI, assemble them with FFmpeg, package the finished cut for its destination.
Needs FFmpeg on PATH and an output scaffold (`video/raw`, `video/final`, `video/thumbnails`). Clips
come from the `ai-video` skill, which owns model choice and the submit/poll flow - never hardcode a
model endpoint here, and surface its own error if the API is unreachable. When the brief supplies real
photos or footage (client or project proof), make the clips from them with FFmpeg motion (zoompan or
pan-crop) and skip `ai-video`; generated clips never stand in for completed client work.

## Pipeline (the produce process)

1. **Pick model + format** - resolve supported generation through `ai-video`; the destination sets aspect
   ratio and duration.
2. **Generate clips** via `ai-video`. For an ad, generate 3 clips to a hook → value → CTA structure.
   A clip off-brief means a weak prompt - regenerate that clip with a tighter one (subject + camera +
   lighting); don't ship the miss. After 2 regenerations of a clip, stop and report.
3. **Assemble** - FFmpeg concat/overlay/crop into `video/final`. Clips with mismatched codecs or
   resolutions must be normalized (re-encoded to a common format) before a `-c copy` concat: a mismatched
   concat exits 0 and still decodes, so compare each clip's `ffprobe` width, height, frame rate and codec
   first, and the output duration against the sum of the inputs after.
4. **Package** - apply the hook the brief names (long-form opener, short-form opener or scroll-interrupt); the
   first 5–15s must earn the watch. Thumbnail + title, mobile-first readable at 120px, ≤3
   colors, not covering the hero, not repeating the title. Check it by viewing the thumbnail scaled to 120 px
   wide and confirming the text reads. Unreadable overlay text at mobile size →
   increase size and add a stroke or box, then feed-test again.
5. **Prepare a distribution checklist** - processing checks, thumbnail/title preview, a question
   comment, app smart-links, and a community-post draft. Upload, pinning, and scheduling require
   authorization covering those external actions. Producing a video does not authorize publication.
6. **Verify and hand off** - publishing to a live platform is operator-gated.

Model availability, parameters and output transport belong to `ai-video`'s current provider
preflight. Do not maintain a second model table or infer availability from old generation timings.

**Formats** - Product demo (5–8s): slow dolly/orbit, clean bg, studio lighting; prompt "Cinematic
slow orbit around [product] on [surface], [lighting], studio product video". Social reel (8–15s,
9:16): lifestyle, energetic; "Vertical video of [scene], [action], [mood], social content, trending
aesthetic". Brand hero (5–10s, 16:9): cinematic, aspirational; "Cinematic [scene], [camera movement],
[lighting], brand campaign film quality". Ad spot (5–15s): hook → value → CTA across 3 clips with
text overlays.

```bash
ffmpeg -f concat -safe 0 -i filelist.txt -c copy output.mp4                                                      # concat clips; -safe 0 is required for absolute paths or names with spaces
ffmpeg -i input.mp4 -vf "drawtext=text='SHOP NOW':fontsize=48:fontcolor=white:x=(w-text_w)/2:y=h-100" out.mp4    # text overlay
ffmpeg -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" vertical.mp4  # to vertical (pad)
```

Check `ffmpeg -filters | grep drawtext` first: Homebrew builds can lack it; fall back to rendering text
to PNG and using `overlay`. Pad or letterbox to change aspect ratio; never crop text-bearing sources.

Retention and content strategy are out of scope for this production workflow.

## Output contract

A finished, formatted MP4 in `video/final/` matching the brief and the destination spec, with source
clips in `video/raw/` and a thumbnail in `video/thumbnails/` (by default a frame extracted with ffmpeg; generated art only
through `ai-image` with its spend approval). Report the format produced, the
destination spec it meets, and the unpublished status.

## Verify

- **Finished, not raw** - the output is an assembled cut (trims, transitions, overlays).
- **On-brief** - subject, length (±10%), and purpose match; probe with `ffprobe` for
  duration/resolution.
- **Destination spec** - aspect ratio, duration, and container match the target platform.
- **Audio aligned** - voiceover/music/captions sync to the visuals; no clipping or dead air.
- **Whole-file decode** - run `ffmpeg -v error -xerror -i <final.mp4> -f null -`; inspect all joins
  for timestamp gaps and audio drift. Metadata or a good first frame does not establish a clean cut.
- **Captions** - review names, numbers and negations against the audio; an accurate-looking subtitle
  that reverses meaning fails delivery. See [W3C caption guidance](https://www.w3.org/WAI/media/av/captions/).

## Constraints

- Publishing, uploading, pinning, commenting and scheduling on an external platform need operator approval naming that action; a finished local cut is not approval. Stop at the drafted checklist.
- Paid generation runs only through `ai-video`'s account-verified preflight and its approval for spend; do not submit a clip from here. Each regeneration is new spend, so confirm it falls within the approval.
- Generated clips never stand in for client or project proof; when the brief supplies real footage or photos, use those and skip generation.
- Never ship concatenated raw clips as "produced", and never upload before the thumbnail has been previewed at mobile size.
- Never ship repetitive thumbnails or recycled title structures, and never blame shadowbanning - reduced reach is usually low CTR or retention; fix the creative.

## Scope and routing details

Produce a complete video end-to-end - orchestrate AI generation (via ai-video, which owns model choice), assemble with FFmpeg, format for the destination, and package for upload. Use when producing finished video content, a product video, or a social reel through the generate-then-assemble pipeline, or /video-produce. NOT the deterministic HTML/CSS render engine, NOT raw AI clip generation alone (use ai-video), NOT the deep organic-retention content strategy/craft. Publishing a finished video to an external platform is operator-gated.
