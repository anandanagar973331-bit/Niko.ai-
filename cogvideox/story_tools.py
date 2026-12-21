"""
Story + Style helpers for Niko AI Video Generator
==================================================

Pure-Python, CPU-only helpers shared by the Wan 2.2 and CogVideoX
versions of the app. No torch / gradio imports here, so this module is
easy to test on its own and costs ZERO GPU quota to run.

What it does:
- STYLE_PRESETS: Hinglish-labelled visual styles -> English prompt suffix.
- split_story_into_scenes(): story ko chhote scenes me todta hai.
- build_scene_prompts(): har scene ke liye ready-to-generate prompt,
  same character description ke saath (consistency ke liye).
- fetch_youtube_style_hint(): YouTube link se sirf public oEmbed
  metadata (title / channel / thumbnail) lekar style ka andaaz lagata
  hai. Video DOWNLOAD nahi hota, koi copy nahi banti — sirf general
  style inspiration ke liye hai.
- merge_video_clips(): bane hue scene clips ko ffmpeg se ek MP4 me
  jodta hai (CPU par, GPU quota nahi lagta).
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request

# ---------------------------------------------------------------------------
# Style presets: Hinglish label -> English style suffix for the prompt.
# Video models English prompt sabse achhe se samajhte hain, isliye style
# hamesha English me jodte hain, chahe story Hinglish me ho.
# ---------------------------------------------------------------------------
STYLE_PRESETS = {
    "Cinematic Film (film jaisa)": (
        "cinematic film look, dramatic lighting, rich colors, shallow depth "
        "of field, slow smooth camera movement, emotional mood, high detail"
    ),
    "Cartoon / Kids Story (bachcho ki kahani)": (
        "colorful 2D cartoon animation for kids, bright cheerful colors, "
        "cute rounded characters, simple clean background, soft daylight, "
        "gentle camera movement, happy friendly mood"
    ),
    "Anime (Japanese cartoon jaisa)": (
        "Japanese anime style, vibrant colors, expressive characters, "
        "detailed painted background, dynamic camera angles, emotional "
        "storytelling mood"
    ),
    "Realistic (asli jaisa)": (
        "photorealistic, natural lighting, real-life colors, detailed skin "
        "and textures, steady handheld camera movement, documentary feel"
    ),
    "Horror / Dark (darawna)": (
        "dark horror atmosphere, dim moody lighting, fog, deep shadows, "
        "desaturated colors, slow creeping camera movement, tense scary mood"
    ),
    "Funny / Comedy (hasne wala)": (
        "bright comedy style, exaggerated funny expressions, vivid colors, "
        "playful fast camera movement, lighthearted cheerful mood"
    ),
    "Nature Documentary (jungle / janwar)": (
        "nature documentary style, golden natural light, lush green "
        "environment, telephoto lens look, slow tracking camera movement, "
        "peaceful majestic mood"
    ),
    "3D Animation (3D cartoon jaisa)": (
        "modern 3D animated film look, soft studio lighting, smooth "
        "rounded characters, rich detailed environment, gentle orbiting "
        "camera movement, heartwarming mood"
    ),
}

DEFAULT_STYLE = "Cinematic Film (film jaisa)"

# Free quota honesty: har scene = ek alag clip = alag GPU call.
# 6 se zyada scenes ek story me free quota me realistic nahi hain.
MAX_SCENES_CAP = 6
DEFAULT_MAX_SCENES = 4


def _resolve_style(style_key):
    """Return (label, suffix) for a preset key, tolerant of loose input."""
    if style_key in STYLE_PRESETS:
        return style_key, STYLE_PRESETS[style_key]
    if style_key:
        lowered = str(style_key).strip().lower()
        for label, suffix in STYLE_PRESETS.items():
            if lowered in label.lower() or label.lower().startswith(lowered):
                return label, suffix
    return DEFAULT_STYLE, STYLE_PRESETS[DEFAULT_STYLE]


# ---------------------------------------------------------------------------
# Story -> scenes
# ---------------------------------------------------------------------------
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?।])\s+")
# Lambe bina-full-stop wale Hinglish sentences ko todne ke liye connectors.
_CONNECTOR_SPLIT = re.compile(
    r"\s+(?:phir|uske baad|tabhi|then|after that|aur phir)\s+", re.IGNORECASE
)


def _split_units(story):
    """Story ko paragraph / sentence units me todo."""
    text = re.sub(r"[ \t]+", " ", (story or "").strip())
    if not text:
        return []

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    units = []
    for para in paragraphs:
        para = para.replace("\n", " ").strip()
        sentences = [s.strip() for s in _SENTENCE_SPLIT.split(para) if s.strip()]
        for sentence in sentences:
            # Bahut lamba sentence (bina full stop) connectors par todo,
            # taaki har scene ek chhota clip ban sake.
            if len(sentence.split()) > 28:
                parts = [p.strip() for p in _CONNECTOR_SPLIT.split(sentence) if p.strip()]
                units.extend(parts if len(parts) > 1 else [sentence])
            else:
                units.append(sentence)
    return units


def _merge_short_fragments(units, min_words=4):
    """Chhote tukdo ('Phir wo gaya.') ko pichle scene se jod do."""
    merged = []
    for unit in units:
        if merged and len(unit.split()) < min_words:
            merged[-1] = merged[-1].rstrip(".!?। ") + ", " + unit
        else:
            merged.append(unit)
    # Pehla unit hi chhota ho toh use dusre se jod do.
    if len(merged) > 1 and len(merged[0].split()) < min_words:
        merged[1] = merged[0].rstrip(".!?। ") + ", " + merged[1]
        merged.pop(0)
    return merged


def split_story_into_scenes(story, max_scenes=DEFAULT_MAX_SCENES):
    """Split a story into at most ``max_scenes`` scene texts (cap 6).

    Paragraphs/sentences ko order me rakha jata hai; units zyada hon toh
    barabar groups me baant dete hain, taaki story ka flow na toote.
    Empty story -> empty list.
    """
    try:
        max_scenes = int(max_scenes)
    except (TypeError, ValueError):
        max_scenes = DEFAULT_MAX_SCENES
    max_scenes = max(1, min(MAX_SCENES_CAP, max_scenes))

    units = _merge_short_fragments(_split_units(story))
    if not units:
        return []
    if len(units) <= max_scenes:
        return units

    # Units ko max_scenes groups me jitna ho sake barabar baanto.
    scenes = []
    base, extra = divmod(len(units), max_scenes)
    index = 0
    for group in range(max_scenes):
        size = base + (1 if group < extra else 0)
        chunk = units[index:index + size]
        index += size
        scenes.append(" ".join(chunk))
    return scenes


# ---------------------------------------------------------------------------
# Scenes -> prompts
# ---------------------------------------------------------------------------
def build_scene_prompts(story, character="", style_key=None,
                        youtube_title=None, max_scenes=DEFAULT_MAX_SCENES):
    """Har scene ke liye ek ready prompt banao.

    Prompt = same character description (consistency) + scene text +
    English style suffix + continuity note. Story Hinglish me ho toh
    scene text waise ka waisa rehta hai (fake translation nahi karte) —
    English story par result sabse achha aata hai, ye UI me likha hai.
    """
    scenes = split_story_into_scenes(story, max_scenes=max_scenes)
    _, style_suffix = _resolve_style(style_key)
    character = (character or "").strip().rstrip(".")
    youtube_title = (youtube_title or "").strip()

    prompts = []
    for scene in scenes:
        scene_text = scene.strip().rstrip(".!?। ")
        parts = []
        if character:
            parts.append(character)
        parts.append(scene_text)
        prompt = ", ".join(parts)
        prompt += ". " + style_suffix
        prompt += (
            ", same character appearance and outfit in every scene, "
            "one clear action, smooth continuous motion, "
            "no text, no subtitles, no watermark"
        )
        if youtube_title:
            # Sirf general mood ki inspiration — kisi ke characters ya
            # scenes copy karne ko model ko kabhi nahi kehte.
            prompt += (
                f". Original scene, only inspired by the general mood of "
                f"a video titled '{youtube_title}', do not copy its "
                f"characters or scenes"
            )
        prompts.append(prompt)
    return prompts


# ---------------------------------------------------------------------------
# YouTube link -> style hint (oEmbed metadata only, NO download)
# ---------------------------------------------------------------------------
_YOUTUBE_HOSTS = {
    "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
    "youtube-nocookie.com", "www.youtube-nocookie.com",
}
_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,}$")

# Title ke keywords -> suggested preset. Order matter karta hai:
# pehle specific (anime/cartoon/horror), phir general.
_STYLE_KEYWORDS = [
    ("Anime (Japanese cartoon jaisa)",
     ["anime", "naruto", "one piece", "dragon ball", "goku", "manga"]),
    ("Horror / Dark (darawna)",
     ["horror", "scary", "bhoot", "ghost", "darawna", "haunted", "creepy",
      "paranormal", "chudail"]),
    ("Cartoon / Kids Story (bachcho ki kahani)",
     ["cartoon", "kids", "children", "nursery", "rhyme", "panchatantra",
      "story for kids", "bachcho", "baby shark", "cocomelon", "chuchu"]),
    ("Funny / Comedy (hasne wala)",
     ["comedy", "funny", "hasna", "mazedaar", "jokes", "prank", "hansi"]),
    ("Nature Documentary (jungle / janwar)",
     ["wildlife", "nature", "documentary", "jungle", "animal", "safari",
      "national geographic", "janwar", "tiger", "elephant"]),
    ("3D Animation (3D cartoon jaisa)",
     ["3d animation", "3d cartoon", "pixar style", "cgi"]),
    # "kahani" jaisa general shabd sabse baad me — horror/comedy wali
    # kahani ko galti se kids cartoon na samajh lein.
    ("Cartoon / Kids Story (bachcho ki kahani)",
     ["moral story", "kahani", "animated story"]),
    ("Realistic (asli jaisa)",
     ["vlog", "real life", "travel", "recipe", "cooking", "review"]),
    ("Cinematic Film (film jaisa)",
     ["cinematic", "movie", "film", "trailer", "short film", "teaser"]),
]


def extract_youtube_video_id(url):
    """Valid YouTube video URL se video ID nikalo, warna None."""
    if not url or not isinstance(url, str):
        return None
    url = url.strip()
    if not url:
        return None
    if "://" not in url:
        url = "https://" + url
    try:
        parsed = urllib.parse.urlparse(url)
    except ValueError:
        return None
    host = (parsed.hostname or "").lower()

    video_id = None
    if host in ("youtu.be", "www.youtu.be"):
        video_id = parsed.path.strip("/").split("/")[0]
    elif host in _YOUTUBE_HOSTS:
        if parsed.path == "/watch":
            video_id = urllib.parse.parse_qs(parsed.query).get("v", [None])[0]
        else:
            match = re.match(r"^/(?:shorts|live|embed|v)/([^/?#]+)", parsed.path)
            if match:
                video_id = match.group(1)
    else:
        return None

    if video_id and _VIDEO_ID_RE.match(video_id):
        return video_id
    return None


def infer_style_from_title(title, author=""):
    """Video title/channel ke keywords se style preset guess karo."""
    haystack = f"{title or ''} {author or ''}".lower()
    for label, keywords in _STYLE_KEYWORDS:
        if any(keyword in haystack for keyword in keywords):
            return label
    return DEFAULT_STYLE


def _fetch_oembed(canonical_url, timeout):
    """Public oEmbed endpoint se metadata lo (API key nahi chahiye)."""
    endpoint = "https://www.youtube.com/oembed?" + urllib.parse.urlencode(
        {"url": canonical_url, "format": "json"}
    )
    request = urllib.request.Request(
        endpoint, headers={"User-Agent": "Mozilla/5.0 (NikoVideoGenerator)"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read(65536)
    return json.loads(raw.decode("utf-8", errors="replace"))


def fetch_youtube_style_hint(url, timeout=6, _fetch_json=None):
    """YouTube link se style hint lo — video download BILKUL nahi hota.

    Returns dict hamesha (crash kabhi nahi):
      {ok, title, author, thumbnail_url, suggested_style, error}
    Sirf title/channel/thumbnail (public oEmbed metadata) use hota hai,
    isliye ye sirf ek andaaz hai, exact style copy nahi.
    """
    result = {
        "ok": False,
        "title": "",
        "author": "",
        "thumbnail_url": "",
        "suggested_style": DEFAULT_STYLE,
        "error": "",
    }
    video_id = extract_youtube_video_id(url)
    if not video_id:
        result["error"] = (
            "Ye sahi YouTube video link nahi lag raha. Video kholkar "
            "Share -> Copy link karke wo link yahan paste karo."
        )
        return result

    canonical_url = f"https://www.youtube.com/watch?v={video_id}"
    fetch = _fetch_json or (lambda u: _fetch_oembed(u, timeout))
    try:
        data = fetch(canonical_url)
    except urllib.error.HTTPError as exc:
        result["error"] = (
            "YouTube se video ki jaankari nahi mili "
            f"(error {exc.code}). Video private/age-restricted ho sakta "
            "hai. Style khud dropdown se chun lo, story phir bhi chalegi."
        )
        return result
    except Exception:
        result["error"] = (
            "YouTube se connect nahi ho paya (network slow ho sakta hai). "
            "Style khud dropdown se chun lo, story phir bhi chalegi."
        )
        return result

    if not isinstance(data, dict) or not data.get("title"):
        result["error"] = (
            "Video ki jaankari khaali aayi. Style khud dropdown se chun lo."
        )
        return result

    result["ok"] = True
    result["title"] = str(data.get("title", "")).strip()
    result["author"] = str(data.get("author_name", "")).strip()
    result["thumbnail_url"] = str(data.get("thumbnail_url", "")).strip()
    result["suggested_style"] = infer_style_from_title(
        result["title"], result["author"]
    )
    return result


# ---------------------------------------------------------------------------
# Scene clips ko ek MP4 me jodo (CPU ffmpeg, GPU quota zero)
# ---------------------------------------------------------------------------
def find_ffmpeg():
    """ffmpeg binary dhoondo: pehle imageio-ffmpeg, phir system PATH."""
    try:
        import imageio_ffmpeg

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass
    return shutil.which("ffmpeg")


def merge_video_clips(paths, output_path=None, width=832, height=480,
                      fps=24, timeout=600):
    """2-6 clips ko re-encode karke ek MP4 me jodo. Output path return.

    Har clip ko same size/fps par scale+pad karte hain, isliye alag-alag
    size ke clips bhi jud jate hain. Audio nahi rakha jata (generated
    clips waise bhi silent hote hain). Galti par ValueError/RuntimeError
    Hinglish message ke saath.
    """
    paths = [str(p) for p in (paths or []) if p]
    if len(paths) < 2:
        raise ValueError("Clips jodne ke liye kam se kam 2 video files do.")
    if len(paths) > 6:
        raise ValueError("Ek baar me zyada se zyada 6 clips jod sakte ho.")
    for path in paths:
        if not os.path.isfile(path):
            raise ValueError(f"Ek file nahi mili: {os.path.basename(path)}")

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise RuntimeError(
            "ffmpeg nahi mila, isliye clips nahi jud paye. "
            "requirements.txt me imageio-ffmpeg hona chahiye."
        )

    width = int(width) // 2 * 2  # H.264 ko even size chahiye
    height = int(height) // 2 * 2
    fps = max(1, int(fps))

    if not output_path:
        output_path = os.path.join(
            tempfile.mkdtemp(prefix="merged_"), "niko-story-video.mp4"
        )

    filters = []
    labels = []
    for i in range(len(paths)):
        filters.append(
            f"[{i}:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
            f"fps={fps},format=yuv420p[v{i}]"
        )
        labels.append(f"[v{i}]")
    filter_complex = ";".join(filters) + ";" + "".join(labels) + (
        f"concat=n={len(paths)}:v=1:a=0[outv]"
    )

    command = [ffmpeg, "-y"]
    for path in paths:
        command += ["-i", path]
    command += [
        "-filter_complex", filter_complex,
        "-map", "[outv]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-movflags", "+faststart",
        output_path,
    ]

    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError(
            "Clips jodne me bahut time lag gaya. Chhote clips try karo."
        )
    if completed.returncode != 0 or not os.path.isfile(output_path):
        tail = (completed.stderr or "").strip().splitlines()[-3:]
        detail = " ".join(tail)[:300]
        raise RuntimeError(
            "Clips nahi jud paye — koi file kharab ya alag format ki ho "
            f"sakti hai. MP4 clips hi do. ({detail})"
        )
    return output_path
