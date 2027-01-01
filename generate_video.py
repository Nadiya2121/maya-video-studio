import array
import asyncio
import base64
import html
import io
import json
import math
import os
import re
import subprocess
import time
import urllib.parse
import wave
from pathlib import Path

import edge_tts
import requests
from google import genai
from google.genai import types
from gtts import gTTS
from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright

OUTPUT_DIR = Path("output")
WORK_DIR = Path("workdir")
CUSTOM_CLIPS_DIR = Path("custom_clips")
BGM_DIR = Path("bgm")
BG_LIBRARY_DIR = Path("bg_library")
TEMPLATE_PATH = Path("templates/card_template.html")
CARTOON_STAGE_PATH = Path("templates/cartoon_stage.html")
CARTOON_CHARS_PATH = Path("templates/cartoon_characters.js")
CARTOON_FX_PATH = Path("templates/cartoon_fx_pack.js")

HEADERS = {
    "User-Agent": "MayaVideoStudio/4.5 (https://github.com; educational-bot)"
}

WEB_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9,bn;q=0.8"
}

WATERMARK_DOMAINS = (
    "shutterstock.com",
    "istockphoto.com",
    "gettyimages.com",
    "alamy.com",
    "depositphotos.com",
    "123rf.com",
    "dreamstime.com",
    "vecteezy.com",
    "stock.adobe.com",
    "freepik.com",
    "fbsbx.com",
    "lookaside."
)

CARTOON_CHAR_IDS = [
    "boy", "father", "mother", "girl", "friend", "brother", "sister",
    "shopkeeper", "officer", "doctor", "police", "teacher", "student",
    "grandpa", "grandma", "farmer", "fisherman", "boss", "worker", "chef",
    "rickshaw", "child_boy", "child_girl", "rich_man", "poor_man",
    "lawyer", "reporter", "villain", "aunt", "narrator",
    "thief", "king", "queen", "ghost", "scientist", "soldier",
    "judge", "beggar", "groom", "bride"
]

CARTOON_KEYWORDS = (
    "কার্টুন", "cartoon", "২ডি", "2d", "এনিমেশন", "অ্যানিমেশন", "animation",
    "গল্প", "কাহিনী", "কাহিনি", "ডায়লগ", "ডায়লগ", "রূপকথা", "নাটিকা", "story"
)

_LIVE_RELEASE_ID: int | None = None


def encode_live_thumbnail_b64(img_bytes_or_path: bytes | Path | None) -> str:
    if not img_bytes_or_path:
        return ""
    try:
        if isinstance(img_bytes_or_path, Path):
            if not img_bytes_or_path.exists():
                return ""
            im = Image.open(img_bytes_or_path)
        else:
            im = Image.open(io.BytesIO(img_bytes_or_path))
        with im:
            rgb = im.convert("RGB")
            rgb.thumbnail((270, 480), Image.Resampling.LANCZOS)
            for q in (62, 46):
                buf = io.BytesIO()
                rgb.save(buf, "JPEG", quality=q, optimize=True)
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                if len(b64) <= 60000:
                    return b64
    except Exception:
        pass
    return ""


def publish_live_preview(
    pct: int,
    stage: str,
    label: str,
    dialogue: str = "",
    thumb_b64: str = "",
    seo: dict | None = None
) -> None:
    global _LIVE_RELEASE_ID
    gh_token = os.environ.get("GH_TOKEN", "").strip()
    gh_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    run_id = os.environ.get("GITHUB_RUN_ID", "").strip()
    if not gh_token or not gh_repo or not run_id:
        return

    body_obj: dict = {
        "run_id": run_id,
        "pct": max(0, min(100, int(pct))),
        "stage": stage,
        "label": label[:120],
        "dialogue": dialogue[:220],
        "thumb_b64": thumb_b64,
        "ts": int(time.time())
    }
    if seo:
        body_obj["seo"] = seo

    payload = json.dumps(body_obj, ensure_ascii=False)
    gh_headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json"
    }

    try:
        if _LIVE_RELEASE_ID is None:
            r = requests.get(
                f"https://api.github.com/repos/{gh_repo}/releases/tags/live-preview",
                headers=gh_headers,
                timeout=10
            )
            if r.ok:
                _LIVE_RELEASE_ID = r.json().get("id")
            elif r.status_code == 404:
                cr = requests.post(
                    f"https://api.github.com/repos/{gh_repo}/releases",
                    headers=gh_headers,
                    json={
                        "tag_name": "live-preview",
                        "name": "Maya Live Studio Preview",
                        "body": payload,
                        "prerelease": True
                    },
                    timeout=12
                )
                if cr.ok:
                    _LIVE_RELEASE_ID = cr.json().get("id")
                    return

        if _LIVE_RELEASE_ID is not None:
            requests.patch(
                f"https://api.github.com/repos/{gh_repo}/releases/{_LIVE_RELEASE_ID}",
                headers=gh_headers,
                json={"body": payload},
                timeout=10
            )
    except Exception as e:
        print(f"Live preview update notice: {e}")


