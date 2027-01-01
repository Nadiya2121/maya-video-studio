import asyncio
import base64
import html
import json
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
TEMPLATE_PATH = Path("templates/card_template.html")

HEADERS = {
    "User-Agent": "MayaVideoStudio/2.5 (https://github.com; educational-bot)"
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
    return max(2.0, float(out))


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


def generate_script(topic: str, api_key: str, media_mode: str) -> dict:
    client = genai.Client(api_key=api_key)
    prompt = f"""You are Maya (মায়া), a super-smart Bengali Shorts & Storytelling Video Director.
Create a gripping, cohesive Bengali video script strictly focused on this exact topic:
TOPIC: {topic}
MEDIA MODE: {media_mode}

First decide the best 'content_type':
- "story": fictional, emotional, moral, village/family/life story, or multi-part tale
- "tutorial": how-to, YouTube/app/tech tips, step-by-step guide
- "news": real news, facts, science, history, current affairs
- "movie": movie review, trailer breakdown, or actor/film topic

Also decide scene count smartly:
- Use 5 or 6 scenes for quick tips/news/facts (~50s).
- Use 8 to 10 scenes if the topic is a rich story, detailed guide, or asks for a long video / Part 1 / Part 2 (লম্বা গল্প, পার্ট ১, পর্ব ২).

Return STRICT JSON ONLY (no markdown outside JSON):
{{
  "content_type": "story",
  "category_badge": "হৃদয়ছোঁয়া গল্প",
  "movie_title_en": "",
  "scenes": [
    {{
      "step_label": "দৃশ্য • ১/৬",
      "headline": "সংক্ষিপ্ত আকর্ষণীয় শিরোনাম (৩-৫ শব্দ)",
      "card_detail": "এই দৃশ্যের মূল ভাব বা সংক্ষিপ্ত ১ লাইন",
      "stat_number": "পর্ব ১",
      "stat_label": "শুরু",
      "narration": "স্বাভাবিক কথ্য বাংলায় ১-২টি স্পষ্ট বাক্য যা পড়ে শোনানো হবে। সংখ্যাগুলো কথায় লিখুন যেমন দশ, একশ, হাজার।",
      "visual_type": "ai_scene",
      "image_query": "specific concrete English search query for real photo (e.g. YouTube creator studio desk camera lighting)",
      "ai_image_prompt": "ultra-detailed photorealistic cinematic scene in English matching the exact narration (mention setting, Bangladeshi/South Asian look if local story, lighting, camera angle, NO text)"
    }}
  ]
}}

CRITICAL RULES:
1. Every single scene MUST strictly match the TOPIC and flow smoothly from scene 1 to the end.
2. 'visual_type' per scene MUST be chosen carefully:
   - Use "web_photo" when real-world photos exist (YouTube, smartphones, apps, cars, space, science, landmarks, real tech, news events, products).
   - Use "wiki_entity" ONLY for a specific famous historical person, country landmark, or monument.
   - Use "ai_scene" for emotional/fictional stories, village life, family bonding, historical dramatization, or scenes where web search gives unrelated stock photos.
   - If MEDIA MODE is "photo", prefer "web_photo" whenever real photos make sense.
3. For 'content_type' == "story":
   - Do NOT invent fake numbers/percentages in 'stat_number'. Use short 1-2 word Bengali mood/part labels like "পর্ব ১", "শৈশব", "স্মৃতি", "মোড়", "শেষ কথা".
4. For 'content_type' in ("news", "tutorial"):
   - 'stat_number' should be short Bengali digits/symbols or step numbers (e.g. "ধাপ ১", "২০২৬", "১০০%", "৫টি").
5. If topic is about a movie/series, put exact English title in 'movie_title_en' and set 'category_badge' to "মুভি আপডেট". Otherwise leave 'movie_title_en' empty and set 'category_badge' to 2 natural Bengali words.
6. 'image_query' MUST be specific English keywords (4-7 words) that actually match the scene — NEVER generic single words like "brother" or "village".
7. 'narration' MUST be natural Bangladeshi Bengali, 12-22 words per scene, numbers spelled in Bengali words."""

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

    data = json.loads(match.group(0))
    scenes = data.get("scenes", [])
    if not scenes:
        raise ValueError("No scenes returned by Gemini.")
    data["scenes"] = scenes[:10]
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
    if not url or not url.startswith("http"):
        return False
    if url in used_urls:
        return False
    low = url.lower()
    if any(dom in low for dom in WATERMARK_DOMAINS):
        return False
    if any(bad in low for bad in (".svg", ".gif", "favicon", "sprite", "1x1", "pixel.")):
        return False
    return True


def try_playwright_image_capture(img_url: str, tmp_path: Path, dst_path: Path) -> bool:
    """If a site blocks direct download (403), open the image in headless Chromium and screenshot it."""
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
    except Exception as e:
        print(f"Playwright image capture notice ({img_url[:60]}): {e}")
        return False


def download_web_candidate(
    img_url: str,
    referer: str,
    tmp_path: Path,
    dst_path: Path
) -> bool:
    try:
        headers = {**WEB_HEADERS, "Referer": referer}
        r = requests.get(img_url, headers=headers, timeout=18)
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


def try_bing_web_image(
    query: str,
    tmp_path: Path,
    dst_path: Path,
    used_urls: set[str]
) -> str | None:
    try:
        r = requests.get(
            "https://www.bing.com/images/search",
            params={"q": query, "form": "HDRSC2", "first": "1", "qft": "+filterui:photo-photo"},
            headers=WEB_HEADERS,
            timeout=15
        )
        if not r.ok:
            return None
        unescaped = html.unescape(r.text)
        urls = re.findall(r'"murl"\s*:\s*"(https?://[^"]+)"', unescaped)
        for img_url in urls[:15]:
            if not is_clean_image_url(img_url, used_urls):
                continue
            if download_web_candidate(img_url, "https://www.bing.com/", tmp_path, dst_path):
                used_urls.add(img_url)
                return "Web Search"
    except Exception as e:
        print(f"Bing image search notice ({query}): {e}")
    return None


def try_ddg_web_image(
    query: str,
    tmp_path: Path,
    dst_path: Path,
    used_urls: set[str]
) -> str | None:
    try:
        sess = requests.Session()
        sess.headers.update(WEB_HEADERS)
        init = sess.get("https://duckduckgo.com/", params={"q": query}, timeout=15)
        m = re.search(r"vqd=([\d-]+)", init.text) or re.search(r"vqd=['\"]([^'\"]+)['\"]", init.text)
        if not m:
            return None
        vqd = m.group(1)
        res = sess.get(
            "https://duckduckgo.com/i.js",
            params={"l": "us-en", "o": "json", "q": query, "vqd": vqd, "f": ",,,", "p": "1"},
            headers={"Referer": "https://duckduckgo.com/"},
            timeout=15
        )
        if not res.ok:
            return None
        items = res.json().get("results", [])
        for item in items[:15]:
            img_url = item.get("image", "")
            if not is_clean_image_url(img_url, used_urls):
                continue
            if download_web_candidate(img_url, "https://duckduckgo.com/", tmp_path, dst_path):
                used_urls.add(img_url)
                return "Web Search"
    except Exception as e:
        print(f"DuckDuckGo image search notice ({query}): {e}")
    return None


def get_custom_uploaded_clips() -> list[Path]:
    if not CUSTOM_CLIPS_DIR.exists():
        return []
    exts = {".mp4", ".mov", ".webm", ".mkv"}
    return [
        p for p in sorted(CUSTOM_CLIPS_DIR.iterdir())
        if p.is_file() and p.suffix.lower() in exts
    ]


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
        chosen = videos[idx % len(videos)]
        files = chosen.get("video_files", [])
        mp4_files = [
            f for f in files
            if f.get("file_type") == "video/mp4" and f.get("link")
        ]
        if not mp4_files:
            return None
        mp4_files.sort(key=lambda f: abs((f.get("width") or 1280) - 960))
        vid_url = mp4_files[0]["link"]
        v_resp = requests.get(vid_url, headers=HEADERS, timeout=45)
        if v_resp.ok and len(v_resp.content) > 20000:
            dst_mp4.write_bytes(v_resp.content)
            return "Pexels Video"
    except Exception as e:
        print(f"Pexels video error ({query}): {e}")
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
        movie_id = results[0]["id"]
        ir = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}/images",
            params={"api_key": tmdb_key},
            timeout=15
        )
        img_data = ir.json()
        pool = (img_data.get("backdrops") or []) + (img_data.get("posters") or [])
        if not pool:
            return None
        picked = pool[idx % len(pool)]
        file_path = picked.get("file_path")
        if not file_path:
            return None
        img_url = f"https://image.tmdb.org/t/p/w1280{file_path}"
        img_resp = requests.get(img_url, headers=HEADERS, timeout=20)
        if img_resp.ok:
            tmp_path.write_bytes(img_resp.content)
            if validate_and_fit_image(tmp_path, dst_path):
                return "TMDB Movie"
    except Exception as e:
        print(f"TMDB error ({movie_title}): {e}")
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
        pages = r.json().get("query", {}).get("pages", {})
        for page in pages.values():
            thumb = page.get("thumbnail", {}).get("source")
            if not thumb or thumb in used_urls or any(w in thumb.lower() for w in bad_words):
                continue
            img_resp = requests.get(thumb, headers=HEADERS, timeout=20)
            if img_resp.ok:
                tmp_path.write_bytes(img_resp.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    used_urls.add(thumb)
                    return "Wikipedia"
    except Exception as e:
        print(f"Wikipedia entity notice ({query}): {e}")
    return None


def try_pexels_photo(query: str, tmp_path: Path, dst_path: Path, used_urls: set[str]) -> str | None:
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not pexels_key:
        return None
    try:
        r = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": pexels_key, **HEADERS},
            params={"query": query, "per_page": 6, "orientation": "landscape"},
            timeout=15
        )
        photos = r.json().get("photos", [])
        for p in photos:
            img_url = p.get("src", {}).get("large2x") or p.get("src", {}).get("large")
            if not img_url or img_url in used_urls:
                continue
            img_resp = requests.get(img_url, headers=HEADERS, timeout=20)
            if img_resp.ok:
                tmp_path.write_bytes(img_resp.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    used_urls.add(img_url)
                    return "Pexels"
    except Exception as e:
        print(f"Pexels search error: {e}")
    return None


def try_ai_scene_image(prompt: str, seed: int, tmp_path: Path, dst_path: Path) -> str | None:
    clean_prompt = re.sub(r"\s+", " ", prompt).strip()[:360]
    urls = [
        (
            f"https://image.pollinations.ai/prompt/{urllib.parse.quote(clean_prompt, safe='')}"
            f"?width=1200&height=810&nologo=true&model=flux&seed={seed}"
        ),
        (
            f"https://image.pollinations.ai/prompt/{urllib.parse.quote(clean_prompt, safe='')}"
            f"?width=1200&height=810&nologo=true&seed={seed + 7}"
        )
    ]
    for ai_url in urls:
        try:
            r = requests.get(ai_url, headers=WEB_HEADERS, timeout=45)
            ctype = (r.headers.get("Content-Type") or "").lower()
            if r.ok and len(r.content) > 12000 and ("image" in ctype or not ctype):
                tmp_path.write_bytes(r.content)
                if validate_and_fit_image(tmp_path, dst_path):
                    return "AI ছবি"
        except Exception as e:
            print(f"AI image notice: {e}")
            time.sleep(2)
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


def fetch_scene_media(
    scene: dict,
    idx: int,
    media_mode: str,
    content_type: str,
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
        picked_clip = custom_clips[idx % len(custom_clips)]
        return picked_clip, "custom_video", "আপনার ক্লিপ"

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

    # গল্প/আবেগি দৃশ্য হলে আগে কাস্টম AI ইমেজ, ব্যর্থ হলে ওয়েব সার্চ
    if (content_type == "story" or visual_type == "ai_scene") and media_mode != "photo":
        src = try_ai_scene_image(ai_prompt, 100 + idx * 19, tmp_path, dst_photo)
        if src:
            return dst_photo, "ai_photo", src

    # বাস্তব জিনিস, ইউটিউব, টেক, খবর বা ওয়েব ফটো হলে আগে ফ্রি ওয়েব সার্চ (Bing -> DuckDuckGo)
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

    src = try_pexels_photo(query, tmp_path, dst_photo, used_urls)
    if src:
        return dst_photo, "real_photo", src

    src = try_ai_scene_image(ai_prompt, 300 + idx * 23, tmp_path, dst_photo)
    if src:
        return dst_photo, "ai_photo", src

    return dst_photo, "ai_photo", render_studio_placeholder(dst_photo)


def try_gemini_tts_voice(text: str, api_key: str, tmp_wav: Path, out_mp3: Path) -> bool:
    for api_ver in ("v1beta", "v1alpha"):
        try:
            client = genai.Client(api_key=api_key, http_options={"api_version": api_ver})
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
            print(f"Gemini TTS ({api_ver}) notice: {e}")
    return False


async def try_gemini_live_aoede(text: str, api_key: str, tmp_wav: Path, out_mp3: Path) -> bool:
    for api_ver in ("v1beta", "v1alpha"):
        try:
            client = genai.Client(api_key=api_key, http_options={"api_version": api_ver})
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
                                "You are Maya (মায়া), a warm, expressive Bangladeshi Bengali narrator. "
                                "Read ONLY the exact Bengali text sent by the user word-for-word, clearly and naturally. "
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
                    prompt_txt = f"নিচের বাংলা লাইনটি হুবহু পড়ে শোনাও (অতিরিক্ত কোনো কথা বলবে না):\n{text}"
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
            if len(pcm) > 4000:
                pcm_to_mp3(bytes(pcm), 24000, tmp_wav, out_mp3)
                print(f"Gemini Live Aoede succeeded ({api_ver})")
                return True
        except Exception as e:
            print(f"Gemini Live Aoede ({api_ver}) notice: {e}")
    return False


async def build_voiceover_async(text: str, api_key: str, idx: int, out_mp3: Path) -> None:
    tmp_wav = WORK_DIR / f"audio_{idx}.wav"

    if await try_gemini_live_aoede(text, api_key, tmp_wav, out_mp3):
        print(f"Scene {idx + 1} voice: Maya Gemini Live (Aoede)")
        return

    if try_gemini_tts_voice(text, api_key, tmp_wav, out_mp3):
        print(f"Scene {idx + 1} voice: Gemini TTS (Aoede)")
        return

    try:
        comm = edge_tts.Communicate(text, voice="bn-BD-NabanitaNeural", rate="+5%")
        await comm.save(str(out_mp3))
        if out_mp3.exists() and out_mp3.stat().st_size > 1500:
            print(f"Scene {idx + 1} voice: Edge Nabanita")
            return
    except Exception as e:
        print(f"edge-tts notice: {e}")

    print(f"Scene {idx + 1} voice: gTTS safety fallback")
    tts = gTTS(text=text, lang="bn")
    tts.save(str(out_mp3))


def render_overlay_png(page, template_html: str, scene: dict, idx: int, total: int,
                       category_badge: str, badge_type: str, source_name: str, out_png: Path) -> None:
    progress_pct = round(((idx + 1) / total) * 100)
    if badge_type == "ai_photo":
        badge_text = "🎨 AI দৃশ্য"
        badge_color = "#fcd34d"
        badge_border = "rgba(251, 191, 36, 0.7)"
    elif badge_type == "custom_video":
        badge_text = "🎬 কাস্টম/ট্রেইলার ক্লিপ"
        badge_color = "#67e8f9"
        badge_border = "rgba(34, 211, 238, 0.7)"
    elif badge_type == "stock_video":
        badge_text = "🎥 রিয়েল ভিডিও ক্লিপ"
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


def render_scene_clip(media_path: Path, is_video_clip: bool, idx: int,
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
    topic = (os.environ.get("VIDEO_TOPIC") or os.environ.get("TOPIC") or "").strip()
    media_mode = (os.environ.get("MEDIA_MODE", "auto") or "auto").strip().lower()
    if media_mode not in ("auto", "photo", "video", "movie", "custom"):
        media_mode = "auto"

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY সেট করা নেই! GitHub Secrets-এ যোগ করুন।")
    if not topic:
        topic = "আজকের সবচেয়ে অবাক করা বৈজ্ঞানিক ও প্রযুক্তির খবর"

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    custom_clips = get_custom_uploaded_clips()
    print(f"Topic: {topic} | Mode: {media_mode} | Custom clips: {len(custom_clips)}")

    script = generate_script(topic, api_key, media_mode)
    scenes = script["scenes"]
    content_type = (script.get("content_type") or "news").strip().lower()
    category_badge = script.get("category_badge", "আজকের খবর")
    movie_title_en = script.get("movie_title_en", "")
    template_html = TEMPLATE_PATH.read_text(encoding="utf-8")

    used_urls: set[str] = set()
    scene_assets = []
    for idx, sc in enumerate(scenes):
        print(f"Preparing scene {idx + 1}/{len(scenes)}: {sc.get('headline')}")
        media_path, badge_type, src_name = fetch_scene_media(
            sc, idx, media_mode, content_type, movie_title_en, custom_clips, used_urls
        )
        is_video_clip = badge_type in ("custom_video", "stock_video")
        audio_path = WORK_DIR / f"audio_{idx}.mp3"
        asyncio.run(build_voiceover_async(sc.get("narration", ""), api_key, idx, audio_path))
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
            render_scene_clip(media_path, is_video_clip, idx, overlay_png, audio_path, clip_mp4)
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
