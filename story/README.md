# Adrishya Agni story data

The original 108 scripts match the production archive’s consolidated JSON. Source hashes and edition notes live in `source.json`. Each source script retains its integer 30 fps boundaries. Every episode lasts 150 seconds. Each of its three scenes has three continuous editorial beats, which may contain internal cuts.

The editable direction layer should refer to `episodes.json` by shot ID. The normalized array stores absolute 48 fps start and end frames, with the end excluded. The importer rounds each boundary once from the 30 fps source. A dialogue ID appends a one-based D number to its shot ID. The estimated voice windows require actual delivery checks. A spoken name does not establish on-camera presence.

The two bibles store design references and story rules. Role labels are casting slots. Check `E001_staging.json` for the proposed per-shot cast, `conflicts.json` for unresolved details and `continuity.json` for selected source-linked milestones. The original repair brief in sources is a historical exhibit. Use the current project render settings.

Run from the package root with Python 3. The script uses the standard library.

    python3 tools/story.py
    python3 tools/story.py --state E064_S1_B3
    python3 tools/story.py --subtitles exports/subtitles --episode 1 --fps 24

Omit the episode number to export every Telugu SRT and WebVTT file. Keep direction changes outside the preserved originals. To regenerate the browser array and episode index from those originals, run `python3 tools/story.py --rebuild` on a copy. This replaces those two generated files. To compare against a saved production ZIP and reimport it on a copy, use `--archive PATH`. The importer rejects differing original files. Edits to the production direction, acting, models, audio and rendered results need their own checks.
