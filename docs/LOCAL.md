# Render from the editor

The local launcher connects the editing window to the Python renderer on the same computer. After installing the dependencies in [RENDERING.md](RENDERING.md), run this from the extracted project folder.

```sh
python3 tools/launch_studio.py
```

Keep the terminal open. A browser should open the editor automatically. To choose a browser yourself or use a free port, run the following and paste the printed private address into a browser on that computer.

```sh
python3 tools/launch_studio.py --no-open --port 0
```

The first visit exchanges the single-use address for a session cookie. Refresh the resulting editor page in the same browser as needed. Restart the launcher for another private address. The default port is 8765. Changing ports changes the browser's storage area, so export your project before switching.

## First job

1. Choose **Character study** or an assigned part of **001 · Nirbala**. Apply any camera edits. The rig overlay and temporary inspection orbit are excluded during rendering.
2. Open **Render**. For a short test use width 360, rate 24, first frame 0 and end 48. Enter a unique name such as `first_take` and select **Add range**. This covers one second and produces 24 pictures.
3. Under **This computer**, choose **Render locally**. Each job uses the project snapshot taken at submission. Later edits affect future batches. Jobs run one at a time, even if you close the dialog. Progress updates every 24 completed output pictures and at the end of a shorter range.
4. Watch for a completed job and open its MP4, contact sheet, QA report and frame log. Review the marked samples and listen for missing dialogue. The launcher uses the automatic audio mix. For a mandatory full voice check use the command-line renderer with `--require-dialogue`.
5. Save your editable project separately. Use Ctrl+C in the terminal when finished.

The launcher listens on `127.0.0.1` only. Keep the single-use address private. Use the standalone HTML for editing on a phone and transfer the downloaded project or queue JSON to the rendering computer. Browser storage for a local HTML file is separate from the launched editor.

## Stop, retry and resume

**Cancel** removes a waiting job or stops the active renderer. **Retry** requeues a cancelled or failed job with its original snapshot. If a job fails, the next one still runs. A repeated identical submission in the same session returns the existing job. Change the output name or snapshot for a separate take.

A session keeps its job list in memory. Closing the launcher stops the worker and clears that list. Every accepted job retains a single-job `queue.json` in its own `renders/local/<job-id>/` folder together with completed chunks and any finished deliverables. Resubmit the same settings and snapshot after restart to reuse valid chunks. To resume from a stored job request directly, substitute its actual directory for the example value and run the following with the launcher stopped.

```sh
job_dir='renders/local/your-job-id'
python3 tools/render_studio.py --queue "$job_dir/queue.json" --out "$job_dir" --chunk 24
```

The renderer checks the frame indices and checksum of every reusable chunk. An interrupted chunk is captured again. A changed browser, project, render tool, HTML, FFmpeg or capture setting can produce a different cache key. Allow disk space for cached segments, the audio mix and the final movie. Avoid two workers writing the same job directory.

## Limits and checks

- The launcher requires POSIX process groups. The session runs a single worker on the host and binds exclusively to loopback. Physical Mac and Android execution need separate verification.
- Submit 1–108 jobs per batch, up to 216 distinct jobs per launcher session. The request size limit is 8 MiB. For larger exports, download the queue and use the Python renderer directly.
- Use unique names of 1–80 ASCII letters, digits, underscores or hyphens. Case is ignored for duplicate names in one batch. Start and end use the 48 Hz project timeline. The end is exclusive.
- The server validates the job format before dispatch. The renderer checks project data and rejects unassigned ranges. A successful status requires the requested frame count and settings, a technical pass, a matching movie checksum and all four output files. Visual review remains essential.
- The six launcher checks use only Python, a temporary directory and a short-lived local HTTP server. A Python test worker exercises subprocess behavior. The tests leave no movie or edited project behind.

```sh
python3 -B -W error::ResourceWarning tests/test_launcher.py
```
