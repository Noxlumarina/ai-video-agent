# AI Video Agent

A mobile-friendly, Codespaces-ready short-form video production studio.

## What it does
1. Uses Gemini to generate an original script and structured scene plan.
2. Creates one 5-second scene prompt per scene.
3. Targets vertical 9:16 videos (1080 × 1920).
4. Lets you upload scene clips made with Tencent Hunyuan (or still images).
5. Combines scenes into a downloadable MP4, with optional voiceover audio.

## Automation boundary
This version automates scripting, prompt preparation, and MP4 assembly. It does **not** automatically generate video clips inside Tencent Hunyuan; that requires an official video-generation API and credentials. Generate clips in Hunyuan, upload them here, and let the app assemble them.

## Run in GitHub Codespaces
1. Open this repository.
2. Tap **Code → Codespaces → Create codespace on main**.
3. In the terminal run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py --server.address 0.0.0.0
   ```
4. Open forwarded port **8501** in the browser.

## Gemini API key
The app asks for your Gemini API key when generating a script. Get one from Google AI Studio. The key is entered at runtime and is not saved in this repository. Never commit API keys or passwords.

## Build an MP4
- Generate a package.
- Generate each scene using its Hunyuan video prompt (5 seconds each).
- Upload all clips in the correct scene order.
- Optionally upload voiceover audio.
- Tap **Assemble finished MP4**.

The app normalizes scenes to 1080×1920 at 30 fps, trims each to 5 seconds, joins them, and optionally adds the voiceover.

## Notes
- Free-tier quotas depend on Google's current AI Studio availability and account limits.
- MP4 rendering runs in the Codespace using CPU.
- Uploaded files are temporary to the running app unless you download the output.
