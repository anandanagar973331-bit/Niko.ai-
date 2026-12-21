"""
Niko AI Video Generator — CogVideoX version
===========================================

Phone-friendly Gradio app for a Hugging Face ZeroGPU Space.

Model: zai-org/CogVideoX1.5-5B (text-to-video only)
- Pipeline: CogVideoXPipeline (Diffusers)
- Native output: 1360x768, 16 fps, frames in the 16N+1 pattern
  (33 / 49 / 65 / 81 ...). Officially 81 or 161 frames work best,
  but those are far too slow for a free ZeroGPU call (see below).
- License: CogVideoX LICENSE (NOT Apache-2.0). Free for academic
  research; commercial use needs registration for a basic commercial
  license. See README.md.

Why text-to-video only?
CogVideoX T2V and I2V are SEPARATE checkpoints
(CogVideoX1.5-5B vs CogVideoX1.5-5B-I2V). Loading both would roughly
double the download and GPU memory, so this app ships T2V only.
The Wan 2.2 version of this app does both from one model.

IMPORTANT (ZeroGPU):
- `import spaces` must come before torch / diffusers / gradio.
- The model is loaded once at module level and placed on "cuda", as the
  ZeroGPU docs recommend. Outside a @spaces.GPU function this runs in
  PyTorch CUDA emulation mode; inside, a real GPU is attached.
- Generation is decorated with @spaces.GPU and a dynamic duration so the
  requested GPU window matches the settings (smaller request = better
  queue priority and less daily quota reserved).

Speed reality check:
The official model card reports ~550s on a single H100 for a 5-second
(81-frame) video at 50 steps WITH all Diffusers memory optimizations
(sequential CPU offload etc.) enabled, and notes disabling them makes
inference ~3-4x faster at ~3x the VRAM. ZeroGPU gives a large GPU
slice, so this app keeps the full bf16 model on the GPU (no CPU
offload) and uses ECO defaults (1024x576, 33 frames, 25 steps) chosen
to maximize clips per day inside the free quota, with tight dynamic
duration requests so quota is not over-reserved. Full native settings
(1360x768, 81 frames, 50 steps) will very likely time out on free
ZeroGPU and burn a whole day's quota in ~2 attempts.

This is NOT unlimited: free ZeroGPU accounts get a small daily GPU
quota (currently ~5 minutes/day).
"""

import spaces  # noqa: F401  # MUST be first for ZeroGPU

import os
import random
import re
import tempfile
import time

import gradio as gr
import torch
from diffusers import CogVideoXPipeline
from diffusers.utils import export_to_video

from story_tools import (
    DEFAULT_STYLE,
    STYLE_PRESETS,
    build_scene_prompts,
    fetch_youtube_style_hint,
    merge_video_clips,
)

MODEL_ID = os.environ.get("MODEL_ID", "zai-org/CogVideoX1.5-5B")
# ZeroGPU: keep "cuda". Only change for local debugging on a real GPU/CPU.
DEVICE = os.environ.get("MODEL_DEVICE", "cuda")
FPS = 16  # CogVideoX1.5 native frame rate
# 'Clips jodo' tool ka default final size (app ke default jaisa).
MERGE_DEFAULT_RESOLUTION = "Landscape 1024x576 (fast, quota-friendly)"

# CogVideoX1.5 T2V was pretrained at 1360x768 (landscape) and works best
# there. All dimensions are divisible by 16, as the model requires.
# - 1024x576: smaller/faster, some quality loss (off native resolution).
# - 768x1360 portrait: EXPERIMENTAL for Reels/Shorts; the T2V checkpoint
#   was not trained for portrait, so quality/composition may suffer.
RESOLUTIONS = {
    "Landscape 1360x768 (native, best quality)": (1360, 768),
    "Landscape 1024x576 (fast, quota-friendly)": (1024, 576),
    "Portrait 768x1360 (Reels/Shorts, experimental)": (768, 1360),
}

DEFAULT_NEGATIVE = (
    "inconsistent motion, blurry motion, worse quality, degenerate "
    "outputs, deformed outputs, distorted hands, extra fingers, "
    "low quality, watermark, subtitles"
)

# ---------------------------------------------------------------------------
# Load the model ONCE at startup.
# bf16 is the recommended precision for CogVideoX1.5-5B.
# No CPU offload: it saves VRAM but is several times slower, which would
# blow the 120s free ZeroGPU call cap. VAE tiling/slicing stay ON to keep
# the decode step's memory peak down (Diffusers memory table: ~11GB with
# tiling + model offload vs ~33GB with nothing enabled).
# ---------------------------------------------------------------------------
print(f"Loading {MODEL_ID} ... (first build downloads the model, be patient)")