def run_cmd(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{proc.stderr}")
    return proc.stdout.strip()


def get_media_duration(media_path: Path) -> float:
    out = run_cmd([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(media_path)
    ])
    return max(1.5, float(out))


def pcm_to_mp3(pcm_bytes: bytes, sample_rate: int, tmp_wav: Path, out_mp3: Path) -> None:
    with wave.open(str(tmp_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    run_cmd([
        "ffmpeg", "-y",
        "-i", str(tmp_wav),
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        "-ar", "44100",
        str(out_mp3)
    ])


def find_bgm_file(mood: str) -> Path | None:
    if not BGM_DIR.exists():
        return None
    exts = {".mp3", ".wav", ".m4a", ".ogg"}
    files = [p for p in sorted(BGM_DIR.iterdir()) if p.is_file() and p.suffix.lower() in exts]
    if not files:
        return None
    m = (mood or "calm").lower()
    for p in files:
        if m in p.stem.lower():
            return p
    return files[0]


def mix_background_music(video_mp4: Path, mood: str) -> None:
    bgm_file = find_bgm_file(mood)
    if not bgm_file:
        return
    try:
        print(f"Mixing background music ({bgm_file.name}) at 13% volume...")
        tmp_out = WORK_DIR / "final_with_bgm.mp4"
        run_cmd([
            "ffmpeg", "-y",
            "-i", str(video_mp4),
            "-stream_loop", "-1",
            "-i", str(bgm_file),
            "-filter_complex",
            "[0:a]volume=1.0[vo];[1:a]volume=0.13[bg];[vo][bg]amix=inputs=2:duration=first:normalize=0,aresample=44100[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            str(tmp_out)
        ])
        if tmp_out.exists() and tmp_out.stat().st_size > 10000:
            tmp_out.replace(video_mp4)
    except Exception as e:
        print(f"BGM mix notice: {e}")


def call_gemini_json(prompt: str, api_key: str) -> dict:
    client = genai.Client(api_key=api_key)
    candidates = [
        "gemini-3.5-flash-lite",
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash",
        "gemini-3-flash"
    ]
    last_err = None
    raw_text = ""

    for model in candidates:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=model, contents=prompt)
                raw_text = resp.text or ""
                if raw_text:
                    break
            except Exception as err:
                last_err = err
                msg = str(err)
                is_transient = any(
                    k in msg
                    for k in ("503", "UNAVAILABLE", "high demand", "429", "RESOURCE_EXHAUSTED")
                )
                is_not_found = any(
                    k in msg
                    for k in ("404", "NOT_FOUND", "no longer available")
                )
                if is_transient and attempt == 0:
                    print(f"Model {model} busy (503/429), retrying in 4s...")
                    time.sleep(4)
                    continue
                if is_transient or is_not_found:
                    print(f"Switching model from {model}: {msg[:120]}")
                    break
                raise
        if raw_text:
            break

    if not raw_text:
        raise RuntimeError(f"Gemini script generation failed: {last_err}")

    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match:
        raise ValueError(f"Invalid JSON from Gemini:\n{raw_text}")
    return json.loads(match.group(0))


def is_full_user_script(text: str) -> bool:
    if len(text) >= 160 or "\n" in text:
        return True
    if re.search(r"[:：]\s*\S+", text) and len(text) > 70:
        return True
    return False


def is_cartoon_request(topic: str, media_mode: str, script_text: str) -> bool:
    if media_mode in ("cartoon", "story"):
        return True
    if script_text:
        return True
    low = topic.lower()
    if any(k in low for k in CARTOON_KEYWORDS):
        return True
    if is_full_user_script(topic):
        return True
    return False


def detect_part_mode(raw_input: str) -> tuple[bool, int]:
    low = raw_input.lower()
    if any(k in low for k in ("পার্ট ১", "পর্ব ১", "part 1", "part-1")):
        return (True, 1)
    if any(k in low for k in ("পার্ট ২", "পর্ব ২", "part 2", "part-2")):
        return (False, 2)
    return (False, 0)


# ============================================================
# PART 1: 2D CARTOON STORY & MULTI-VOICE ENGINE
# ============================================================

def generate_cartoon_script(raw_input: str, api_key: str, is_custom_script: bool, part_num: int) -> dict:
    char_list_str = ", ".join(CARTOON_CHAR_IDS)

    if is_custom_script:
        task_instruction = f"""The user provided their OWN FULL SCRIPT / STORY (from ChatGPT or written by hand).
Convert the user's EXACT script below into structured 2D animated cartoon scenes.
CRITICAL: DO NOT rewrite, invent a new plot, or skip the user's dialogues! Keep every dialogue and story beat faithful to the user's exact script.
{"Focus on Part 1 smoothly if the script has multiple parts." if part_num == 1 else ""}

USER SCRIPT:
\"\"\"{raw_input}\"\"\""""
    else:
        part_hint = ""
        if part_num == 1:
            part_hint = "This is PART 1 (পর্ব ১) — build up the story deeply and end at an exciting cliffhanger!"
        elif part_num == 2:
            part_hint = "This is PART 2 (পর্ব ২) — continue and give a satisfying climax and moral ending!"
        task_instruction = f"""Create a gripping, emotional, funny, horror, winter-village, fairy-tale or moral 2D animated Bengali story script (about 75-180 seconds, 10 to 22 scenes depending on story depth) about:
TOPIC: {raw_input}
{part_hint}"""

    prompt = f"""You are Maya (মায়া), a super-creative Bangladeshi 2D Cartoon Story Director (like Arafat Islam Animator & top Bengali animated story channels).
{task_instruction}

Available 2D Character IDs (pick ONLY from this exact list):
{char_list_str}

Available Fallback Background Keys:
village_house, pond, pond_night, indoor_room, market, office, city

Available Hand Props:
none, money, fish, phone, book, file, box, bag, mic, cup, tea_cup, food, trophy, sword, stick, lantern, umbrella, key, flower, letter

Available Weather / Time Atmosphere:
none, morning, sunny, sunset, night, rain, fog, winter_morning, snow

Available Special 2D Scene Effects (you can also combine two with comma like "crowd_walk,rickshaw_pass" or "sunbeams,birds"):
none, crowd_walk, rickshaw_pass, river_boat, wind_gust, sunbeams, lightning_storm, fight_action, fish_jump, money_rain, confetti, rain, hearts, stars, birds, ghost_orbs, leaves, campfire, cold_wind

Available Camera Focus:
none, left, right, center, shake
- Use "left" or "right" when the speaker delivers a dramatic/angry/emotional close-up line!
- Use "shake" during shock, thunder, or fight scenes.

DYNAMIC COSTUME & APPEARANCE SYSTEM (Change outfits, accessories & look automatically per scene to fit weather, occasion, and character transformation!):
- outfit: "" (preset default) OR any of: "sweater", "jacket", "shawl", "raincoat", "plaid_shirt", "vest_lungi", "shirt_lungi", "kurta_lungi", "punjabi", "suit", "formal_shirt", "tshirt", "tshirt_shorts", "shirt", "saree", "salwar", "frock", "torn_clothes", "royal_robe", "doctor_coat", "police_uniform", "school_uniform", "chef_coat", "ghost_sheet"
- bottom_type: "" (auto) OR "pants", "lungi", "skirt_saree", "shorts"
- accessories: [] (omit if default) OR array like ["muffler"], ["shawl_wrap"], ["gamcha"], ["tie"], ["necklace"], ["id_card"], ["badge"], ["stethoscope"]
- headwear: "", "none", "beanie", "hood", "tupi", "cap", "gamcha_head", "gamcha_cap", "helmet", "police_cap", "chef_hat", "crown", "turban", "thief_mask", "hijab"
- facial_hair: "", "none", "mustache_grey", "mustache_dark", "light_beard", "goatee", "full_beard_grey", "full_beard_dark"
- hair_style: "", "parted", "bald_sides", "spiky", "curly", "messy", "ghomta", "long_braid", "ponytail", "bun", "twin_tails", "shoulder_bob", "neat", "swept"
- shirt_color / pants_color: hex color like "#1d4ed8" (optional)
- glasses: true or false (omit if default)
- scale: number 0.78 to 1.08 (omit if default)
- custom_emoji: single creative emoji if holding something unique not in Hand Props (e.g. "🥭", "💍", "🔪", "🕯️", "🎸", "💉", "⚽", "🔥"), else ""

Return STRICT JSON ONLY:
{{
  "title": "গল্পের নাম",
  "mood": "emotional",
  "seo_title": "ভাইরাল বাংলা টাইটেল (ইউটিউব/ফেসবুকের জন্য)",
  "seo_description": "গল্প সম্পর্কে ২ লাইনের সুন্দর বাংলা বিবরণ",
  "seo_hashtags": "#BanglaCartoon #BengaliStory #AnimationBD #MayaStory",
  "scenes": [
    {{
      "mode": "dialogue",
      "bg_key": "rural_market",
      "bg_type": "market",
      "bg_prompt": "2D flat vector cartoon background illustration of a lively Bangladeshi village market road with shops and trees, clean bold dark outlines, bright colors, NO people, NO characters, NO text",
      "weather": "morning",
      "effect": "crowd_walk,rickshaw_pass",
      "camera_focus": "left",
      "speaker_name": "রহিম",
      "speaker_role": "দোকানদার",
      "speaker_voice": "adult_male",
      "dialogue": "আজ বাজারে অনেক ভিড়, নতুন মাল সব এসেছে!",
      "popup_text": "ব্যস্ত বাজার",
      "popup_style": "",
      "characters": [
        {{
          "id": "shopkeeper",
          "position": "left",
          "emotion": "happy",
          "pose": "waving",
          "motion": "walk",
          "prop": "bag",
          "outfit": "",
          "headwear": "",
          "accessories": [],
          "is_speaker": true
        }},
        {{
          "id": "boy",
          "position": "right",
          "emotion": "neutral",
          "pose": "idle",
          "motion": "walk",
          "prop": "money",
          "outfit": "",
          "headwear": "",
          "accessories": [],
          "is_speaker": false
        }}
      ],
      "ledger_title": "",
      "ledger_rows": []
    }}
  ]
}}

STRICT CARTOON RULES:
1. Scene count: 10 to 26 scenes (keep every 'dialogue' concise 10-22 words so pacing is crisp!).
2. ALWAYS use rich 2D special effects & costumes matching every scene:
   - Market / street scenes: "crowd_walk,rickshaw_pass"
   - River / pond scenes: "river_boat" or "fish_jump"
   - Morning scenes: weather "morning", effect "sunbeams,birds"
   - Storm scenes: weather "rain", effect "lightning_storm,wind_gust"
   - Fight / chase scenes: effect "fight_action", camera_focus "shake", motion "fight_lunge" or "run"
   - Winter scenes: weather "winter_morning", "sweater"/"shawl"/"jacket", "beanie"/"hood", ["muffler"], "tea_cup", "campfire" or "cold_wind"
3. 'mood' MUST be one of: "happy", "sad", "emotional", "suspense", "funny".
4. 'speaker_voice' MUST be one of: "narrator", "young_male", "adult_male", "old_male", "female", "young_female", "old_female", "child".
5. When the narrator speaks, set 'speaker_name' to "কথক" (NEVER write "ন্যারেটর").
6. 'characters' array: 1 character ("center") or 2 characters ("left" and "right").
7. 'emotion' MUST be one of: "neutral", "happy", "sad", "angry", "crying", "surprised", "thinking".
8. 'pose' MUST be one of: "idle", "pointing", "waving", "holding", "thinking", "crying_wipe".
9. 'motion' MUST be one of: "walk", "run", "bounce", "shake", "fight_lunge", "idle".
10. Use descriptive reusable English 'bg_key' names so backgrounds are saved and reused in bg_library!
11. 'bg_prompt' MUST always be in English: "2D flat vector cartoon background scenery, bold dark outlines, NO people, NO characters, NO text".
12. For profit/loss or rule lists, use "mode": "ledger", "ledger_title", and 3-5 "ledger_rows": [{{"label": "...", "value": "...", "total": false/true}}]."""

    data = call_gemini_json(prompt, api_key)
    scenes = data.get("scenes", [])
    if not scenes:
        raise ValueError("Gemini cartoon script returned no scenes.")
    data["scenes"] = scenes[:27]
    return data


def validate_and_fit_portrait(src_path: Path, dst_path: Path) -> bool:
    try:
        with Image.open(src_path) as im:
            rgb = im.convert("RGB")
            if rgb.width < 320 or rgb.height < 420:
                return False
            fitted = ImageOps.fit(rgb, (720, 1280), Image.Resampling.LANCZOS)
            fitted.save(dst_path, "JPEG", quality=86)
            return True
    except Exception:
        return False


def save_bg_to_github_library(safe_key: str, jpg_bytes: bytes) -> None:
    gh_token = os.environ.get("GH_TOKEN", "").strip()
    gh_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if not gh_token or not gh_repo or not jpg_bytes:
        return

    api_url = f"https://api.github.com/repos/{gh_repo}/contents/bg_library/{safe_key}.jpg"
    gh_headers = {
        "Authorization": f"Bearer {gh_token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json"
    }

    try:
        check = requests.get(api_url, headers=gh_headers, timeout=10)
        if check.ok:
            return
        b64_content = base64.b64encode(jpg_bytes).decode("ascii")
        res = requests.put(
            api_url,
            headers=gh_headers,
            json={
                "message": f"Auto-save 2D cartoon background: {safe_key}.jpg",
                "content": b64_content
            },
            timeout=20
        )
        if res.ok:
            print(f"Auto-saved background to bg_library/{safe_key}.jpg")
        else:
            print(f"bg_library save notice ({safe_key}): HTTP {res.status_code}")
    except Exception as e:
        print(f"bg_library upload notice ({safe_key}): {e}")


def get_cartoon_bg_data_uri(
    bg_key: str,
    bg_prompt: str,
    bg_cache: dict[str, str],
    seed_base: int
) -> str:
    raw_key = (bg_key or "default").strip().lower()
    safe_key = re.sub(r"[^a-z0-9_-]+", "_", raw_key).strip("_")[:48] or "scene_bg"

    if safe_key in bg_cache:
        return bg_cache[safe_key]

    local_lib_file = BG_LIBRARY_DIR / f"{safe_key}.jpg"
    if local_lib_file.exists() and local_lib_file.stat().st_size > 10000:
        b64 = base64.b64encode(local_lib_file.read_bytes()).decode("ascii")
        uri = f"data:image/jpeg;base64,{b64}"
        bg_cache[safe_key] = uri
        print(f"Loaded instant background from bg_library/{safe_key}.jpg")
        return uri

    prompt = (
        f"{bg_prompt}, 2D flat vector cartoon background art, clean bold outlines, "
        "empty scenery, no people, no characters, no text, no watermark"
    )
    clean_prompt = re.sub(r"\s+", " ", prompt).strip()[:360]
    tmp_path = WORK_DIR / f"bg_raw_{safe_key}_{len(bg_cache)}.img"
    dst_path = WORK_DIR / f"bg_fit_{safe_key}_{len(bg_cache)}.jpg"

    for attempt, model_param in enumerate(("&model=flux", "")):
        try:
            ai_url = (
                f"https://image.pollinations.ai/prompt/{urllib.parse.quote(clean_prompt, safe='')}"
                f"?width=768&height=1344&nologo=true{model_param}&seed={seed_base + attempt * 11}"
            )
            r = requests.get(ai_url, headers=WEB_HEADERS, timeout=45)
            ctype = (r.headers.get("Content-Type") or "").lower()
            if r.ok and len(r.content) > 15000 and ("image" in ctype or not ctype):
                tmp_path.write_bytes(r.content)
                if validate_and_fit_portrait(tmp_path, dst_path):
                    jpg_bytes = dst_path.read_bytes()
                    b64 = base64.b64encode(jpg_bytes).decode("ascii")
                    uri = f"data:image/jpeg;base64,{b64}"
                    bg_cache[safe_key] = uri
                    print(f"Generated AI 2D cartoon background for '{safe_key}'")
                    save_bg_to_github_library(safe_key, jpg_bytes)
                    return uri
        except Exception as e:
            print(f"Cartoon AI bg notice ({safe_key}): {e}")
            time.sleep(1.5)

    bg_cache[safe_key] = ""
    return ""


def map_speaker_voice(speaker_voice: str) -> tuple[list[str], str, str]:
    sv = (speaker_voice or "narrator").strip().lower()
    if sv == "old_male":
        return (["Fenrir", "Orus"], "bn-BD-PradeepNeural", "-12Hz")
    if sv == "adult_male":
        return (["Charon", "Fenrir"], "bn-BD-PradeepNeural", "-4Hz")
    if sv == "young_male":
        return (["Puck", "Fenrir"], "bn-BD-PradeepNeural", "+8Hz")
    if sv == "child":
        return (["Leda", "Puck"], "bn-BD-NabanitaNeural", "+14Hz")
    if sv in ("female", "old_female"):
        return (["Kore", "Aoede"], "bn-BD-NabanitaNeural", "-4Hz")
    if sv == "young_female":
        return (["Leda", "Aoede"], "bn-BD-NabanitaNeural", "+8Hz")
    return (["Aoede"], "bn-BD-NabanitaNeural", "+4Hz")


async def try_gemini_live_named_voice(
    text: str,
    voice_name: str,
    api_key: str,
    tmp_wav: Path,
    out_mp3: Path
) -> bool:
    for api_ver in ("v1beta", "v1alpha"):
        try:
            client = genai.Client(api_key=api_key, http_options={"api_version": api_ver})
            config = types.LiveConnectConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name=voice_name
                        )
                    )
                ),
                system_instruction=types.Content(
                    parts=[
                        types.Part(
                            text=(
                                "You are a Bangladeshi Bengali cartoon voice actor. "
                                "Read ONLY the exact Bengali line sent by the user clearly, naturally, and expressively. "
                                "Do NOT add any extra words, greetings, or commentary."
                            )
                        )
                    ]
                )
            )

            async def _run() -> bytearray:
                pcm_buf = bytearray()
                async with client.aio.live.connect(
                    model="gemini-2.5-flash-native-audio-preview-12-2025",
                    config=config
                ) as session:
                    prompt_txt = f"নিচের বাংলা ডায়লগটি হুবহু অভিনয় করে পড়ে শোনাও:\n{text}"
                    if hasattr(session, "send_client_content"):
                        await session.send_client_content(
                            turns=[types.Content(role="user", parts=[types.Part(text=prompt_txt)])],
                            turn_complete=True
                        )
                    else:
                        await session.send(input=prompt_txt, end_of_turn=True)

                    async for msg in session.receive():
                        sc = getattr(msg, "server_content", None)
                        if not sc:
                            continue
                        mt = getattr(sc, "model_turn", None)
                        if mt and getattr(mt, "parts", None):
                            for part in mt.parts:
                                ind = getattr(part, "inline_data", None)
                                if ind and getattr(ind, "data", None):
                                    d = ind.data
                                    if isinstance(d, str):
                                        d = base64.b64decode(d)
                                    pcm_buf.extend(d)
                        if getattr(sc, "turn_complete", False):
                            break
                return pcm_buf

            pcm = await asyncio.wait_for(_run(), timeout=35.0)
            if len(pcm) > 3500:
                pcm_to_mp3(bytes(pcm), 24000, tmp_wav, out_mp3)
                return True
        except Exception as e:
            print(f"Voice ({api_ver}/{voice_name}) notice: {e}")
    return False


