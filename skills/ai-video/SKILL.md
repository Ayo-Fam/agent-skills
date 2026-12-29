---
name: ai-video
description: "Generate new video with an account-verified provider: model choice, prompting, polling and taste review. Not for stills (ai-image) or editing (video-produce)."
user-invocable: true
argument-hint: "[prompt] [output-path]"
---

# AI Video Generator - the call returns an operation, not a file

Generate short video from a prompt via the provider's async API, then review the actual render. AI makes
the frames; whether a clip is good enough to publish is a viewed-render judgment.

## Steps

1. **Check capabilities** in [the provider preflight](references/provider-preflight.md): available model,
   endpoint, inputs, output transport, account access and approved cost. Missing access means stop.
2. **Write a cinematic prompt** - name the shot (dolly / tracking / aerial / close-up), the motion,
   the lighting and mood. One scene, 5–8s. Multi-scene → split into separate generations.
3. **Submit once** using the verified provider adapter; save its operation or interaction identity.
   Before this paid call, check `command -v ffprobe` and `command -v ffmpeg`; if either is missing,
   report verification blocked and do not submit.
4. **Poll** with a finite deadline and per-request timeout; inspect errors before decoding output.
   On timeout preserve the operation ID and report pending status; do not submit a duplicate job.
5. **Resolve output** using the verified adapter: retrieve a documented URI or decode documented bytes.
6. **Review the actual render** - is this publishable? Cut or regenerate if not (at most 2
   regenerations per clip within approved spend, then stop and ask the owner). Identity or scene drift
   across the clip means the prompt spanned more than one scene; tighten and regenerate.

## Models

Select from current provider documentation and the actual account's supported models. The Gemini
API Veo 3.1 preview family was retired on 2026-10-22. Do not submit those IDs or silently switch
provider/account, billing or API family. Preserve a supported existing integration; report an
unavailable model before generation. Duration and aspect options depend on the selected model.

Choice order: (1) the model the existing integration already uses, if current docs and the account
still list it; (2) otherwise a model in the same API family and billing account that is listed and
supports the brief's duration, aspect and input mode; (3) if the only successors change API family,
endpoint or billing (the preflight names `gemini-omni-1.2-flash` on the Interactions API, or GA Veo
on the Gemini Enterprise Agent Platform), stop and ask the user - do not pick one or probe a retired
endpoint. A model whose options cannot cover the brief means splitting the brief (step 2) or reporting
the gap, not requesting an unsupported duration.

## API + async flow

- **Adapter**: record verified provider/API version, request schema and result schema before submission.
- **Credentials**: use the provider's supported secret/header mechanism; redact URLs and errors.
- **Resume**: poll or retrieve the saved identity; uncertain completion does not authorize resubmission.

```python
# Control-flow example: fetch_status must enforce a per-request timeout and redact errors.
def poll_existing_operation(fetch_status, operation_id, deadline, clock, sleep):
    identity, first = {"operation": operation_id}, True
    while first or clock() < deadline:  # a resume after the deadline still reads the operation once
        first = False
        try: status = fetch_status(operation_id, timeout=min(20, max(0.1, deadline-clock())))
        except TimeoutError: return {"state": "pending", **identity}
        except Exception: return {"state": "failed", **identity}  # never surface the raw message
        if not isinstance(status, dict) or status.get("error"): return {"state": "failed", **identity}
        if status.get("done"):
            response = status.get("response")
            if not isinstance(response, dict) or not response: return {"state": "failed", **identity}
            return {"state": "complete", **identity, "result": response}
        sleep(min(10, max(0, deadline-clock())))
    return {"state": "pending", **identity}
```

"complete" means the operation finished with a non-empty response; step 5 still has to find a documented
URI or bytes in it. A provider block is a failed generation: inspect its supported explanation without exposing secrets.
Adjust only a permitted request within the authorized scope; do not change settings to bypass safeguards.

## Formats + production principles

- **Ad formats**: product hero (5s, slow zoom + logo reveal) · social reel (8s, lifestyle, implied
  fast cuts) · before/after (6s, problem→solution) · testimonial backdrop (5s, ambient loop).
- **10-80-10** - a planning heuristic, not a quota: concept, brief and shot list first; generation in the
  middle; a viewed-render quality gate last. Add a human edit only when the brief requires it.
- **Stop-Stack** - interrupt the scroll in ≤1.5s: a visual/audio pattern interrupt, then bold text
  claims stacked on top.
- **Content mix** - 30% short-form (Shorts/Reels) for reach, 70% long-form for authority.
- **Provenance** - label every generated clip as AI-generated. Animating a real project photo uses
  camera motion only and is labelled "AI motion from a real photo"; never synthesize in-between frames
  between real before and after photos.

## Output

The MP4 at the output path (default: cwd), at the requested duration and aspect ratio. Report the
file path, the model, and the observed duration/codec from the verify step. Whether the clip is
publishable is a taste judgment, not an automated check - say so.

## Verify

```
ffprobe -v error -show_format -show_streams <output.mp4>   # duration, aspect, codec
ffmpeg -v error -i <output.mp4> -f null -                 # full decode; expect no output
```

Pass = the file exists, decodes, its duration is within 0.5 s of the requested duration, its aspect ratio
matches the brief, and it carries a real video stream. A saved base64 blob ffprobe can't parse is a FAIL.

## Constraints

- Deliver the requested generated clip after actual render review; add a human edit only when the brief requires it.
  Any platform-policy or monetization claim needs current evidence, not a fixed human-edit quota.
- NEVER treat the submit response as the finished video - it is an operation name; you must poll.
- NEVER claim the video is good without viewing the actual render.
- NEVER hardcode a provider credential (for example `GEMINI_API_KEY`) - read it from the environment.

## Scope and routing details

Generate AI video through a current, account-verified provider API - product demos, social clips, ads, brand films - with model selection, the async submit/poll flow, cinematic prompting, and a human taste gate. Use when generating or creating new video from a prompt, or /ai-video. NOT for generating still images (use ai-image), NOT for editing or cutting existing footage, NOT for deterministic motion-graphics templates.
