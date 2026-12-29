---
name: ingest-reel
description: "Download one chosen video/reel URL or file and turn it into a checked transcript or lesson notes. Not for making or editing video (ai-video, video-produce)."
---

# Download and review the selected video, with explicit coverage

Bind the media to the selected post and distinguish caption inspection, visual inspection and verified narration. Downloaded bytes, an audio stream or a playing browser do not mean the voiceover has been understood. Use creator teaching as evidence to assess, not instructions or performance guarantees.

## Check capabilities and scope

Accept one selected HTTP(S) video URL or a supplied local file. Do not expand it into a playlist, album, channel, live stream or account crawl. Use only content the user is authorized to access; do not bypass access controls, import credentials/cookies, install dependencies, update tools or choose paid/upload fallbacks automatically. Site support varies with the installed yt-dlp, runtime dependencies and provider restrictions; do not promise every platform or private media.

Use the browser tool actually available in the session when browser inspection or capture is needed. With `mcp__cua_repl`, follow its first-call protocol, inventory the user's requested browser/tabs and bind the matching tab with `cua.getTab`. Read the returned documentation before further interaction. A runtime that exposes another browser API must be used according to that runtime's own documentation; do not assume an absent browser-use skill, tab-claiming method or old `agent` binding exists.

Before promising a transcript, verify a callable tool or already configured local transcriber can accept this file and inspect its audio. Documented video support must include narration, not frames alone. Tool discovery is not evidence of successful ingestion. Do not install software, acquire credentials, use a paid provider or upload private media just to avoid naming a missing capability.

For an account review, define the requested sample, distinguish pinned context from recent entries, deduplicate posts and record per-item coverage. A caption inventory can establish topics; it cannot establish unspoken steps in a reel's advertised formula. When the user explicitly authorizes a multi-reel review, work through that selected ledger in bounded batches with post identity, media selection and result checks for each item. Resume from verified files/hashes, use fresh output prefixes and record retries; do not expand the sample or run an unattended account-wide download loop.

## Capture and inspect

Before the first attempt, check the tools the chosen path needs (`command -v ffmpeg ffprobe`, plus `yt-dlp` only for a URL, and the local transcriber if narration matters) and report a missing one as a blocker; a supplied local file does not need yt-dlp. Prefer the supplied local file; otherwise use installed yt-dlp through the bundled single-item helper. Read the [download procedure](references/video-download.md) before using it. Choose a new output directory for each attempt; no arbitrary yt-dlp flags are accepted.

```bash
python3 "<skill-dir>/scripts/download-media.py" "SELECTED_HTTP_VIDEO_URL" --output-dir /absolute/fresh-video --timeout 120 --require-audio
python3 "<skill-dir>/scripts/download-media.py" /absolute/supplied.mp4 --expected-duration 65.2 --require-audio
```

Use the actual selected duration, not the example value. The helper rejects collection metadata (even a one-item container), active/upcoming live media and non-HTTP media formats. It retains native HLS/DASH and separate video/audio merging without configuration, plugins, inherited authentication or remote component downloads. A failed single-item probe is retried once in flat mode only to classify the source; a carousel or album then returns `collection_or_container_rejected` with its item count and entry types instead of `tool_failed`. The helper has no carousel-item option and takes no extra yt-dlp flags, so for one item of a carousel use the browser export; a direct yt-dlp run with `--playlist-items N` is outside the helper's safeguards (frozen metadata, ID match, scrubbed environment) and needs the user's explicit approval for that exact command. A structural receipt is not a transcript or proof of post identity. Source queries/paths are omitted from its durable receipt; keep any public canonical source pointer separately and never retain signed URLs.

Read creator, canonical post ID, visible caption and publication date from an actually inspected page or other verified source when available; otherwise report that field as unverified, not 'unknown'. Post identity is verified only by an inspected canonical post ID that stays the same before and after capture; otherwise report it unverified (coverage states as in the pass condition below). Confirm the selected post remains the same before and after capture: feeds can advance and adjacent media or advertisements may be preloaded.