async def build_cartoon_voice_async(
    text: str,
    speaker_voice: str,
    api_key: str,
    idx: int,
    out_mp3: Path
) -> None:
    tmp_wav = WORK_DIR / f"c_audio_{idx}.wav"
    gemini_voices, edge_voice, edge_pitch = map_speaker_voice(speaker_voice)

    for v_name in gemini_voices:
        if await try_gemini_live_named_voice(text, v_name, api_key, tmp_wav, out_mp3):
            print(f"Cartoon scene {idx + 1} voice: Gemini Live ({v_name})")
            return

    try:
        comm = edge_tts.Communicate(text, voice=edge_voice, rate="+4%", pitch=edge_pitch)
        await comm.save(str(out_mp3))
        if out_mp3.exists() and out_mp3.stat().st_size > 1500:
            print(f"Cartoon scene {idx + 1} voice: Edge ({edge_voice} {edge_pitch})")
            return
    except Exception as e:
        print(f"edge-tts notice: {e}")

    print(f"Cartoon scene {idx + 1} voice: gTTS fallback")
    gTTS(text=text, lang="bn").save(str(out_mp3))


def compute_mouth_frames(audio_mp3: Path, total_dur: float, fps: int = 18) -> list[str]:
    sync_wav = WORK_DIR / f"sync_{audio_mp3.stem}.wav"
    run_cmd([
        "ffmpeg", "-y", "-i", str(audio_mp3),
        "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
        str(sync_wav)
    ])

    with wave.open(str(sync_wav), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())

    samples = array.array("h")
    samples.frombytes(raw)
    total_frames = max(10, int(round(total_dur * fps)))
    sp_per_frame = max(1, int(sr / fps))

    mouth_seq: list[str] = []
    for f_idx in range(total_frames):
        s0 = f_idx * sp_per_frame
        s1 = min(len(samples), s0 + sp_per_frame)
        if s0 >= len(samples):
            mouth_seq.append("closed")
            continue
        chunk = samples[s0:s1]
        sq_sum = 0.0
        for v in chunk:
            sq_sum += v * v
        rms = math.sqrt(sq_sum / max(1, len(chunk)))
        if rms < 420:
            mouth_seq.append("closed")
        elif rms < 1350:
            mouth_seq.append("small")
        elif rms < 3100:
            mouth_seq.append("open")
        else:
            mouth_seq.append("wide")
    return mouth_seq


