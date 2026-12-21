import asyncio
import array
import base64
import json
import os
import re
import subprocess
import time
import wave
from pathlib import Path

import edge_tts
import gdown
import requests
from google import genai
from google.genai import types
from gtts import gTTS

OUTPUT_DIR = Path("output")
WORK_DIR = Path("workdir")


def run_cmd(cmd: list[str]) -> str:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{proc.stderr}")
    return proc.stdout.strip()


def get_duration(path: Path) -> float:
    out = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])
    return max(0.5, float(out))


def has_audio_stream(path: Path) -> bool:
    out = run_cmd([
        "ffprobe", "-v", "error",
        "-select_streams", "a",
        "-show_entries", "stream=index",
        "-of", "csv=p=0",
        str(path)
    ])
    return bool(out.strip())


def download_source_video(video_url: str, asset_id: str, dst_path: Path) -> None:
    gh_token = os.environ.get("GH_TOKEN", "").strip()
    gh_repo = os.environ.get("GITHUB_REPOSITORY", "").strip()

    # ১. যদি অ্যাপ থেকে সরাসরি GitHub Releases Inbox-এ আপলোড করা হয়ে থাকে
    if asset_id and gh_token and gh_repo:
        print(f"Downloading uploaded video asset {asset_id} from {gh_repo}...")
        api_url = f"https://api.github.com/repos/{gh_repo}/releases/assets/{asset_id}"
        with requests.get(
            api_url,
            headers={
                "Authorization": f"Bearer {gh_token}",
                "Accept": "application/octet-stream"
            },
            stream=True,
            timeout=180
        ) as r:
            r.raise_for_status()
            with open(dst_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
        return

    if not video_url:
        raise RuntimeError("ভিডিওর কোনো Google Drive লিংক বা ফাইল পাওয়া যায়নি!")

    # ২. Google Drive লিংক হলে gdown দিয়ে নামানো
    if "drive.google.com" in video_url or "docs.google.com" in video_url:
        print(f"Downloading Google Drive video: {video_url}")
        out = gdown.download(url=video_url, output=str(dst_path), quiet=False, fuzzy=True)
        if not out or not dst_path.exists() or dst_path.stat().st_size < 10000:
            raise RuntimeError(
                "Google Drive থেকে ভিডিও নামানো যায়নি! লিংকটি 'Anyone with the link' করা আছে কিনা দেখুন।"
            )
        return

    # ৩. সাধারণ ডাইরেক্ট MP4 লিংক
    print(f"Downloading direct video URL: {video_url}")
    with requests.get(video_url, stream=True, timeout=180) as r:
        r.raise_for_status()
        with open(dst_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)


def analyze_and_translate_audio(
    audio_mp3: Path,
    video_dur: float,
    target_lang: str,
    api_key: str
) -> list[dict]:
    client = genai.Client(api_key=api_key)
    print("Uploading extracted audio to Gemini for timestamped dubbing script...")
    uploaded = client.files.upload(file=str(audio_mp3))

    try:
        for _ in range(20):
            state_str = str(getattr(uploaded, "state", ""))
            if "PROCESSING" not in state_str:
                break
            time.sleep(2)
            uploaded = client.files.get(name=uploaded.name)

        lang_map = {
            "bn": "natural conversational Bangladeshi Bengali (বাংলা)",
            "hi": "natural conversational Hindi (हिन्दी)",
            "en": "natural conversational English"
        }
        target_desc = lang_map.get(target_lang, lang_map["bn"])

        prompt = f"""Listen carefully to this entire audio track (total duration: {video_dur:.1f} seconds).
Transcribe every spoken dialogue/narration segment with accurate timestamps and translate it into {target_desc}.

Return STRICT JSON ONLY:
{{
  "segments": [
    {{
      "start_sec": 0.8,
      "end_sec": 4.2,
      "gender": "female",
      "text": "স্বাভাবিক কথ্য ভাষায় অনুবাদ..."
    }}
  ]
}}

CRITICAL DUBBING RULES:
1. Keep every translated 'text' concise so it can be spoken comfortably within [start_sec, end_sec].
2. 'gender' MUST be either "female" or "male" matching the speaker's voice.
3. Timestamps MUST be strictly increasing, non-overlapping, and within 0.0 to {video_dur:.1f}.
4. If target language is Bengali or Hindi, write numbers in words (e.g. পাঁচ, দশ, একশ) so voiceover sounds 100% natural.
5. Ignore pure background music/silence without speech."""

        candidates = [
            "gemini-3.5-flash-lite",
            "gemini-2.5-flash-lite",
            "gemini-2.5-flash",
            "gemini-3-flash"
        ]
        raw_text = ""
        last_err = None

        for model in candidates:
            for attempt in range(2):
                try:
                    resp = client.models.generate_content(
                        model=model,
                        contents=[uploaded, prompt]
                    )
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
                        time.sleep(4)
                        continue
                    if is_transient or is_not_found:
                        break
                    raise
            if raw_text:
                break

        if not raw_text:
            raise RuntimeError(f"Gemini audio translation failed: {last_err}")

        match = re.search(r"\{[\s\S]*\}", raw_text)
        if not match:
            raise ValueError(f"Invalid JSON from Gemini:\n{raw_text}")

        data = json.loads(match.group(0))
        segments = data.get("segments", [])
        if not segments:
            raise RuntimeError("ভিডিওর অডিওতে কোনো কথা পাওয়া যায়নি।")

        # টাইমস্ট্যাম্প ক্লিন ও সাজানো
        cleaned = []
        for s in segments:
            st = max(0.0, float(s.get("start_sec", 0)))
            en = min(video_dur, float(s.get("end_sec", st + 2.0)))
            txt = str(s.get("text", "")).strip()
            gender = "male" if str(s.get("gender", "")).lower() == "male" else "female"
            if txt and en > st + 0.2:
                cleaned.append({
                    "start_sec": st,
                    "end_sec": en,
                    "gender": gender,
                    "text": txt
                })
        cleaned.sort(key=lambda x: x["start_sec"])
        return cleaned
    finally:
        try:
            client.files.delete(name=uploaded.name)
        except Exception:
            pass


def pcm_to_wav(pcm_bytes: bytes, sample_rate: int, out_wav: Path) -> None:
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)


