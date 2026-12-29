# One selected video: download, validate, ingest

Use this procedure after loading Ingest Reel. The entry remains `ingest-reel`; yt-dlp is an installed tool, not a separate skill. This helper does not transcribe, authenticate, install, update, upload or publish.

## Capabilities first

For a URL, check `command -v yt-dlp ffmpeg ffprobe` and `yt-dlp --version`; a supplied local file needs `ffmpeg` and `ffprobe` but not yt-dlp. Inspect current local help for version-sensitive options. No automatic dependency installation is authorized. A missing tool ends this route with a named limitation; browser capture may remain available.

YouTube may also need an installed supported JavaScript runtime and matching `yt-dlp-ejs` package/components. Identify the installed yt-dlp executable (and its shebang interpreter for a Python-script installation); check that interpreter's `importlib.util.find_spec('yt_dlp_ejs')` and `importlib.metadata.requires('yt-dlp')`, not an unrelated Python environment. For a standalone build, use that build's supported dependency diagnostics. Check the runtime with `command -v deno` or the runtime named by current yt-dlp help, then its version. The wrapper preserves yt-dlp's default installed runtime discovery (including Deno) and disallows remote component fetching. A runtime alone does not prove a working YouTube extractor. Report missing dependencies honestly; any setup must remain within the user's existing authorization, never an automatic workaround. Private/login-required, provider-blocked, DRM and unsupported formats are not bypassed.

## Run one source

A supplied local file is inspected without calling yt-dlp or creating a download directory:

```bash
python3 "<skill-dir>/scripts/download-media.py" /absolute/input.mp4 --expected-duration 65.2 --require-audio
```

For one selected HTTP(S) video URL, provide an unused directory whose parent already exists:

```bash
python3 "<skill-dir>/scripts/download-media.py" "SELECTED_HTTP_VIDEO_URL" --output-dir /absolute/fresh-video --timeout 120 --expected-duration 65.2 --require-audio
```

Replace the duration with observed seconds, or omit it if unavailable. Require audio for narration tasks; omit `--require-audio` only for an explicitly visual-only review. The expected duration defaults to the selected metadata's duration when available. Unknown duration leaves completeness unverified. Local files use the same inspector and coverage rules. URLs must be HTTP(S), without userinfo, whitespace/control characters or invalid ports. Do not pass secrets in a source URL or use shell tracing; signed source URLs, when unavoidable and authorized, remain transient and must not be copied into logs/chat.

The helper uses only installed yt-dlp CLI options. It disables configuration files, plugins, cookie-file/browser imports, exec hooks, cache and remote component fetching. Netrc authentication is off by yt-dlp's default; no authentication or arbitrary passthrough options are exposed. HOME/CODEX_HOME are never repurposed. The subprocess environment omits proxy, credential and Python-injection variables, while retaining PATH and the actual HOME for installed runtime discovery. Existing login state is not imported.

Flat metadata extraction is limited to two playlist entries and rejected if it returns any collection/container, including one entry. `--no-playlist` alone is not the collection guard. A selected video URL with playlist context may still resolve as that individual video. No broad crawling, playlist download, album selection or active/upcoming live stream is supported. Finished VODs may be accepted as individual videos.

The selected ID/extractor pair is frozen into an allowlisted private info file, then downloaded via `--load-info-json` without a second source extraction. Provider fields cannot supply commands, postprocessors or output paths. Only HTTP(S) formats and native HLS/DASH are retained; ffmpeg merges separate video/audio tracks, while existing containers are not forcibly remuxed. Provider formats requiring other protocols, DRM or unsupported metadata are omitted or rejected. A returned ID mismatch, multiple result records, partial download or symlink/nonregular output fails the operation.

## Bounds, output and failure

Timeout is finite, positive and at most 600 seconds (default 120), shared across extraction, download, merge and inspection. Socket waits are at most 15 seconds; retries are one, file-access retries zero and fragment concurrency one. Timeout/interrupt kills the invocation's own process group, including ffmpeg/descendants. Large tool output is rejected at 16 MiB. `--max-filesize 512M` is yt-dlp's per-file size filtering, not a hard total disk quota for unknown-size/segmented streams or merged outputs. Check available space; this wrapper does not promise a storage quota.

A new private directory and private temporary intermediates prevent overwriting existing files, directories or dangling symlinks. Final names are deterministic (`media.mp4` normally), never derived from creator/title. Validated media and `receipt.json` are published exclusively; transient metadata, signed media URLs and raw tool output are cleaned up. Failure has no success receipt and cleans task-owned files; unrelated/concurrently created files are not removed. Use another fresh directory for a retry, not the same prefix or an account-wide loop.

Errors are fixed codes without raw yt-dlp/ffmpeg stderr or full-info JSON. The receipt keeps only structural inspection, hashes, source origin and hashed selection/metadata identity, not provider payloads, title or signed URLs. Keep the public canonical post pointer separately only when safe. A source-origin/hash receipt binds the operation, but does not independently prove which creator/post the bytes depict.

## Complete the requested ingestion

Review the validated media with an available ingestion tool or the existing [local transcription procedure](browser-media.md#use-an-existing-local-transcriber-when-available). Validate the callable transcriber/model before promising narration. An audio stream, duration match or download success proves neither intelligible speech nor transcript correctness. Compare opening/closing content and inspect the intended interval against the selected source when available. If not possible, mark post identity/coverage unverified.

Deliver requested notes or transcript with source pointers and explicit caption, visual, narration and uncertain-interval coverage. Replay ambiguous numbers/names/negations; do not fill gaps from promotional captions. When no narration tool/model is available, complete only supported visual/caption notes and name the missing capability. Preserve the browser capture fallback and its narrower coverage evidence.

## Local maintenance checks

Run `python3 -m unittest discover -s "<skill-dir>/tests" -v`. Tests need the already installed Python, yt-dlp, ffmpeg and ffprobe, create synthetic clips in fresh temporary directories and use loopback HTTP only. They include actual progressive/HLS/DASH downloads and a YouTube-like separate-track metadata fixture handed to the real downloader/ffmpeg. These are local contract checks, not live YouTube/Instagram acceptance.
