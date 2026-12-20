import asyncio
import base64
import html
import json
import os
import re
import subprocess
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
TEMPLATE_PATH = Path("templates/card_template.html")

HEADERS = {
    "User-Agent": "MayaVideoStudio/1.0 (https://github.com; educational-bot)"
}


def run_cmd(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{proc.stderr}")
    return proc.stdout.strip()


def get_audio_duration(audio_path: Path) -> float:
    out = run_cmd([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(audio_path)
    ])
    return max(2.5, float(out))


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


def generate_script(topic: str, api_key: str) -> dict:
    client = genai.Client(api_key=api_key)
    prompt = f"""You are a viral Bengali Reels & Shorts producer named Maya (মায়া).
Create a gripping, factual 5-scene Bengali short video script (total ~45-55 seconds) about:
TOPIC: {topic}

Return STRICT JSON ONLY in this exact schema (no markdown commentary outside JSON):
{{
  "category_badge": "আজকের খবর",
  "scenes": [
    {{
      "step_label": "মূল তথ্য • ১/৫",
      "headline": "সংক্ষিপ্ত আকর্ষণীয় শিরোনাম (৩-৫ শব্দ)",
      "card_detail": "১ লাইনের সহজ ব্যাখ্যা",
      "stat_number": "৬৩টি",
      "stat_label": "ছোট লেবেল",
      "narration": "স্বাভাবিক কথ্য বাংলায় ১-২টি ছোট বাক্য যা পড়ে শোনানো হবে। সংখ্যাগুলো কথায় লিখুন যেমন তেষট্টিটি বা আড়াই হাজার।",
      "image_query": "specific English search query for real photo",
      "ai_image_prompt": "photorealistic editorial scene description in English if no real photo exists"
    }}
  ]
}}

Rules:
1. Exactly 5 scenes.
2. 'category_badge' should be 2 words in Bengali (like আজকের খবর, অজানা রহস্য, বা মহাকাশ তথ্য).
3. 'stat_number' MUST use short Bengali digits/symbols (e.g. ৬৩টি, ২৫০০+, ৯০%, ১ম, ১০০) — NEVER write words like একশ or নব্বই in stat_number.
4. 'narration' MUST be clear, natural Bangladeshi Bengali, 12-20 words per scene, with numbers written in Bengali words for smooth voiceover.
5. 'image_query' MUST be concrete English nouns so Wikimedia/Wikipedia finds real photos!
6. 'headline' MUST be punchy and short (max 6 words)."""

    candidates = [
        "gemini-3.5-flash-lite",
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash"
    ]
    last_err = None
    raw_text = ""

    for model in candidates:
        try:
            resp = client.models.generate_content(model=model, contents=prompt)
            raw_text = resp.text or ""
            if raw_text:
                break
        except Exception as err:
            last_err = err
            msg = str(err)
            if "404" not in msg and "NOT_FOUND" not in msg and "no longer available" not in msg:
                raise

    if not raw_text:
        raise RuntimeError(f"Gemini script generation failed: {last_err}")

    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match:
        raise ValueError(f"Invalid JSON from Gemini:\n{raw_text}")

    data = json.loads(match.group(0))
    scenes = data.get("scenes", [])
    if not scenes:
        raise ValueError("No scenes returned by Gemini.")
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


def try_wikimedia_photo(query: str, tmp_path: Path, dst_path: Path) -> str | None:
    bad_words = ("map", "logo", "icon", "flag", "diagram", ".svg", "coat_of_arms")

    try:
        url = "https://commons.wikimedia.org/w/api.php"
        params = {
            "action": "query",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": query,
            "gsrlimit": "6",
            "prop": "imageinfo",
            "iiprop": "url|mime|size",
            "iiurlwidth": "1280",
            "format": "json"
        }
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        pages = r.json().get("query", {}).get("pages", {})
        for page in pages.values():
            title = page.get("title", "").lower()
            if any(w in title for w in bad_words):
                continue
            infos = page.get("imageinfo", [])
            if not infos:
                continue
            info = infos[0]
            mime = info.get("mime", "")
            if mime not in ("image/jpeg", "image/png", "image/webp"):
                continue
            img_url = info.get("thumburl") or info.get("url")
            if not img_url:
                continue
            img_resp = requests.get(img_url, headers=HEADERS, timeout=20)
            if img_resp.ok:
                tmp_path.write_bytes(img_resp.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    return "Wikimedia"
    except Exception as e:
        print(f"Wikimedia search error ({query}): {e}")

    try:
        url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": "5",
            "prop": "pageimages",
            "pithumbsize": "1280",
            "format": "json"
        }
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        pages = r.json().get("query", {}).get("pages", {})
        for page in pages.values():
            thumb = page.get("thumbnail", {}).get("source")
            if not thumb or any(w in thumb.lower() for w in bad_words):
                continue
            img_resp = requests.get(thumb, headers=HEADERS, timeout=20)
            if img_resp.ok:
                tmp_path.write_bytes(img_resp.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    return "Wikipedia"
    except Exception as e:
        print(f"Wikipedia image error ({query}): {e}")

    return None


def try_pexels_photo(query: str, tmp_path: Path, dst_path: Path) -> str | None:
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        return None
    try:
        r = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": pexels_key, **HEADERS},
            params={"query": query, "per_page": 4, "orientation": "landscape"},
            timeout=15
        )
        photos = r.json().get("photos", [])
        for p in photos:
            img_url = p.get("src", {}).get("large2x") or p.get("src", {}).get("large")
            if not img_url:
                continue
            img_resp = requests.get(img_url, headers=HEADERS, timeout=20)
            if img_resp.ok:
                tmp_path.write_bytes(img_resp.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    return "Pexels"
    except Exception as e:
        print(f"Pexels search error: {e}")
    return None


def generate_ai_fallback_image(prompt: str, seed: int, tmp_path: Path, dst_path: Path) -> str:
    try:
        encoded = urllib.parse.quote(prompt, safe="")
        ai_url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width=1200&height=810&nologo=true&seed={seed}"
        )
        r = requests.get(ai_url, headers=HEADERS, timeout=45)
        if r.ok and len(r.content) > 5000:
            tmp_path.write_bytes(r.content)
            if validate_and_fit_image(tmp_path, dst_path):
                return "AI ছবি"
    except Exception as e:
        print(f"AI image generation fallback notice: {e}")

    img = Image.new("RGB", (1200, 810), (7, 26, 36))
    draw = ImageDraw.Draw(img)
    for x in range(0, 1200, 60):
        draw.line([(x, 0), (x, 810)], fill=(12, 46, 62), width=2)
    for y in range(0, 810, 60):
        draw.line([(0, y), (1200, y)], fill=(12, 46, 62), width=2)
    draw.ellipse([360, 165, 840, 645], outline=(34, 211, 238), width=4)
    img.save(dst_path, "JPEG", quality=90)
    return "Maya Studio"


def fetch_scene_photo(scene: dict, idx: int) -> tuple[Path, bool, str]:
    tmp_path = WORK_DIR / f"raw_{idx}.img"
    dst_path = WORK_DIR / f"photo_{idx}.jpg"
    query = scene.get("image_query", "") or scene.get("headline", "technology")

    src = try_wikimedia_photo(query, tmp_path, dst_path)
    if src:
        return dst_path, False, src

    src = try_pexels_photo(query, tmp_path, dst_path)
    if src:
        return dst_path, False, src

    ai_prompt = scene.get("ai_image_prompt") or f"Photorealistic editorial photo of {query}"
    src = generate_ai_fallback_image(ai_prompt, 100 + idx * 17, tmp_path, dst_path)
    return dst_path, True, src


def try_gemini_tts_voice(text: str, api_key: str, tmp_wav: Path, out_mp3: Path) -> bool:
    try:
        client = genai.Client(api_key=api_key)
        resp = client.models.generate_content(
            model="gemini-2.5-flash-preview-tts",
            contents=f"Read this Bengali narration naturally and clearly:\n{text}",
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name="Aoede"
                        )
                    )
                )
            )
        )
        for cand in (resp.candidates or []):
            for part in (cand.content.parts or []):
                ind = getattr(part, "inline_data", None)
                if ind and getattr(ind, "data", None):
                    pcm = ind.data
                    if isinstance(pcm, str):
                        pcm = base64.b64decode(pcm)
                    mime = getattr(ind, "mime_type", "") or ""
                    rate_m = re.search(r"rate=(\d+)", mime)
                    rate = int(rate_m.group(1)) if rate_m else 24000
                    if len(pcm) > 4000:
                        pcm_to_mp3(pcm, rate, tmp_wav, out_mp3)
                        return True
    except Exception as e:
        print(f"Gemini TTS unavailable ({e}), trying Gemini Live Aoede...")
    return False