async def synth_gemini_live_segment(
    text: str,
    voice_name: str,
    target_lang: str,
    api_key: str,
    out_wav: Path
) -> bool:
    lang_label = {"bn": "Bengali", "hi": "Hindi", "en": "English"}.get(target_lang, "Bengali")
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
                                f"You are a professional {lang_label} voice dubbing actor. "
                                f"Read ONLY the exact {lang_label} dialogue sent by the user clearly, naturally, and expressively. "
                                "Do NOT add any greeting or extra words."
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
                    prompt_txt = f"Read ONLY this line verbatim:\n{text}"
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
            if len(pcm) > 3000:
                pcm_to_wav(bytes(pcm), 24000, out_wav)
                return True
        except Exception as e:
            print(f"Dub voice ({api_ver}/{voice_name}) notice: {e}")
    return False


async def build_all_segment_voices(
    segments: list[dict],
    target_lang: str,
    api_key: str
) -> list[Path]:
    sem = asyncio.Semaphore(3)
    raw_paths: list[Path] = [WORK_DIR / f"dub_raw_{i}.wav" for i in range(len(segments))]

    async def process_one(idx: int, seg: dict) -> None:
        raw_wav = raw_paths[idx]
        gender = seg["gender"]
        text = seg["text"]
        gemini_voice = "Fenrir" if gender == "male" else "Aoede"

        async with sem:
            ok = await synth_gemini_live_segment(text, gemini_voice, target_lang, api_key, raw_wav)
            if ok:
                return

        # Edge TTS ব্যাকআপ
        edge_map = {
            ("bn", "female"): "bn-BD-NabanitaNeural",
            ("bn", "male"): "bn-BD-PradeepNeural",
            ("hi", "female"): "hi-IN-SwaraNeural",
            ("hi", "male"): "hi-IN-MadhurNeural",
            ("en", "female"): "en-US-JennyNeural",
            ("en", "male"): "en-US-GuyNeural"
        }
        tmp_mp3 = WORK_DIR / f"dub_tmp_{idx}.mp3"
        try:
            voice_id = edge_map.get((target_lang, gender), "bn-BD-NabanitaNeural")
            comm = edge_tts.Communicate(text, voice=voice_id, rate="+5%")
            await comm.save(str(tmp_mp3))
            if tmp_mp3.exists() and tmp_mp3.stat().st_size > 1000:
                run_cmd(["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "44100", "-ac", "1", str(raw_wav)])
                return
        except Exception:
            pass

        gtts_lang = target_lang if target_lang in ("bn", "hi", "en") else "bn"
        gTTS(text=text, lang=gtts_lang).save(str(tmp_mp3))
        run_cmd(["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "44100", "-ac", "1", str(raw_wav)])

    await asyncio.gather(*(process_one(i, s) for i, s in enumerate(segments)))
    return raw_paths


def build_mixed_dub_track(
    segments: list[dict],
    raw_wavs: list[Path],
    video_dur: float,
    out_dub_wav: Path
) -> None:
    sr = 44100
    total_samples = int(video_dur * sr) + sr
    mix_buf = array.array("h", [0]) * total_samples

    for i, seg in enumerate(segments):
        src_wav = raw_wavs[i]
        if not src_wav.exists():
            continue

        start_sec = seg["start_sec"]
        next_start = segments[i + 1]["start_sec"] if i + 1 < len(segments) else video_dur
        max_slot = max(0.8, min(next_start - start_sec - 0.08, (seg["end_sec"] - start_sec) + 1.2))

        dur = get_duration(src_wav)
        fit_wav = WORK_DIR / f"dub_fit_{i}.wav"

        if dur > max_slot and max_slot > 0.6:
            tempo = min(1.55, dur / max_slot)
            run_cmd([
                "ffmpeg", "-y", "-i", str(src_wav),
                "-af", f"atempo={tempo:.3f}",
                "-ar", str(sr), "-ac", "1", "-sample_fmt", "s16",
                str(fit_wav)
            ])
        else:
            run_cmd([
                "ffmpeg", "-y", "-i", str(src_wav),
                "-ar", str(sr), "-ac", "1", "-sample_fmt", "s16",
                str(fit_wav)
            ])

        with wave.open(str(fit_wav), "rb") as wf:
            frames = wf.readframes(wf.getnframes())
            seg_samples = array.array("h")
            seg_samples.frombytes(frames)

        offset = int(start_sec * sr)
        limit = min(len(seg_samples), total_samples - offset)
        for j in range(max(0, limit)):
            val = mix_buf[offset + j] + seg_samples[j]
            if val > 32767:
                val = 32767
            elif val < -32768:
                val = -32768
            mix_buf[offset + j] = val

    with wave.open(str(out_dub_wav), "wb") as out_wf:
        out_wf.setnchannels(1)
        out_wf.setsampwidth(2)
        out_wf.setframerate(sr)
        out_wf.writeframes(mix_buf.tobytes())


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    hh = ms // 3600000
    mm = (ms % 3600000) // 60000
    ss = (ms % 60000) // 1000
    rem = ms % 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{rem:03d}"


def write_srt_file(segments: list[dict], srt_path: Path) -> None:
    lines = []
    for i, s in enumerate(segments, 1):
        lines.append(str(i))
        lines.append(f"{fmt_srt_time(s['start_sec'])} --> {fmt_srt_time(s['end_sec'])}")
        lines.append(s["text"])
        lines.append("")
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    video_url = os.environ.get("VIDEO_URL", "").strip()
    asset_id = os.environ.get("RELEASE_ASSET_ID", "").strip()
    target_lang = os.environ.get("TARGET_LANG", "bn").strip().lower()
    add_subs = os.environ.get("ADD_SUBTITLES", "true").strip().lower() == "true"
    keep_bg = os.environ.get("KEEP_BG_AUDIO", "true").strip().lower() == "true"

    if not api_key:
        raise RuntimeError("GEMINI_API_KEY সেট করা নেই!")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    raw_video = WORK_DIR / "source_video.mp4"
    download_source_video(video_url, asset_id, raw_video)

    video_dur = get_duration(raw_video)
    print(f"Source video duration: {video_dur:.2f}s | Target language: {target_lang}")

    if not has_audio_stream(raw_video):
        raise RuntimeError("এই ভিডিওটিতে কোনো অডিও/সাউন্ড নেই!")

    extracted_mp3 = WORK_DIR / "extracted_audio.mp3"
    run_cmd([
        "ffmpeg", "-y", "-i", str(raw_video),
        "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k",
        str(extracted_mp3)
    ])

    segments = analyze_and_translate_audio(extracted_mp3, video_dur, target_lang, api_key)
    print(f"Translated {len(segments)} dialogue segments.")

    raw_wavs = asyncio.run(build_all_segment_voices(segments, target_lang, api_key))
    dub_wav = WORK_DIR / "dub_track.wav"
    build_mixed_dub_track(segments, raw_wavs, video_dur, dub_wav)

    final_mp4 = OUTPUT_DIR / "maya_short_video.mp4"

    if keep_bg:
        audio_filter = "[0:a]volume=0.18[bg];[1:a]volume=1.15[dub];[bg][dub]amix=inputs=2:duration=first:normalize=0,aresample=44100[aout]"
    else:
        audio_filter = "[1:a]volume=1.15,aresample=44100[aout]"

    if add_subs:
        srt_path = WORK_DIR / "dub_subs.srt"
        write_srt_file(segments, srt_path)
        srt_escaped = str(srt_path).replace("\\", "/").replace(":", "\\:")
        style = (
            "FontName=Noto Sans Bengali,FontSize=18,PrimaryColour=&H00FFFFFF,"
            "OutlineColour=&H00000000,BackColour=&H80000000,BorderStyle=3,Outline=1,MarginV=28"
        )
        run_cmd([
            "ffmpeg", "-y",
            "-i", str(raw_video),
            "-i", str(dub_wav),
            "-filter_complex", f"[0:v]subtitles={srt_escaped}:force_style='{style}'[vout];{audio_filter}",
            "-map", "[vout]",
            "-map", "[aout]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            str(final_mp4)
        ])
    else:
        run_cmd([
            "ffmpeg", "-y",
            "-i", str(raw_video),
            "-i", str(dub_wav),
            "-filter_complex", audio_filter,
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
            "-shortest", "-movflags", "+faststart",
            str(final_mp4)
        ])

    print(f"SUCCESS! Dubbed video ready at: {final_mp4}")


if __name__ == "__main__":
    main()
