# ARKIES Animation Studio — Quality Standard (`QUALITY_STANDARD.md`)

Series: **Adrishya Agni (అదృశ్య అగ్ని)**  
Target aspiration: Professional cinematic Telugu anime comparable in visual ambition to Naruto-era broadcast/feature animation.

## Five Rendering Quality Levels (`src/quality.js`)

| Level | ID | Output Resolution | Internal Render | Supersample | FPS | MSAA / FXAA | Shaders & Optics | Intermediate Frames | FFmpeg H.264 | Audio |
|---|---|---|---|---|---|---|---|---|---|---|
| **1** | `draft` | 480 × 854 | 480 × 854 | 1.0× | 24 | Off | Basic cel | JPEG | CRF 24, `veryfast` | AAC 128k |
| **2** | `test` | 720 × 1280 | 720 × 1280 | 1.0× | 24 | 2× / FXAA | Full anime cel + face shadows + variable ink + AO + contact shadows + light bloom | JPEG | CRF 20, `medium` | AAC 160k |
| **3** | `production` | 1080 × 1920 | 1080 × 1920 | 1.0× | 24 | 4× / FXAA | Full + DoF + dual bloom + motion blur + ACES color grade | **Lossless PNG** | CRF 18, `slow` | AAC 192k |
| **4 (DEFAULT)** | `cinematic` | **1080 × 1920** | **1620 × 2880** | **1.5×** | **24** | **4×** | Full + supersampled ink/hair resolve + DoF + dual bloom + motion blur + ACES grade | **Lossless PNG** | **CRF 17, `slow`, `yuv420p`** | **AAC 48 kHz, 192k** |
| **5** | `master` | **2160 × 3840** | **2160 × 3840** | **1.0× (Native 4K)** | **24** | **4×** | Maximum quality native 4K (never upscaled from 1080p) | **Lossless PNG** | **CRF 16, `slow`, `yuv420p`** | **AAC 48 kHz, 192k** |

## Non-Negotiable Visual & Technical Rules
1. **No upscaling masquerading as native 4K:** Level 5 renders directly at `2160 × 3840` in WebGL2.
2. **No plastic skin or excessive bloom:** Selective bloom threshold isolates golden Adrishya Agni flames and sunlit rims; subsurface terminator warmth keeps skin natural and luminous.
3. **No primitive/cutout characters:** Organic continuous `Weave` meshes, 47-bone skeleton, articulated 5-finger hands, dynamic hair & cloth secondary motion.
4. **Deterministic frame-by-frame capture:** Never record a lagging real-time viewport. Every frame is pure `f(time, keys)`.
5. **Grounded characters:** Per-actor foot AO + directional contact shadows prevent floating feet.
6. **Mandatory visual QA inspection checklist:**
   - Facial anatomy & face-specific cel shadows
   - Neck/shoulder/wrist/ankle connections
   - Articulated finger shapes & absence of intersections
   - Foot locking & sliding checks (`tools/check_tracks.py`)
   - Mesh penetration & unnatural poses
   - Animation jitter & camera clipping
   - Lighting consistency & atmospheric depth
   - Telugu lip synchronization & subtitle readability/margins
   - Missing or duplicate frames (`tools/verify_movie.py`)
   - Compression artifacts & character identity consistency against approved Krishna reference (`Nirbala_E001_v2` / `v3`)
