# AI Video Agent

A mobile-friendly, Codespaces-ready short-form video production studio.

## What it does
1. Builds a detailed prompt for Gemini based on your topic and video settings.
2. Lets you use the Gemini website in your browser and paste its JSON answer back into the app. **No Gemini API key is needed.**
3. Validates the script and scene list, then displays narration, image prompts, and 5-second Tencent Hunyuan prompts.
4. Lets you upload the generated scene clips (or still images).
5. Combines the scenes into a downloadable vertical MP4, with optional voiceover audio.

## Important automation boundary
The app does not sign in to, control, or automatically extract answers from Gemini. You copy the prompt from this app, paste it into Gemini yourself, then copy Gemini's JSON response back here. It also does not automatically generate video clips inside Tencent Hunyuan; generate those clips externally and upload them for assembly.

## Run in GitHub Codespaces
1. Open this repository.
2. Tap **Code → Codespaces → Create codespace on main**.
3. In the terminal run:
   ```bash
   pip install -r requirements.txt
   python -m streamlit run app.py --server.address 0.0.0.0
   ```
4. Open forwarded port **8501** in the browser.

## Workflow
1. Enter a video topic and choose duration/style/audience.
2. Tap **Create prompt for Gemini**.
3. Open [Gemini](https://gemini.google.com/), paste the prompt, and ask it to generate the result.
4. Copy Gemini's complete JSON answer and paste it into **Gemini JSON response**.
5. Tap **Import script and scene prompts**.
6. Generate each 5-second scene clip in Tencent Hunyuan.
7. Upload all clips in scene order, optionally add voiceover audio, and tap **Assemble finished MP4**.

## Notes
- Gemini website availability and usage limits depend on Google's current account, age, region, and plan requirements.
- This app does not require or store a Gemini API key.
- MP4 rendering runs in the Codespace using CPU.
- Uploaded files are temporary to the running app unless you download the output.
