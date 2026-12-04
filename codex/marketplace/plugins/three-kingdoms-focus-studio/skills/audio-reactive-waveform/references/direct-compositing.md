# Direct waveform compositing

Use this route for the final MP4. Render the waveform one frame at a time from compact frequency-band samples. Send the RGBA bytes to FFmpeg over stdin, where the overlay filter combines them with the chapter image. The only video written for this step is the composited MP4. Use the transparent MOV workflow when the editor needs a separate alpha clip.

## Prepare the project reference

1. Check Python, NumPy, FFmpeg and ffprobe using [local setup](local-setup.md). Inspect the reference appearance if supplied and prepare the exact style JSON. Use the chapter timeline FPS for the style.
2. Use the approved full audio master to create the cache. Its global normalization and smoothing carry through every chapter. At 30 fps and 48 bands the float32 samples occupy roughly 21 MB per hour. Keep the approved master, samples, style and timeline together.
3. Record the master and style hashes, the renderer version, overlay dimensions, FPS, positions and the exact absolute frame ranges. Rebuild the samples after the master or analysis settings change.

Set `SKILL_DIR` to the installed skill, and set `MASTER`, `STYLE` and `BANDS` to absolute project paths. Use a new `.npy` path for `BANDS`. This example uses the bundled 640×280 / 30 fps style.

```bash
python3 "$SKILL_DIR/scripts/render_waveform.py" --input "$MASTER" --style "$STYLE" --output "$BANDS"
```

## Render a chapter

Set `LOOP` to the approved 1920×1080 background loop and `CHAPTER_MP4` to a new output path. Take `START_FRAME`, `FRAME_COUNT`, `WAVE_X` and `WAVE_Y` from the project timeline and layout. Use the exact style dimensions and FPS in the raw video input. For a short approval sample, pass a smaller frame count from the same master cache.

```bash
set -o pipefail
python3 "$SKILL_DIR/scripts/render_waveform.py" --samples "$BANDS" --style "$STYLE" --output - \
  --start-frame "$START_FRAME" --frames "$FRAME_COUNT" |
  ffmpeg -nostdin -v error -n -filter_complex_threads 2 \
    -stream_loop -1 -i "$LOOP" \
    -f rawvideo -pixel_format rgba -video_size 640x280 -framerate 30 -i pipe:0 \
    -filter_complex "[0:v]fps=30,setsar=1,setpts=PTS-STARTPTS[base];[base][1:v]overlay=x=$WAVE_X:y=$WAVE_Y:shortest=1,format=yuv420p[v]" \
    -map '[v]' -an -frames:v "$FRAME_COUNT" -c:v libx264 -preset medium -crf 22 \
    "$CHAPTER_MP4"
```

Apply the chapter scrim before the waveform and the text layer after it when required by the layout. Publish a segment only after both processes succeed and ffprobe confirms its exact frame count. Render chapters as video-only segments, join by the frame timeline and mux the continuous approved audio master once.

## Verify and reproduce

Check the final MP4 via ffprobe and a full decode. Compare frame counts, durations and the encoded audio with the approved master. To check the visible bars at a given frame, stream that one frame from the cached samples with `--start-frame <absolute-frame> --frames 1`. Use opaque bar pixels to compare against the composite at the stored position. Check representative frames at the start, middle and end and around chapter joins. Use a deliberately shifted frame as a negative control for sync verification.