def render_cartoon_scene_clip(
    page,
    scene_payload: dict,
    audio_mp3: Path,
    total_dur: float,
    fps: int,
    out_mp4: Path
) -> bytes | None:
    total_frames = max(10, int(round(total_dur * fps)))
    preview_frame_idx = min(total_frames - 1, max(1, int(0.55 * fps)))
    captured_preview: bytes | None = None

    page.evaluate("(data) => window.initScene(data)", scene_payload)

    cmd = [
        "ffmpeg", "-y",
        "-f", "image2pipe",
        "-vcodec", "mjpeg",
        "-framerate", str(fps),
        "-i", "pipe:0",
        "-i", str(audio_mp3),
        "-filter_complex", "[1:a]apad=pad_dur=0.35,aresample=44100[aout]",
        "-map", "0:v:0",
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "21",
        "-r", "24",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ac", "2",
        "-ar", "44100",
        str(out_mp4)
    ]

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE
    )
    assert proc.stdin is not None
    assert proc.stderr is not None
    try:
        for f_idx in range(total_frames):
            sec = f_idx / fps
            page.evaluate(f"window.seekTime({sec:.4f})")
            jpg = page.screenshot(type="jpeg", quality=87)
            if f_idx == preview_frame_idx:
                captured_preview = jpg
            proc.stdin.write(jpg)
        proc.stdin.flush()
        proc.stdin.close()
    except Exception as exc:
        proc.kill()
        err_out = proc.stderr.read().decode("utf-8", errors="ignore")
        proc.wait()
        raise RuntimeError(f"FFmpeg cartoon pipe write failed: {exc}\n{err_out}")

    stderr_data = proc.stderr.read()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg cartoon pipe failed:\n{stderr_data.decode('utf-8', errors='ignore')}")
    return captured_preview


def normalize_speaker_label(name: str) -> str:
    clean = (name or "").strip()
    if clean.lower() in ("narrator", "ন্যারেটর", "ন্যারেটরঃ"):
        return "কথক"
    return clean