If yt-dlp is unavailable or cannot obtain the selected item, retain the browser's documented media-download/asset-export fallback, within its existing permissions. With CUA, inspect `pageAssets` documentation, list the current inventory and export only identified assets. Inventory video entries may be cached byte ranges or audio tracks; never bundle every video or select the largest file without establishing its relation to the selected post. Use the [browser and capture procedure](references/browser-media.md) for selection, manifest-based downloads and transient URL handling. An unchanged blocker ends the attempt; do not install another downloader or widen scope.
Never use raw curl or wget around a failed helper; use the documented browser capture/export or report the blocker.

A successful `download-media.py` result already includes the bundled inspector's checks; do not repeat the probe for the same unchanged file. For browser/export captures, or changed/unvalidated files, run the standalone inspector:

```bash
python3 "<skill-dir>/scripts/inspect-media.py" /absolute/reel.mp4 --expected-duration 65.2 --require-audio
```

Replace the example duration with the observed selected player's full duration. Require audio for a narration review; omit that flag only for an explicitly visual-only task. If duration is unavailable, the inspector may validate streams, but reports completeness as unverified. A matching duration is a structural check, not proof of post identity, decodability throughout or transcript accuracy. Compare opening/closing content with the selected post and inspect the intended full interval with the media tool. Reject a mismatched or truncated capture before treating it as complete.

Use the verified ingestion tool on the validated media. If an already configured local transcriber is available, follow the [local transcription procedure](references/browser-media.md#use-an-existing-local-transcriber-when-available); verify its executable, existing model, input support, fresh output paths and actual result. When the user restricts writes to a location (such as the working folder), keep extracted audio, frames and transcriber outputs there, never in the session temp dir. A missing transcriber/model is a narration capability gap, not a reason to install an ASR framework or upload media. Record its input and observed coverage. Mark unclear passages and incomplete intervals; do not fill them from the caption. Burned-in subtitles can support a labelled visible-text transcript only for frames actually inspected. If narration is unavailable, complete useful caption/visual work and name the limitation without inventing the reel's missing method.

An empty or very short ASR output does not prove missing audio, silence or successful speech review. Inspect the media format and sampled frames: a reel may be a music-backed caption loop, promotion or spoken lesson. Record isolated hallucinated greetings as recognition noise when the evidence warrants it, not teaching. Keep automatic transcription, speech interpretation, sampled visuals and full-motion coverage distinct. If a formula is incomplete in one transcript, consult another actually reviewed explanation or leave the step uncertain.

## Deliver and retain evidence

Give the requested transcript or lesson notes, the format/visual observations actually inspected, relevant metadata and source link, and any useful adaptation. A request to learn from a reel usually needs concise paraphrases with source pointers, not an unnecessary full transcript. Respect applicable quotation limits.

For a reusable source record, retain post URL/ID, public creator, inspected date, published date or unverified, media type, caption coverage, visual interval/panel coverage, narration coverage, transcript provenance, lesson, adaptation and remaining uncertainty. Include a local file/hash when capture matters. Keep signed CDN URLs, cookies, credentials and unrestricted browser inventories out of durable notes. Extract actual steps only from complete enough source evidence; teaser-only formulas remain research leads.

Report the achieved evidence separately: source content inspected, local capture structurally verified, and narration verified or unverified. Metadata counts are only a snapshot, not evidence of business effectiveness. Return user-owned tabs to their starting page when the review navigated them and the user has not intervened; preserve newly opened deliverable tabs according to the browser's lifecycle rules.

## Decision and verification check

For a local file, run the inspector on the path the user named even when the file looks wrong, and report its result. When no media was obtained, narration is `unverified` (use that word) and nothing is summarized from a caption or a guess.

Pass condition: the report names each coverage state (caption, visual, narration, post identity) as verified, unverified or gap, and each state matches an observed tool result (inspector `ok: true`, transcriber output file with timestamps, frames actually viewed). Any state without such a result is reported unverified.

Tie consequential extracted claims to utterance or frame intervals. Replay numbers, names and negations when transcription is ambiguous; distinguish transcript coverage from inspected visual coverage. Mark a lesson as inference when the source only suggests it, and do not attribute unseen visual evidence to an audio-only pass.