pipe = CogVideoXPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.bfloat16)
pipe.to(DEVICE)
pipe.transformer.to(memory_format=torch.channels_last)
pipe.vae.enable_tiling()
pipe.vae.enable_slicing()

print("Model ready.")


def estimate_duration(prompt, resolution, num_frames, steps, guidance, seed):
    """Dynamic ZeroGPU duration (seconds), capped at the 120s free-call limit.

    ZeroGPU checks the requested duration against the visitor's remaining
    daily quota before running, so asking for only what we need means more
    clips per day. Calibrated tight-but-safe: ECO defaults
    (1024x576, 33 frames, 25 steps) request ~35s, balanced native
    settings (1360x768, 49 frames, 30 steps) ~71s, max settings hit the
    120s cap. Tune the 0.04 factor after the first real runs if clips
    get cut off (raise it) or finish far earlier than requested (lower it).
    """
    width, height = RESOLUTIONS.get(resolution, (1024, 576))
    area_factor = (width * height) / (1360 * 768)
    seconds = 12 + float(steps) * float(num_frames) * area_factor * 0.04
    return int(max(35, min(120, round(seconds))))


@spaces.GPU(duration=estimate_duration)
def generate(prompt, resolution, num_frames, steps, guidance, seed):
    prompt = (prompt or "").strip()
    if not prompt:
        raise gr.Error("Pehle prompt likho — video me kya dikhna chahiye?")

    width, height = RESOLUTIONS.get(resolution, (1024, 576))
    num_frames = int(num_frames)
    steps = int(steps)
    seed = int(seed)
    if seed < 0:
        seed = random.randint(0, 2**31 - 1)

    generator = torch.Generator(device=DEVICE).manual_seed(seed)

    start = time.time()
    with torch.inference_mode():
        frames = pipe(
            prompt=prompt,
            negative_prompt=DEFAULT_NEGATIVE,
            height=height,
            width=width,
            num_frames=num_frames,
            num_inference_steps=steps,
            guidance_scale=float(guidance),
            use_dynamic_cfg=True,
            generator=generator,
        ).frames[0]

    out_path = os.path.join(
        tempfile.mkdtemp(prefix="cogvideox_"), f"niko-cogvideo-seed{seed}.mp4"
    )
    export_to_video(frames, out_path, fps=FPS)

    elapsed = time.time() - start
    info = (
        f"Text-to-Video (CogVideoX1.5-5B) | {width}x{height} | "
        f"{num_frames} frames (~{num_frames / FPS:.1f}s @ {FPS}fps) | "
        f"steps {steps} | seed {seed} | GPU time ~{elapsed:.0f}s\n"
        "Video ke neeche download button se MP4 phone me save kar lo."
    )
    return out_path, info


# ---------------------------------------------------------------------------
# Story + Style feature (CPU only — GPU quota bilkul nahi lagta)
# Logic story_tools.py me hai; yahan sirf Gradio wrappers hain.
# ---------------------------------------------------------------------------
def check_youtube_style(url):
    """YouTube link se style ka andaaz lagao (video download nahi hota)."""
    hint = fetch_youtube_style_hint(url)
    if not hint["ok"]:
        return gr.update(), hint["error"], None, ""
    info = (
        f"Video: {hint['title']}\n"
        f"Channel: {hint['author'] or '-'}\n"
        f"Suggested style: {hint['suggested_style']}\n"
        "Note: app ne video download nahi kiya — sirf title/thumbnail se "
        "style ka andaaz lagaya hai. Tumhari video original hogi, us video "
        "ki exact copy nahi banegi."
    )
    return (
        hint["suggested_style"],
        info,
        hint["thumbnail_url"] or None,
        hint["title"],
    )


def make_scene_prompts(story, character, style_key, max_scenes, youtube_title):
    """Story ko scenes me todkar har scene ka prompt banao (CPU only)."""
    prompts = build_scene_prompts(
        story,
        character=character,
        style_key=style_key,
        youtube_title=youtube_title or None,
        max_scenes=int(max_scenes),
    )
    if not prompts:
        raise gr.Error("Pehle apni story likho, phir scenes banao.")
    numbered = "\n\n".join(
        f"Scene {i + 1}: {prompt}" for i, prompt in enumerate(prompts)
    )
    numbered += (
        f"\n\n⚠️ Kul {len(prompts)} scenes = {len(prompts)} clips = "
        f"{len(prompts)} baar GPU quota lagega. Ek-ek scene chun kar "
        "Generate dabao, har clip download kar lo, phir neeche "
        "'Clips jodo' se sabko ek video bana lo."
    )
    choices = [f"Scene {i + 1}" for i in range(len(prompts))]
    return (
        numbered,
        gr.update(choices=choices, value=choices[0]),
        prompts,
        prompts[0],
    )


