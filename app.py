import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import streamlit as st

APP_DIR = Path(__file__).parent
OUTPUT_DIR = APP_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)
WORK_DIR = APP_DIR / ".work"
WORK_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="AI Video Agent", page_icon="🎬", layout="wide")
st.title("🎬 AI Video Agent")
st.caption("Use Gemini in your browser to write the package, then bring it here to prepare scenes and export an MP4.")

def clean_json(text):
    text = text.strip()
    text = re.sub(r"^\x60\x60\x60(?:json)?\s*", "", text)
    text = re.sub(r"\s*\x60\x60\x60$", "", text)
    return json.loads(text)

def make_prompt(topic, duration, style, audience):
    count = duration // 5
    return f"""
Create a production-ready short-form educational video package as VALID JSON ONLY.
Do not use Markdown fences or add explanations before or after the JSON.

Topic: {topic}
Target duration: {duration} seconds. Make exactly {count} scenes, each exactly 5 seconds.
Format: vertical 9:16, 1080x1920.
Visual style: {style}
Audience: {audience}

Return this exact schema:
{{
  "title": "short compelling title",
  "hook": "one-sentence opening hook",
  "voiceover": "complete narration, scaled to the target duration",
  "scenes": [
    {{
      "scene": 1,
      "start": "00:00",
      "end": "00:05",
      "narration": "the exact narration for this scene",
      "visual": "what viewers see",
      "image_prompt": "detailed vertical image-generation prompt, consistent visual style",
      "video_prompt": "5-second image-to-video motion prompt for Tencent Hunyuan"
    }}
  ],
  "description": "short platform description",
  "hashtags": ["#example"]
}}

Rules:
- Include exactly {count} scenes, each with a 5-second time range.
- Make the hook immediate and avoid filler.
- Narration must match the scene sequence and target duration.
- Be careful with factual claims; do not invent facts or statistics.
- No on-screen captions or sound effects in video prompts.
- Use original content; do not copy scripts or use copyrighted characters.
- Return valid JSON that can be parsed by Python.
"""

def validate_package(data, duration):
    if not isinstance(data, dict):
        raise ValueError("The pasted result must be a JSON object.")
    scenes = data.get("scenes")
    if not isinstance(scenes, list):
        raise ValueError("The JSON needs a scenes array.")
    expected = duration // 5
    if len(scenes) != expected:
        raise ValueError(f"This video needs {expected} scenes, but the pasted JSON has {len(scenes)}.")
    for i, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise ValueError(f"Scene {i} is not formatted as an object.")
        for field in ("narration", "visual", "image_prompt", "video_prompt"):
            if not scene.get(field):
                raise ValueError(f"Scene {i} is missing {field}.")
    return data

def ffmpeg_path():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        found = shutil.which("ffmpeg")
        if not found:
            raise RuntimeError("FFmpeg was not found. Install dependencies again.")
        return found

def run_cmd(args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout)[-3000:])

