# Browser capture and media validation

Read after the current browser runtime's documentation, only when downloading or validating a selected reel. These procedures do not permit an absent API or expand browser permissions.

## CUA entry and asset inventory

On a fresh CUA session use exactly one documented entry call, such as `await cua.getState()`. Match the requested IAB tab by URL, then use `cua.getTab(id, {browser: observedBrowserId})`. Read its initial state and browser documentation. Use observed links or controls for navigation, and obtain fresh state after actions. Reuse valid bindings; rebind only when absent or stale.

If the selected tab advertises `pageAssets`, read its documentation. Call `list()` after the intended post/player is visible. Prefer a documented direct download when it yields the complete selected media; for asset export, choose explicit `assetIds` from the returned inventory and pass that inventory's `id` to `bundle()`. Never navigate to signed asset URLs merely to fetch them.

The inventory may contain prior posts, adjacent reels, advertisements and several byte ranges for one rendition. A `video` inventory kind does not establish a video stream or include audio. Read the selected visible video's duration using the documented read-only DOM API when permitted. Account for integer rounding in URL metadata, but do not treat duration alone as post identity. Confirm the displayed creator/caption and compare captured content with the selected post.

A visible video element can still have an unknown duration while metadata loads. Check the actual page/loading state before classifying the post as unavailable. A later bounded recheck after loading progress may resolve it; an unchanged blocker does not justify repeated retries. For an authorized multi-reel sample, use a temporary review tab and per-post navigation/observations so unrelated user tabs stay intact. Keep local transcription jobs limited and each result bound to its own capture receipt.

For Meta URLs returned by that inventory, `efg` may contain base64 JSON. Decode the already returned string locally only when useful; print a bounded summary rather than the URL or entire metadata. Current samples use `vencode_tag` and `duration_s`; older variants may use `codec_tag`. Audio renditions can be labelled with `_audio`. Group renditions by their private asset identity and expected duration in transient memory; do not retain private asset identifiers in source notes. If multiple posts remain plausible, isolate the intended post or report ambiguity instead of choosing by duration alone.

## Export and fetch one selected pair

The asset exporter may save only the observed byte range. Export the identified video/audio entries to obtain local files and its manifest, then inspect them. A partial file or probe failure must not become a successful narration review.

If a complete URL is available in that browser-owned manifest and the runtime permits the bundled shell helper, fetch the selected pair without copying signed URLs into tool arguments:

```bash
bash "<skill-dir>/scripts/fetch-reel.sh" -m /absolute/export/manifest.json -v VIDEO_ASSET_ID -a AUDIO_ASSET_ID -o /absolute/fresh-prefix
python3 "<skill-dir>/scripts/inspect-media.py" /absolute/fresh-prefix.mp4 --expected-duration OBSERVED_SECONDS --require-audio
```

The manifest is transient local capture material and may contain signed URLs. The helper resolves only explicitly selected IDs from its `assets` or `failures` entries. Confirm its manifest structure matches the exporter before calling it; do not search hidden browser state or invent URLs. It removes observed `bytestart`/`byteend` query fields before requesting the full file. This is a capture attempt, not a promise that every server supports full-file download.

Legacy direct `-v URL -a URL` mode remains available when the runtime can supply those values without exposing sensitive material. Prefer the manifest form in chat-operated tools. Do not embed cookies, account tokens, private headers or credentials in URLs or helper arguments. The helper passes its request URL to curl through stdin and suppresses URL-bearing errors. Do not use shell tracing. Never copy the export manifest or signed URLs into a repository, source ledger or public report.

The helper needs curl, ffmpeg and ffprobe; manifest mode also needs Python 3. It keeps the video and final MP4 under a fresh prefix, refuses existing files and dangling symlinks, and uses a task-owned temporary directory for intermediates. Transfers and retries have finite bounds. A 403 permits one fresh inventory/capture attempt; an unchanged failure, unsupported/encrypted stream or ambiguous identity ends capture with the blocker stated. The installed yt-dlp single-item path is the preferred URL route in the [download procedure](video-download.md); this browser helper remains its capture fallback. Do not install another downloader, import authentication or scrape account-wide media to bypass a blocker.

## Check completeness and narration independently

The inspector accepts local files only and disables network protocols in ffprobe. Its expected-duration check allows the larger of one second or two percent for rounding/container differences, and checks the video, container and required audio durations. Unknown required stream duration fails a requested completeness check. This tolerance is an engineering check, not a universal media-integrity guarantee.

An output with video but no audio may support a visual review if requested. It cannot support voiceover transcription. The fetch helper's success alone does not establish audio or completeness; the inspector and actual media ingestion are separate required observations. An audio stream may contain silence or music, so its presence never proves speech was transcribed.

Voice activity detection can reduce music-related ASR noise, but a blank result is not proof that no speech exists. Compare the caption, sampled frames and recognition output; use a targeted second transcription or fuller inspection if speech seems to have been missed. Mark isolated greetings and uncertain words rather than converting them into source claims. Distributed frame samples establish only those samples and can miss a later prop, text transition or payoff; inspect the relevant interval before relying on such a visual detail.

For coverage notes distinguish downloaded, duration-matched, visually inspected and narration-inspected states. Verify a local/transcription tool's supported input and actual result before asserting it worked. If only caption text is available, summarize it as caption evidence and retain unknown formulas as leads. Avoid unrestricted raw comments and account payloads in durable receipts.

## Use an existing local transcriber when available

Check `command -v whisper-cli`, its current `--help`, and the existence of an already configured speech model. Model folders are machine-specific: search `~/.cache` for `ggml-*.bin` files; that is a discovery lead, not a portable requirement. Verify it before reuse and do not install or download anything automatically. Another available local transcriber can be used according to its actual supported input.

The inspected whisper-cli accepts WAV, FLAC, MP3 and OGG, so extract the selected audio to a fresh local WAV when needed:

```bash
ffmpeg -n -v error -i /absolute/reel.mp4 -vn -ar 16000 -ac 1 -c:a pcm_s16le /absolute/fresh-reel.wav
whisper-cli -m /absolute/existing-model.bin -f /absolute/fresh-reel.wav -l en -otxt -oj -of /absolute/fresh-transcript-prefix
```

Use the observed language or supported detection mode. Before calling the transcriber, ensure its output text/JSON paths do not exist, including dangling symlinks; the CLI can overwrite them. Bound the process with the host's supported timeout/wait mechanism and inspect exit status plus actual output. Retain timestamps for coverage when available. An automated transcript can support paraphrased lesson extraction, but uncertain words and speaker names must remain uncertain. Take creator identity from the bound post rather than a possibly misrecognized name. Require additional checking before calling any wording verbatim or relying on a high-stakes claim.

On silence whisper-cli exits 0 and writes the literal `[BLANK_AUDIO]` marker. Treat it as "no speech detected / unverified", never as transcript text, and do not read its span as an exact silence interval. `inspect-media.py` never transcribes, so it always reports narration as `unverified`; only a successful transcriber run with inspected output raises narration coverage.