def run_cartoon_pipeline(raw_input: str, api_key: str, is_custom_script: bool) -> None:
    print("Running 2D Cartoon Animation Studio (40 Chars + FX Pack + Auto Outfit/BG)...")
    channel_name = (os.environ.get("CHANNEL_NAME") or "Maya Story BD").strip()
    is_part_1, part_num = detect_part_mode(raw_input)

    publish_live_preview(18, "script", "✍️ গল্প ও কার্টুন ডায়লগ লেখা হচ্ছে...")
    script = generate_cartoon_script(raw_input, api_key, is_custom_script, part_num)
    scenes = list(script["scenes"])

    if not any(s.get("mode") == "outro" for s in scenes):
        if is_part_1:
            scenes.append({
                "mode": "outro",
                "bg_type": "city",
                "weather": "night",
                "effect": "stars",
                "camera_focus": "center",
                "speaker_name": channel_name,
                "speaker_role": "পর্ব ১ সমাপ্ত",
                "speaker_voice": "narrator",
                "dialogue": "এই গল্পের পরের পর্ব ২ দেখতে চ্যানেলটি সাবস্ক্রাইব করে সাথেই থাকুন!",
                "outro_title": "চলবে... পর্ব ২ আসছে!",
                "outro_sub": "পরের পর্ব সবার আগে পেতে সাবস্ক্রাইব করুন",
                "outro_btn": "🔔 SUBSCRIBE FOR PART 2",
                "characters": [{"id": "narrator", "position": "center", "emotion": "happy", "pose": "waving", "motion": "bounce", "is_speaker": True}]
            })
        else:
            scenes.append({
                "mode": "outro",
                "bg_type": "village_house",
                "weather": "morning",
                "effect": "confetti,sunbeams",
                "camera_focus": "center",
                "speaker_name": channel_name,
                "speaker_role": "ধন্যবাদ",
                "speaker_voice": "narrator",
                "dialogue": "গল্পটি ভালো লাগলে অবশ্যই একটি লাইক দিন এবং সাবস্ক্রাইব করুন!",
                "outro_title": "ধন্যবাদ!",
                "outro_sub": "নতুন কার্টুন গল্প পেতে লাইক ও সাবস্ক্রাইব করুন",
                "outro_btn": "👍 LIKE & SUBSCRIBE",
                "characters": [{"id": "narrator", "position": "center", "emotion": "happy", "pose": "waving", "motion": "bounce", "is_speaker": True}]
            })

    total_scenes = len(scenes)
    fps = 18
    mood = script.get("mood", "emotional")
    seo_meta = {
        "title": script.get("seo_title") or script.get("title") or "বাংলা ২ডি কার্টুন গল্প",
        "description": script.get("seo_description") or "",
        "hashtags": script.get("seo_hashtags") or "#BanglaCartoon #AnimationBD"
    }
    (OUTPUT_DIR / "video_meta.json").write_text(
        json.dumps(seo_meta, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"SEO Title: {seo_meta['title']} | Tags: {seo_meta['hashtags']}")

    bg_cache: dict[str, str] = {}
    prepared = []

    for idx, sc in enumerate(scenes):
        dialogue = (sc.get("dialogue") or "").strip() or "..."
        speaker_voice = sc.get("speaker_voice") or "narrator"
        prep_pct = 24 + int(((idx + 1) / total_scenes) * 24)
        publish_live_preview(
            prep_pct,
            "assets",
            f"🎨 দৃশ্য {idx + 1}/{total_scenes}-এর ব্যাকগ্রাউন্ড ও ভয়েস তৈরি হচ্ছে...",
            dialogue=dialogue
        )
        print(f"Preparing cartoon scene {idx + 1}/{total_scenes} ({speaker_voice})...")

        bg_uri = ""
        if sc.get("mode") not in ("ledger", "outro"):
            bg_uri = get_cartoon_bg_data_uri(
                sc.get("bg_key", f"loc_{idx}"),
                sc.get("bg_prompt", "2D cartoon village scenery"),
                bg_cache,
                seed_base=500 + idx * 17
            )

        audio_mp3 = WORK_DIR / f"c_audio_{idx}.mp3"
        asyncio.run(build_cartoon_voice_async(dialogue, speaker_voice, api_key, idx, audio_mp3))
        audio_dur = get_media_duration(audio_mp3)
        total_dur = audio_dur + 0.35
        mouth_frames = compute_mouth_frames(audio_mp3, total_dur, fps=fps)

        raw_chars = sc.get("characters") or []
        norm_chars = []
        for c_i, c in enumerate(raw_chars[:2]):
            cid = str(c.get("id") or "boy").strip().lower()
            if cid not in CARTOON_CHAR_IDS:
                cid = "boy"
            pos = c.get("position") or ("center" if len(raw_chars) == 1 else ("left" if c_i == 0 else "right"))

            raw_scale = c.get("scale")
            clean_scale = None
            if isinstance(raw_scale, (int, float)) and 0.65 <= float(raw_scale) <= 1.25:
                clean_scale = float(raw_scale)

            raw_glasses = c.get("glasses")
            clean_glasses = raw_glasses if isinstance(raw_glasses, bool) else None

            raw_acc = c.get("accessories")
            clean_acc = None
            if isinstance(raw_acc, list):
                cleaned_list = [str(a).strip() for a in raw_acc if str(a).strip()]
                if cleaned_list:
                    clean_acc = cleaned_list

            norm_chars.append({
                "id": cid,
                "position": pos,
                "emotion": c.get("emotion", "neutral"),
                "pose": c.get("pose", "idle"),
                "motion": c.get("motion", "walk"),
                "prop": c.get("prop", "none"),
                "customEmoji": str(c.get("custom_emoji") or "").strip()[:4],
                "outfit": str(c.get("outfit") or "").strip(),
                "bottomType": str(c.get("bottom_type") or "").strip(),
                "accessories": clean_acc,
                "shirtColor": str(c.get("shirt_color") or "").strip(),
                "pantsColor": str(c.get("pants_color") or "").strip(),
                "skin": str(c.get("skin") or "").strip(),
                "hairColor": str(c.get("hair_color") or "").strip(),
                "hairStyle": str(c.get("hair_style") or "").strip(),
                "facialHair": str(c.get("facial_hair") or "").strip(),
                "headwear": str(c.get("headwear") or "").strip(),
                "glasses": clean_glasses,
                "scale": clean_scale,
                "isSpeaker": bool(c.get("is_speaker", False))
            })

        payload = {
            "mode": sc.get("mode", "dialogue"),
            "channelName": channel_name,
            "bgImageUri": bg_uri,
            "bgType": sc.get("bg_type", "village_house"),
            "weather": sc.get("weather", "none"),
            "effect": sc.get("effect", "none"),
            "cameraFocus": str(sc.get("camera_focus") or "none").strip().lower(),
            "speakerName": normalize_speaker_label(sc.get("speaker_name", "")),
            "speakerRole": sc.get("speaker_role", ""),
            "popupText": sc.get("popup_text", ""),
            "popupStyle": sc.get("popup_style", ""),
            "subtitle": dialogue,
            "characters": norm_chars,
            "ledgerTitle": sc.get("ledger_title", "হিসাব"),
            "ledgerRows": sc.get("ledger_rows", []),
            "outroTitle": sc.get("outro_title", "ধন্যবাদ!"),
            "outroSub": sc.get("outro_sub", "গল্পটি ভালো লাগলে লাইক ও সাবস্ক্রাইব করুন"),
            "outroBtn": sc.get("outro_btn", "👍 LIKE & SUBSCRIBE"),
            "duration": total_dur,
            "fps": fps,
            "mouthFrames": mouth_frames,
            "overallProgressPct": round(((idx + 1) / total_scenes) * 100.0, 1)
        }
        prepared.append((payload, audio_mp3, total_dur, dialogue))

    clip_paths = []
    stage_html = CARTOON_STAGE_PATH.read_text(encoding="utf-8")
    chars_js = CARTOON_CHARS_PATH.read_text(encoding="utf-8")
    fx_js = CARTOON_FX_PATH.read_text(encoding="utf-8") if CARTOON_FX_PATH.exists() else ""

    full_stage_html = (
        stage_html
        .replace('<script src="cartoon_characters.js"></script>', "")
        .replace("<!-- INLINE_CHARACTERS_JS -->", f"<script>\n{chars_js}\n</script>")
        .replace('<script src="cartoon_fx_pack.js"></script>', "")
        .replace("<!-- INLINE_FX_JS -->", f"<script>\n{fx_js}\n</script>" if fx_js else "")
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.set_content(full_stage_html, wait_until="load")

        for idx, (payload, audio_mp3, total_dur, dialogue) in enumerate(prepared):
            print(f"Rendering cartoon animation scene {idx + 1}/{total_scenes}...")
            clip_mp4 = WORK_DIR / f"c_clip_{idx}.mp4"
            preview_jpg = render_cartoon_scene_clip(page, payload, audio_mp3, total_dur, fps, clip_mp4)
            clip_paths.append(clip_mp4)

            render_pct = 50 + int(((idx + 1) / total_scenes) * 42)
            publish_live_preview(
                render_pct,
                "rendering",
                f"🎬 কার্টুন দৃশ্য {idx + 1}/{total_scenes} জোড়া লেগেছে!",
                dialogue=dialogue,
                thumb_b64=encode_live_thumbnail_b64(preview_jpg)
            )

        browser.close()

    publish_live_preview(95, "stitching", "🧩 সব দৃশ্য একসাথে জোড়া লাগানো হচ্ছে...")
    concat_file = WORK_DIR / "concat.txt"
    concat_file.write_text(
        "\n".join(f"file '{p.resolve()}'" for p in clip_paths),
        encoding="utf-8"
    )
    final_mp4 = OUTPUT_DIR / "maya_short_video.mp4"
    run_cmd([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(final_mp4)
    ])

    mix_background_music(final_mp4, mood)
    publish_live_preview(100, "done", "✅ কার্টুন ভিডিও তৈরি সম্পন্ন!", seo=seo_meta)
    print(f"SUCCESS! 2D Cartoon video ready at: {final_mp4}")


# ============================================================
# PART 2: NEWS / TECH / REAL WEB PHOTO / MOVIE SHORTS ENGINE
# ============================================================

def generate_news_script(topic: str, api_key: str, media_mode: str) -> dict:
    prompt = f"""You are Maya (মায়া), a super-smart Bengali Shorts Video Director.
Create a gripping, cohesive Bengali video script strictly focused on this exact topic:
TOPIC: {topic}
MEDIA MODE: {media_mode}

Return STRICT JSON ONLY (no markdown outside JSON):
{{
  "content_type": "tutorial",
  "category_badge": "টেক আপডেট",
  "movie_title_en": "",
  "seo_title": "ভাইরাল বাংলা টাইটেল",
  "seo_hashtags": "#BanglaShorts #TechBD #MayaAI",
  "scenes": [
    {{
      "step_label": "মূল তথ্য • ১/৫",
      "headline": "সংক্ষিপ্ত আকর্ষণীয় শিরোনাম (৩-৫ শব্দ)",
      "card_detail": "১ লাইনের সহজ ব্যাখ্যা",
      "stat_number": "ধাপ ১",
      "stat_label": "সহজ নিয়ম",
      "narration": "স্বাভাবিক কথ্য বাংলায় ১-২টি স্পষ্ট বাক্য যা পড়ে শোনানো হবে। সংখ্যাগুলো কথায় লিখুন।",
      "visual_type": "web_photo",
      "image_query": "specific concrete English search query for real photo (4-7 words)",
      "ai_image_prompt": "photorealistic editorial scene description in English if needed, NO text"
    }}
  ]
}}

Rules:
1. 5 or 6 scenes (up to 8 if topic says বিস্তারিত or লম্বা).
2. 'visual_type': "web_photo" for real things (YouTube, tech, apps, products, cars, space, news), "wiki_entity" ONLY for specific famous people/monuments, "ai_scene" for abstract/dramatic scenes.
3. If topic is a movie/series, put exact English title in 'movie_title_en' and set 'category_badge' to "মুভি রিভিউ".
4. 'narration' MUST be clear Bangladeshi Bengali, 12-20 words per scene, numbers spelled in words."""

    data = call_gemini_json(prompt, api_key)
    scenes = data.get("scenes", [])
    if not scenes:
        raise ValueError("No scenes returned by Gemini.")
    data["scenes"] = scenes[:8]
    return data


def validate_and_fit_image(src_path: Path, dst_path: Path) -> bool:
    try:
        with Image.open(src_path) as im:
            rgb = im.convert("RGB")
            if rgb.width < 320 or rgb.height < 220:
                return False
            fitted = ImageOps.fit(rgb, (1200, 810), Image.Resampling.LANCZOS)
            fitted.save(dst_path, "JPEG", quality=92)
            return True
    except Exception:
        return False


def is_clean_image_url(url: str, used_urls: set[str]) -> bool:
    if not url or not url.startswith("http") or url in used_urls:
        return False
    low = url.lower()
    if any(dom in low for dom in WATERMARK_DOMAINS):
        return False
    if any(bad in low for bad in (".svg", ".gif", "favicon", "sprite", "1x1", "pixel.")):
        return False
    return True


def try_playwright_image_capture(img_url: str, tmp_path: Path, dst_path: Path) -> bool:
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=["--no-sandbox"])
            page = browser.new_page(viewport={"width": 1280, "height": 860})
            page.goto(img_url, wait_until="load", timeout=15000)
            img_el = page.locator("img").first
            if img_el.count() > 0:
                img_el.screenshot(path=str(tmp_path))
            else:
                page.screenshot(path=str(tmp_path))
            browser.close()
        return validate_and_fit_image(tmp_path, dst_path)
    except Exception:
        return False


def download_web_candidate(img_url: str, referer: str, tmp_path: Path, dst_path: Path) -> bool:
    try:
        r = requests.get(img_url, headers={**WEB_HEADERS, "Referer": referer}, timeout=18)
        ctype = (r.headers.get("Content-Type") or "").lower()
        if r.ok and len(r.content) > 8000 and ("image" in ctype or not ctype):
            tmp_path.write_bytes(r.content)
            if validate_and_fit_image(tmp_path, dst_path):
                return True
        elif r.status_code in (401, 403, 406):
            return try_playwright_image_capture(img_url, tmp_path, dst_path)
    except Exception:
        pass
    return False


def try_bing_web_image(query: str, tmp_path: Path, dst_path: Path, used_urls: set[str]) -> str | None:
    try:
        r = requests.get(
            "https://www.bing.com/images/search",
            params={"q": query, "form": "HDRSC2", "first": "1", "qft": "+filterui:photo-photo"},
            headers=WEB_HEADERS,
            timeout=15
        )
        if not r.ok:
            return None
        urls = re.findall(r'"murl"\s*:\s*"(https?://[^"]+)"', html.unescape(r.text))
        for img_url in urls[:15]:
            if not is_clean_image_url(img_url, used_urls):
                continue
            if download_web_candidate(img_url, "https://www.bing.com/", tmp_path, dst_path):
                used_urls.add(img_url)
                return "Web Search"
    except Exception as e:
        print(f"Bing search notice ({query}): {e}")
    return None


def try_ddg_web_image(query: str, tmp_path: Path, dst_path: Path, used_urls: set[str]) -> str | None:
    try:
        sess = requests.Session()
        sess.headers.update(WEB_HEADERS)
        init = sess.get("https://duckduckgo.com/", params={"q": query}, timeout=15)
        m = re.search(r"vqd=([\d-]+)", init.text) or re.search(r"vqd=['\"]([^'\"]+)['\"]", init.text)
        if not m:
            return None
        res = sess.get(
            "https://duckduckgo.com/i.js",
            params={"l": "us-en", "o": "json", "q": query, "vqd": m.group(1), "f": ",,,", "p": "1"},
            headers={"Referer": "https://duckduckgo.com/"},
            timeout=15
        )
        if not res.ok:
            return None
        for item in res.json().get("results", [])[:15]:
            img_url = item.get("image", "")
            if not is_clean_image_url(img_url, used_urls):
                continue
            if download_web_candidate(img_url, "https://duckduckgo.com/", tmp_path, dst_path):
                used_urls.add(img_url)
                return "Web Search"
    except Exception as e:
        print(f"DDG search notice ({query}): {e}")
    return None


def get_custom_uploaded_clips() -> list[Path]:
    if not CUSTOM_CLIPS_DIR.exists():
        return []
    exts = {".mp4", ".mov", ".webm", ".mkv"}
    return [p for p in sorted(CUSTOM_CLIPS_DIR.iterdir()) if p.is_file() and p.suffix.lower() in exts]


def try_pexels_video(query: str, idx: int, dst_mp4: Path) -> str | None:
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        return None
    try:
        r = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": pexels_key, **HEADERS},
            params={"query": query, "per_page": 5},
            timeout=15
        )
        videos = r.json().get("videos", [])
        if not videos:
            return None
        files = videos[idx % len(videos)].get("video_files", [])
        mp4_files = [f for f in files if f.get("file_type") == "video/mp4" and f.get("link")]
        if not mp4_files:
            return None
        mp4_files.sort(key=lambda f: abs((f.get("width") or 1280) - 960))
        v_resp = requests.get(mp4_files[0]["link"], headers=HEADERS, timeout=45)
        if v_resp.ok and len(v_resp.content) > 20000:
            dst_mp4.write_bytes(v_resp.content)
            return "Pexels Video"
    except Exception:
        pass
    return None