def build_video(scene_files, output_path, voice_path=None):
    ffmpeg = ffmpeg_path()
    temp = Path(tempfile.mkdtemp(dir=WORK_DIR))
    normalized = []
    try:
        for idx, source in enumerate(scene_files, 1):
            source = Path(source)
            target = temp / f"scene_{idx:03d}.mp4"
            vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
            if source.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                args = [ffmpeg, "-y", "-loop", "1", "-i", str(source), "-t", "5",
                        "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast",
                        "-pix_fmt", "yuv420p", str(target)]
            else:
                args = [ffmpeg, "-y", "-i", str(source), "-t", "5", "-vf", vf,
                        "-an", "-c:v", "libx264", "-preset", "veryfast",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
            run_cmd(args)
            normalized.append(target)
        concat_file = temp / "concat.txt"
        concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in normalized))
        silent = temp / "silent.mp4"
        run_cmd([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
                 "-c", "copy", str(silent)])
        if voice_path:
            run_cmd([ffmpeg, "-y", "-i", str(silent), "-i", str(voice_path),
                     "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                     "-shortest", "-movflags", "+faststart", str(output_path)])
        else:
            shutil.copy2(silent, output_path)
    finally:
        shutil.rmtree(temp, ignore_errors=True)

if "package" not in st.session_state:
    st.session_state.package = None
if "prompt" not in st.session_state:
    st.session_state.prompt = ""

with st.sidebar:
    st.header("Video settings")
    duration = st.select_slider("Video length", options=[30, 45, 60, 75, 90], value=75)
    style = st.selectbox("Visual style", ["Cinematic educational animation", "Clean 2D vector animation", "Documentary realism", "3D animated film"])
    audience = st.selectbox("Audience", ["General English-speaking audience", "Teen and young adult audience", "Curious science and history viewers"])
    st.caption(f"{duration // 5} scenes · 5 seconds each · 9:16 vertical")

st.header("1. Create your Gemini prompt")
topic = st.text_input("What should the video be about?", placeholder="Example: Why Roman concrete can last for thousands of years")
if st.button("✨ Create prompt for Gemini", type="primary", disabled=not topic.strip()):
    st.session_state.prompt = make_prompt(topic.strip(), duration, style, audience)

if st.session_state.prompt:
    st.markdown("Open [Gemini](https://gemini.google.com/), start a chat, and paste this prompt. Then copy Gemini's complete JSON answer.")
    st.code(st.session_state.prompt, language="text")

st.divider()
st.header("2. Paste Gemini's answer here")
st.caption("Paste the complete JSON response from Gemini. You do not need an API key.")
pasted = st.text_area("Gemini JSON response", height=240, placeholder='Paste the answer beginning with { and ending with }')
if st.button("📥 Import script and scene prompts", disabled=not pasted.strip()):
    try:
        parsed = clean_json(pasted)
        st.session_state.package = validate_package(parsed, duration)
        st.success("Package imported successfully.")
    except Exception as e:
        st.error(f"Could not import that response: {e}. Ask Gemini to return valid JSON only, then copy it again.")

data = st.session_state.package
if data:
    st.divider()
    st.subheader(data.get("title", "Your video"))
    st.markdown("**Hook**")
    st.write(data.get("hook", ""))
    st.markdown("**Voiceover script**")
    st.text_area("Copy-ready narration", data.get("voiceover", ""), height=180)
    st.markdown("**Scene-by-scene prompts**")
    for scene in data.get("scenes", []):
        with st.expander(f"Scene {scene.get('scene')} · {scene.get('start', '')}–{scene.get('end', '')}"):
            st.markdown("**Narration**")
            st.write(scene.get("narration", ""))
            st.markdown("**Visual**")
            st.write(scene.get("visual", ""))
            st.markdown("**Image prompt**")
            st.code(scene.get("image_prompt", ""), language="text")
            st.markdown("**Tencent Hunyuan video prompt (5 sec)**")
            st.code(scene.get("video_prompt", ""), language="text")
    st.markdown("**Description and hashtags**")
    st.write(data.get("description", ""))
    st.write(" ".join(data.get("hashtags", [])))
    package_bytes = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    st.download_button("⬇️ Download production package (JSON)", package_bytes, file_name="video_package.json", mime="application/json")

    st.divider()
    st.header("3. Build the MP4")
    st.write("Generate your 5-second clips in Tencent Hunyuan, then upload them here in scene order. You can also upload still images.")
    uploads = st.file_uploader("Upload scene clips/images in order", type=["mp4", "mov", "webm", "png", "jpg", "jpeg", "webp"], accept_multiple_files=True)
    voice = st.file_uploader("Optional voiceover audio", type=["mp3", "wav", "m4a", "aac"])
    if uploads:
        st.caption(f"{len(uploads)} files uploaded. Expected: {len(data.get('scenes', []))} scenes.")
    if st.button("🎞️ Assemble finished MP4", disabled=not uploads):
        expected = len(data.get("scenes", []))
        if len(uploads) != expected:
            st.error(f"This package needs {expected} scenes. You uploaded {len(uploads)}.")
        else:
            with st.spinner("Rendering your vertical MP4..."):
                try:
                    paths = []
                    for i, upload in enumerate(uploads, 1):
                        suffix = Path(upload.name).suffix.lower()
                        p = WORK_DIR / f"input_{i:03d}{suffix}"
                        p.write_bytes(upload.getbuffer())
                        paths.append(p)
                    voice_path = None
                    if voice:
                        voice_path = WORK_DIR / ("voiceover" + Path(voice.name).suffix.lower())
                        voice_path.write_bytes(voice.getbuffer())
                    out = OUTPUT_DIR / "final_video.mp4"
                    build_video(paths, out, voice_path)
                    st.success("MP4 exported.")
                    st.video(str(out))
                    st.download_button("⬇️ Download final MP4", out.read_bytes(), file_name="final_video.mp4", mime="video/mp4")
                except Exception as e:
                    st.error(f"Export failed: {e}")
else:
    st.info("Start by creating a Gemini prompt, paste Gemini's JSON answer, and import it. Then you can prepare scenes and assemble the MP4.")

st.divider()
st.caption("This version uses Gemini's website manually for script generation, so no API key is needed. It does not automatically control Gemini or Tencent Hunyuan. You generate the clips externally and upload them here for MP4 assembly.")