def select_scene(choice, prompts):
    """Chune hue scene ka prompt upar wale prompt box me bhar do."""
    if not prompts or not choice:
        return gr.update()
    try:
        index = int(str(choice).split()[-1]) - 1
    except (ValueError, IndexError):
        return gr.update()
    if 0 <= index < len(prompts):
        return prompts[index]
    return gr.update()


def _clip_paths(files):
    """Upload ki hui files ke paths nikalo, naam ke number se order karo."""
    paths = []
    for item in files or []:
        path = item if isinstance(item, str) else getattr(item, "name", None)
        if path:
            paths.append(str(path))
    # Agar sab file-naam number se shuru hon (1.mp4, 2.mp4...), toh usi
    # order me jodo — phone par upload order hamesha pakka nahi hota.
    def leading_number(path):
        match = re.match(r"^(\d+)", os.path.basename(path))
        return int(match.group(1)) if match else None

    numbers = [leading_number(p) for p in paths]
    if paths and all(n is not None for n in numbers):
        paths = [p for _, p in sorted(zip(numbers, paths))]
    return paths


def merge_uploaded_clips(files, merge_size):
    """Scene clips ko ek MP4 me jodo (CPU ffmpeg, GPU quota zero)."""
    paths = _clip_paths(files)
    width, height = RESOLUTIONS.get(merge_size, (832, 480))
    try:
        merged = merge_video_clips(paths, width=width, height=height, fps=FPS)
    except (ValueError, RuntimeError) as exc:
        raise gr.Error(str(exc))
    info = (
        f"{len(paths)} clips jud gaye | {width}x{height} @ {FPS}fps\n"
        "Neeche download button se poori story video phone me save kar lo."
    )
    return merged, info