def try_tmdb_movie_photos(movie_title: str, idx: int, tmp_path: Path, dst_path: Path) -> str | None:
    tmdb_key = os.environ.get("TMDB_API_KEY", "").strip()
    if not tmdb_key or not movie_title.strip():
        return None
    try:
        sr = requests.get(
            "https://api.themoviedb.org/3/search/movie",
            params={"api_key": tmdb_key, "query": movie_title.strip()},
            timeout=15
        )
        results = sr.json().get("results", [])
        if not results:
            return None
        ir = requests.get(
            f"https://api.themoviedb.org/3/movie/{results[0]['id']}/images",
            params={"api_key": tmdb_key},
            timeout=15
        )
        pool = (ir.json().get("backdrops") or []) + (ir.json().get("posters") or [])
        if not pool:
            return None
        file_path = pool[idx % len(pool)].get("file_path")
        if not file_path:
            return None
        img_resp = requests.get(f"https://image.tmdb.org/t/p/w1280{file_path}", headers=HEADERS, timeout=20)
        if img_resp.ok:
            tmp_path.write_bytes(img_resp.content)
            if validate_and_fit_image(tmp_path, dst_path):
                return "TMDB Movie"
    except Exception:
        pass
    return None


def try_wikipedia_exact_entity(query: str, tmp_path: Path, dst_path: Path, used_urls: set[str]) -> str | None:
    bad_words = ("map", "logo", "icon", "flag", "diagram", ".svg", "coat_of_arms")
    try:
        r = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "generator": "search",
                "gsrsearch": query,
                "gsrlimit": "3",
                "prop": "pageimages",
                "pithumbsize": "1280",
                "format": "json"
            },
            headers=HEADERS,
            timeout=15
        )
        for page in r.json().get("query", {}).get("pages", {}).values():
            thumb = page.get("thumbnail", {}).get("source")
            if not thumb or thumb in used_urls or any(w in thumb.lower() for w in bad_words):
                continue
            img_resp = requests.get(thumb, headers=HEADERS, timeout=20)
            if img_resp.ok:
                tmp_path.write_bytes(img_resp.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    used_urls.add(thumb)
                    return "Wikipedia"
    except Exception:
        pass
    return None


def try_ai_news_image(prompt: str, seed: int, tmp_path: Path, dst_path: Path) -> str | None:
    clean_prompt = re.sub(r"\s+", " ", prompt).strip()[:360]
    for m_param in ("&model=flux", ""):
        try:
            ai_url = (
                f"https://image.pollinations.ai/prompt/{urllib.parse.quote(clean_prompt, safe='')}"
                f"?width=1200&height=810&nologo=true{m_param}&seed={seed}"
            )
            r = requests.get(ai_url, headers=WEB_HEADERS, timeout=45)
            if r.ok and len(r.content) > 12000:
                tmp_path.write_bytes(r.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    return "AI ছবি"
        except Exception:
            time.sleep(1.5)
    return None


def render_studio_placeholder(dst_path: Path) -> str:
    img = Image.new("RGB", (1200, 810), (7, 26, 36))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1200, 60):
        draw.line([(x, 0), (x, 810)], fill=(12, 46, 62), width=2)
    for y in range(0, 810, 60):
        draw.line([(0, y), (1200, y)], fill=(12, 46, 62), width=2)
    draw.ellipse([360, 165, 840, 645], outline=(34, 211, 238), width=4)
    img.save(dst_path, "JPEG", quality=90)
    return "Maya Studio"


def fetch_news_scene_media(
    scene: dict,
    idx: int,
    media_mode: str,
    movie_title_en: str,
    custom_clips: list[Path],
    used_urls: set[str]
) -> tuple[Path, str, str]:
    tmp_path = WORK_DIR / f"raw_{idx}.img"
    dst_photo = WORK_DIR / f"photo_{idx}.jpg"
    dst_video = WORK_DIR / f"vid_{idx}.mp4"
    query = (scene.get("image_query") or scene.get("headline") or "technology").strip()
    visual_type = (scene.get("visual_type") or "web_photo").strip().lower()
    ai_prompt = (scene.get("ai_image_prompt") or f"Photorealistic editorial photo of {query}").strip()

    if custom_clips and media_mode in ("custom", "movie", "auto", "video"):
        return custom_clips[idx % len(custom_clips)], "custom_video", "আপনার ক্লিপ"

    if media_mode in ("video", "auto"):
        src = try_pexels_video(query, idx, dst_video)
        if src:
            return dst_video, "stock_video", src

    if movie_title_en and media_mode in ("movie", "auto", "photo"):
        src = try_tmdb_movie_photos(movie_title_en, idx, tmp_path, dst_photo)
        if src:
            return dst_photo, "real_photo", src
        src = try_bing_web_image(f"{movie_title_en} movie scene", tmp_path, dst_photo, used_urls)
        if src:
            return dst_photo, "real_photo", src

    if visual_type == "ai_scene" and media_mode != "photo":
        src = try_ai_news_image(ai_prompt, 100 + idx * 19, tmp_path, dst_photo)
        if src:
            return dst_photo, "ai_photo", src

    src = try_bing_web_image(query, tmp_path, dst_photo, used_urls)
    if src:
        return dst_photo, "real_photo", src

    src = try_ddg_web_image(query, tmp_path, dst_photo, used_urls)
    if src:
        return dst_photo, "real_photo", src

    if visual_type == "wiki_entity":
        src = try_wikipedia_exact_entity(query, tmp_path, dst_photo, used_urls)
        if src:
            return dst_photo, "real_photo", src

    src = try_ai_news_image(ai_prompt, 300 + idx * 23, tmp_path, dst_photo)
    if src:
        return dst_photo, "ai_photo", src

    return dst_photo, "ai_photo", render_studio_placeholder(dst_photo)


def render_overlay_png(page, template_html: str, scene: dict, idx: int, total: int,
                       category_badge: str, badge_type: str, source_name: str, out_png: Path) -> None:
    progress_pct = round(((idx + 1) / total) * 100)
    if badge_type == "ai_photo":
        badge_text = "🎨 AI দৃশ্য"
        badge_color = "#fcd34d"
        badge_border = "rgba(251, 191, 36, 0.7)"
    elif badge_type == "custom_video":
        badge_text = "🎬 কাস্টম ক্লিপ"
        badge_color = "#67e8f9"
        badge_border = "rgba(34, 211, 238, 0.7)"
    elif badge_type == "stock_video":
        badge_text = "🎥 রিয়েল ভিডিও"
        badge_color = "#67e8f9"
        badge_border = "rgba(34, 211, 238, 0.7)"
    else:
        badge_text = "📷 আসল ছবি"
        badge_color = "#6ee7b7"
        badge_border = "rgba(16, 185, 129, 0.7)"

    filled = template_html
    replacements = {
        "{{CATEGORY_BADGE}}": html.escape(category_badge),
        "{{PHOTO_BADGE_TEXT}}": html.escape(badge_text),
        "{{PHOTO_BADGE_COLOR}}": badge_color,
        "{{PHOTO_BADGE_BORDER}}": badge_border,
        "{{PHOTO_SOURCE}}": html.escape(f"সূত্র: {source_name}"),
        "{{STEP_LABEL}}": html.escape(scene.get("step_label", f"দৃশ্য • {idx + 1}/{total}")),
        "{{HEADLINE}}": html.escape(scene.get("headline", "")),
        "{{CARD_DETAIL}}": html.escape(scene.get("card_detail", "")),
        "{{STAT_NUMBER}}": html.escape(scene.get("stat_number", "")),
        "{{STAT_LABEL}}": html.escape(scene.get("stat_label", "")),
        "{{NARRATION}}": html.escape(scene.get("narration", "")),
        "{{PROGRESS_PCT}}": str(progress_pct)
    }
    for k, v in replacements.items():
        filled = filled.replace(k, v)

    try:
        page.set_content(filled, wait_until="networkidle", timeout=15000)
    except Exception:
        page.set_content(filled, wait_until="load")
    page.screenshot(path=str(out_png), omit_background=True)


def render_news_scene_clip(media_path: Path, is_video_clip: bool, idx: int,
                           overlay_png: Path, audio_mp3: Path, out_mp4: Path) -> None:
    audio_dur = get_media_duration(audio_mp3)
    total_dur = audio_dur + 0.45
    frames = max(30, int(round(total_dur * 30)))

    if is_video_clip:
        clip_dur = get_media_duration(media_path)
        if clip_dur >= total_dur + 1.0:
            max_offset = max(0.0, clip_dur - total_dur - 0.2)
            start_sec = (idx * 4.5) % max_offset if max_offset > 0.5 else 0.0
            media_inputs = ["-ss", f"{start_sec:.2f}", "-i", str(media_path)]
        else:
            media_inputs = ["-stream_loop", "-1", "-i", str(media_path)]
        bg_filter = (
            "[0:v]scale=992:670:force_original_aspect_ratio=increase,"
            "crop=992:670,fps=30,setpts=PTS-STARTPTS,format=rgba[bg];"
        )
    else:
        media_inputs = ["-i", str(media_path)]
        bg_filter = (
            f"[0:v]scale=1984:1340:force_original_aspect_ratio=increase,crop=1984:1340,"
            f"zoompan=z='min(zoom+0.0009,1.16)':d={frames}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=992x670:fps=30,format=rgba[bg];"
        )

    filter_complex = (
        bg_filter
        + f"color=c=#030e14:s=1080x1920:r=30:d={total_dur:.3f}[base];"
        + "[base][bg]overlay=44:215:shortest=1[stage];"
        + "[stage][1:v]overlay=0:0:format=auto,format=yuv420p[vout];"
        + "[2:a]apad=pad_dur=0.45,aresample=44100[aout]"
    )

    run_cmd([
        "ffmpeg", "-y",
        *media_inputs,
        "-i", str(overlay_png),
        "-i", str(audio_mp3),
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-r", "30", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
        str(out_mp4)
    ])


def run_news_pipeline(topic: str, media_mode: str, api_key: str) -> None:
    publish_live_preview(20, "script", "✍️ স্ক্রিপ্ট ও তথ্য সাজানো হচ্ছে...")
    custom_clips = get_custom_uploaded_clips()
    script = generate_news_script(topic, api_key, media_mode)
    scenes = script["scenes"]
    category_badge = script.get("category_badge", "আজকের খবর")
    movie_title_en = script.get("movie_title_en", "")
    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")

    used_urls: set[str] = set()
    scene_assets = []
    for idx, sc in enumerate(scenes):
        print(f"Preparing news scene {idx + 1}/{len(scenes)}: {sc.get('headline')}")
        media_path, badge_type, src_name = fetch_news_scene_media(
            sc, idx, media_mode, movie_title_en, custom_clips, used_urls
        )
        is_video_clip = badge_type in ("custom_video", "stock_video")
        audio_path = WORK_DIR / f"audio_{idx}.mp3"
        narration = sc.get("narration", "")
        asyncio.run(build_cartoon_voice_async(narration, "narrator", api_key, idx, audio_path))
        thumb = encode_live_thumbnail_b64(media_path if not is_video_clip else None)
        publish_live_preview(
            25 + int(((idx + 1) / len(scenes)) * 35),
            "assets",
            f"📷 দৃশ্য {idx + 1}/{len(scenes)} ({src_name}) প্রস্তুত হয়েছে",
            dialogue=narration,
            thumb_b64=thumb
        )
        scene_assets.append((sc, media_path, is_video_clip, badge_type, src_name, audio_path))

    clip_paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        for idx, (sc, media_path, is_video_clip, badge_type, src_name, audio_path) in enumerate(scene_assets):
            overlay_png = WORK_DIR / f"overlay_{idx}.png"
            clip_mp4 = WORK_DIR / f"clip_{idx}.mp4"
            render_overlay_png(
                page, template_html, sc, idx, len(scene_assets),
                category_badge, badge_type, src_name, overlay_png
            )
            render_news_scene_clip(media_path, is_video_clip, idx, overlay_png, audio_path, clip_mp4)
            clip_paths.append(clip_mp4)
            publish_live_preview(
                62 + int(((idx + 1) / len(scene_assets)) * 30),
                "rendering",
                f"🎬 দৃশ্য {idx + 1}/{len(scene_assets)} ভিডিওতে যুক্ত হয়েছে",
                dialogue=sc.get("narration", "")
            )
        browser.close()

    publish_live_preview(95, "stitching", "🧩 ফাইনাল MP4 ভিডিও তৈরি হচ্ছে...")
    concat_file = WORK_DIR / "concat.txt"
    concat_file.write_text("\n".join(f"file '{p.resolve()}'" for p in clip_paths), encoding="utf-8")
    final_mp4 = OUTPUT_DIR / "maya_short_video.mp4"
    run_cmd([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c", "copy", "-movflags", "+faststart", str(final_mp4)
    ])
    mix_background_music(final_mp4, "news")
    publish_live_preview(100, "done", "✅ ভিডিও তৈরি সম্পন্ন! এখন ডাউনলোড হচ্ছে...")
    print(f"SUCCESS! News/Info video ready at: {final_mp4}")


def main() -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    script_text = os.environ.get("SCRIPT_TEXT", "").strip()
    topic = (os.environ.get("VIDEO_TOPIC") or os.environ.get("TOPIC") or "").strip()
    media_mode = (os.environ.get("MEDIA_MODE", "auto") or "auto").strip().lower()
    if media_mode not in ("auto", "photo", "video", "movie", "custom", "cartoon", "story"):
        media_mode = "auto"

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY সেট করা নেই! GitHub Secrets-এ যোগ করুন।")

    raw_input = script_text or topic or "আজকের সবচেয়ে অবাক করা বৈজ্ঞানিক ও প্রযুক্তির খবর"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    custom_script_mode = bool(script_text) or is_full_user_script(raw_input)
    use_cartoon = is_cartoon_request(raw_input, media_mode, script_text) and CARTOON_STAGE_PATH.exists()

    print(f"Mode: {media_mode} | Cartoon: {use_cartoon} | CustomScript: {custom_script_mode}")
    if use_cartoon:
        run_cartoon_pipeline(raw_input, api_key, custom_script_mode)
    else:
        run_news_pipeline(raw_input, media_mode, api_key)


if __name__ == "__main__":
    main()