async def try_gemini_live_aoede(text: str, api_key: str, tmp_wav: Path, out_mp3: Path) -> bool:
    try:
        client = genai.Client(api_key=api_key)
        config = types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name="Aoede"
                    )
                )
            ),
            system_instruction=types.Content(
                parts=[
                    types.Part(
                        text=(
                            "You are Maya (মায়া), a warm, natural Bangladeshi Bengali news narrator. "
                            "Read ONLY the exact Bengali text provided by the user word-for-word, clearly and expressively. "
                            "Do NOT add any greeting, intro, or extra words."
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
                prompt_txt = f"নিচের বাংলা বাক্যটি হুবহু পড়ে শোনাও (অতিরিক্ত কোনো কথা যোগ করবে না):\n{text}"
                if hasattr(session, "send_client_content"):
                    await session.send_client_content(
                        turns=types.Content(
                            role="user",
                            parts=[types.Part(text=prompt_txt)]
                        ),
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
        if len(pcm) > 4000:
            pcm_to_mp3(bytes(pcm), 24000, tmp_wav, out_mp3)
            return True
    except Exception as e:
        print(f"Gemini Live Aoede fallback notice: {e}")
    return False


async def build_voiceover_async(text: str, api_key: str, idx: int, out_mp3: Path) -> None:
    tmp_wav = WORK_DIR / f"audio_{idx}.wav"

    # ১. মায়ার আসল Gemini Aoede ভয়েস (TTS মডেল)
    if try_gemini_tts_voice(text, api_key, tmp_wav, out_mp3):
        print(f"Scene {idx + 1} voice: Gemini TTS (Aoede)")
        return

    # ২. মায়ার আসল Gemini Live Aoede ভয়েস (অ্যাপের হুবহু একই ভয়েস!)
    if await try_gemini_live_aoede(text, api_key, tmp_wav, out_mp3):
        print(f"Scene {idx + 1} voice: Gemini Live (Maya Aoede)")
        return

    # ৩. ব্যাকআপ: Microsoft Edge Nabanita Neural
    try:
        comm = edge_tts.Communicate(text, voice="bn-BD-NabanitaNeural", rate="+5%")
        await comm.save(str(out_mp3))
        if out_mp3.exists() and out_mp3.stat().st_size > 1500:
            print(f"Scene {idx + 1} voice: Edge Nabanita")
            return
    except Exception as e:
        print(f"edge-tts notice: {e}")

    # ৪. শেষ সেফটি ব্যাকআপ: gTTS
    print(f"Scene {idx + 1} voice: gTTS safety fallback")
    tts = gTTS(text=text, lang="bn")
    tts.save(str(out_mp3))


def render_overlay_png(page, template_html: str, scene: dict, idx: int, total: int,
                       category_badge: str, is_ai: bool, source_name: str, out_png: Path) -> None:
    progress_pct = round(((idx + 1) / total) * 100)
    if is_ai:
        badge_text = "⚠️ সতর্কতা: প্রতীকী ছবি (AI)"
        badge_color = "#fcd34d"
        badge_border = "rgba(251, 191, 36, 0.7)"
    else:
        badge_text = "📷 আসল ফটো"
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


def render_scene_clip(photo_path: Path, overlay_png: Path, audio_mp3: Path, out_mp4: Path) -> None:
    audio_dur = get_audio_duration(audio_mp3)
    total_dur = audio_dur + 0.45
    frames = max(30, int(round(total_dur * 30)))

    filter_complex = (
        f"[0:v]scale=1984:1340,"
        f"zoompan=z='min(zoom+0.0009,1.16)':d={frames}:"
        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=992x670:fps=30,format=rgba[bg];"
        f"color=c=#030e14:s=1080x1920:r=30:d={total_dur:.3f}[base];"
        f"[base][bg]overlay=44:215:shortest=1[stage];"
        f"[stage][1:v]overlay=0:0:format=auto,format=yuv420p[vout];"
        f"[2:a]apad=pad_dur=0.45,aresample=44100[aout]"
    )

    run_cmd([
        "ffmpeg", "-y",
        "-i", str(photo_path),
        "-i", str(overlay_png),
        "-i", str(audio_mp3),
        "-filter_complex", filter_complex,
        "-map", "[vout]",
        "-map", "[aout]",
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-r", "30",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ac", "2",
        "-ar", "44100",
        str(out_mp4)
    ])


def main() -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    topic = os.environ.get("VIDEO_TOPIC", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY সেট করা নেই! GitHub Secrets-এ যোগ করুন।")
    if not topic:
        topic = "আজকের সবচেয়ে অবাক করা বৈজ্ঞানিক ও প্রযুক্তির খবর"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Generating script for topic: {topic}")
    script = generate_script(topic, api_key)
    scenes = script["scenes"]
    category_badge = script.get("category_badge", "আজকের খবর")
    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")

    scene_assets = []
    for idx, sc in enumerate(scenes):
        print(f"Preparing scene {idx + 1}/{len(scenes)}: {sc.get('headline')}")
        photo_path, is_ai, src_name = fetch_scene_photo(sc, idx)
        audio_path = WORK_DIR / f"audio_{idx}.mp3"
        asyncio.run(build_voiceover_async(sc.get("narration", ""), api_key, idx, audio_path))
        scene_assets.append((sc, photo_path, is_ai, src_name, audio_path))

    clip_paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1080, "height": 1920})

        for idx, (sc, photo_path, is_ai, src_name, audio_path) in enumerate(scene_assets):
            overlay_png = WORK_DIR / f"overlay_{idx}.png"
            clip_mp4 = WORK_DIR / f"clip_{idx}.mp4"
            render_overlay_png(
                page, template_html, sc, idx, len(scene_assets),
                category_badge, is_ai, src_name, overlay_png
            )
            render_scene_clip(photo_path, overlay_png, audio_path, clip_mp4)
            clip_paths.append(clip_mp4)

        browser.close()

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
    print(f"SUCCESS! Final video ready at: {final_mp4}")


if __name__ == "__main__":
    main()