with gr.Blocks(title="Niko AI Video Generator — CogVideoX") as demo:
    gr.Markdown(
        """
        # 🎬 Niko AI Video Generator — CogVideoX
        Prompt likho, **Generate** dabao, video download kar lo.
        Ye version sirf **text-to-video** hai (photo se video nahi banta —
        uske liye Wan 2.2 wala version hai).

        ⚠️ **Ye unlimited nahi hai.** Free ZeroGPU quota roz ka sirf
        ~5 minute GPU time hai, aur CogVideoX Wan se **slow** hai.
        Isliye default **ECO settings** (1024x576, 33 frames, 25 steps)
        rakhi hain — inse roz lagbhag **6–8 short clips** ban sakte
        hain. Native 1360x768 + zyada frames/steps par sirf 3–4 clips,
        aur max settings par clip 120 second ki limit me timeout bhi
        ho sakta hai.
        """
    )

    prompt = gr.Textbox(
        label="Prompt (English me, detail me likhna best rahega)",
        placeholder="A white cat wearing sunglasses sits on a surfboard, ocean waves, sunny beach, cinematic camera movement, detailed, realistic",
        lines=3,
    )
    resolution = gr.Radio(
        choices=list(RESOLUTIONS.keys()),
        value="Landscape 1024x576 (fast, quota-friendly)",
        label="Size (ECO default 1024x576 — zyada clips ke liye)",
    )
    with gr.Row():
        num_frames = gr.Slider(
            minimum=33, maximum=81, step=16, value=33,
            label="Frames (33 ≈ 2 second ECO, 81 ≈ 5 second — slow!)",
        )
        steps = gr.Slider(
            minimum=20, maximum=50, step=5, value=25,
            label="Steps (zyada = better quality, zyada quota/timeout risk)",
        )
    with gr.Row():
        guidance = gr.Slider(
            minimum=1.0, maximum=10.0, step=0.5, value=6.0,
            label="Guidance (prompt ko kitna follow kare, default 6)",
        )
        seed = gr.Number(
            value=-1, precision=0,
            label="Seed (-1 = har baar random)",
        )

    generate_btn = gr.Button("🎬 Generate Video", variant="primary")
    video_out = gr.Video(label="Tumhara Video", format="mp4")
    info_out = gr.Textbox(label="Details", interactive=False)

    generate_btn.click(
        fn=generate,
        inputs=[prompt, resolution, num_frames, steps, guidance, seed],
        outputs=[video_out, info_out],
    )

    gr.Examples(
        examples=[
            ["A white cat wearing sunglasses sits on a surfboard riding ocean waves, sunny beach, cinematic camera movement, detailed, realistic"],
            ["A futuristic Indian city at night, neon lights, rain, a flying auto-rickshaw passing by, cinematic, detailed, realistic"],
            ["A cute baby elephant playing in a river at sunset, splashing water with its trunk, nature documentary style, detailed, realistic"],
        ],
        inputs=[prompt],
    )


    # ------------------------------------------------------------------
    # Story + Style section
    # ------------------------------------------------------------------
    with gr.Accordion("📖 Story + Style — kahani se video banao", open=True):
        gr.Markdown(
            """
            Apni **story** likho, style chuno (ya kisi YouTube video ka
            link do, app uske title/thumbnail se style ka andaaz laga
            dega), phir **"Story se scenes banao"** dabao. Har scene ka
            prompt taiyaar milega — ek-ek scene chun kar upar
            **Generate** dabao.

            ⚠️ Sach jaan lo: app YouTube video **download nahi karta** aur
            uski **exact copy nahi** banegi — tumhari apni original story
            hogi, bas style us jaisa lagega. Best result ke liye story
            **English** me likho (Hinglish bhi chalegi, lekin model
            English sabse achhe se samajhta hai). Har scene = ek clip =
            ek baar GPU quota, isliye 4 scenes matlab lagbhag 4 clips ka
            quota. YouTube style ka aur pakka andaaz chahiye toh link
            Muse ko chat me bhejo.
            """
        )
        story_input = gr.Textbox(
            label="Tumhari story (English me best, Hinglish bhi chalegi)",
            placeholder=(
                "A small rabbit lived in a jungle. One day he found a big "
                "mango. He carried it home. His mother was very happy. "
                "Everyone ate the mango together and laughed."
            ),
            lines=5,
        )
        character_input = gr.Textbox(
            label="Main character (har scene me same dikhne ke liye)",
            placeholder="a cute baby rabbit wearing a red scarf",
            lines=1,
        )
        with gr.Row():
            style_dropdown = gr.Dropdown(
                choices=list(STYLE_PRESETS.keys()),
                value=DEFAULT_STYLE,
                label="Video ka style",
            )
            max_scenes = gr.Slider(
                minimum=2, maximum=6, step=1, value=4,
                label="Kitne scenes? (har scene = 1 clip quota)",
            )
        youtube_link = gr.Textbox(
            label="YouTube video ka link (optional — style ke andaaz ke liye)",
            placeholder="https://www.youtube.com/watch?v=...",
            lines=1,
        )
        youtube_btn = gr.Button("🔍 Style check karo (free, quota nahi lagega)")
        youtube_info = gr.Textbox(
            label="YouTube style check ka result", interactive=False, lines=4
        )
        youtube_thumbnail = gr.Image(
            label="Us video ka thumbnail", interactive=False, height=180
        )
        youtube_title_state = gr.State("")
        scenes_btn = gr.Button(
            "✂️ Story se scenes banao (free, quota nahi lagega)",
            variant="primary",
        )
        scenes_out = gr.Textbox(
            label="Scene prompts (copy bhi kar sakte ho)",
            interactive=False,
            lines=10,
        )
        scene_selector = gr.Radio(
            choices=["Scene 1"],
            value=None,
            label="Kaunsa scene generate karna hai? (prompt upar bhar jayega)",
        )
        scene_prompts_state = gr.State([])

        youtube_btn.click(
            fn=check_youtube_style,
            inputs=[youtube_link],
            outputs=[
                style_dropdown,
                youtube_info,
                youtube_thumbnail,
                youtube_title_state,
            ],
        )
        scenes_btn.click(
            fn=make_scene_prompts,
            inputs=[
                story_input,
                character_input,
                style_dropdown,
                max_scenes,
                youtube_title_state,
            ],
            outputs=[scenes_out, scene_selector, scene_prompts_state, prompt],
        )
        scene_selector.change(
            fn=select_scene,
            inputs=[scene_selector, scene_prompts_state],
            outputs=[prompt],
        )

        gr.Markdown(
            """
            ### 🎞️ Clips jodo — poori story ek video me
            Saare scene clips ban jayein toh yahan **sahi order me**
            upload karo (file naam `1.mp4`, `2.mp4`... rakhoge toh order
            pakka rahega) aur ek MP4 bana lo. Ye CPU par hota hai,
            **GPU quota bilkul nahi lagta**.
            """
        )
        merge_files = gr.File(
            label="Scene clips upload karo (2-6 MP4 files)",
            file_count="multiple",
            file_types=[".mp4", ".mov", ".webm", ".mkv"],
            type="filepath",
        )
        merge_size = gr.Radio(
            choices=list(RESOLUTIONS.keys()),
            value=MERGE_DEFAULT_RESOLUTION,
            label="Final video ka size",
        )
        merge_btn = gr.Button("🎞️ Clips jodo (free, quota nahi lagega)")
        merged_video = gr.Video(label="Poori story video", format="mp4")
        merge_info = gr.Textbox(label="Details", interactive=False)
        merge_btn.click(
            fn=merge_uploaded_clips,
            inputs=[merge_files, merge_size],
            outputs=[merged_video, merge_info],
        )

if __name__ == "__main__":
    demo.queue(max_size=20).launch()
