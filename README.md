# VideoBugFixer

Pair a screen recording with source code to get a timestamped bug report, a proposed fix and a GitHub issue draft.

<!-- Demo GIF placeholder. Save demo.gif beside this README and uncomment the next line. -->
<!-- ![VideoBugFixer analyzing a stuck modal](demo.gif) -->

## Run locally

Use Python 3.12 and an OpenAI API project with GPT-6.3 Astra access and billing enabled. From the extracted project directory, create a virtual environment.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
```

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
cp .env.example .env
```

Set `OPENAI_API_KEY=your_key_here` in `.env` using an [API key](https://platform.openai.com/api-keys). Keep this file out of version control. An existing environment variable takes precedence. Restart after changes.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). Keep the hidden `.streamlit` directory for the dark theme.

## Record the demo

1. Open `demo_bug/index.html` directly in a browser. Start a recording with the pointer visible.
2. Click **Project settings**. Press and hold **Close** briefly so the button visibly shrinks. Release, pause and repeat. The dialog stays open. Press Escape to reset.
3. Upload the recording and that same HTML file. Click **Analyze Video & Generate Patch**.
4. Copy the suggested fix or issue using the code block buttons, or download the entire Markdown report. Review and test changes locally.

For the demo, the handler references `modal.close` without calling it. After changing it to `modal.close()`, refresh and verify that Close dismisses the dialog.

## Inputs and troubleshooting

- Use MP4 or WebM up to 30 seconds, 50 MB and 4K. For playback or frame errors, export H.264 MP4. Audio is optional.
- Paste a snippet or add unique UTF-8 .py, .dart, .html or .js files. Both inputs are combined. Limit uploads to 400 KB total and all source to 100,000 characters.
- Missing key disables analysis. Check project access for 403/404 and billing or rate limits for 429. A retry may incur another charge.
- The model samples video. Times can be approximate. If the cause is unclear, record a slower reproduction and include the event handler. The app checks section and fence formatting. It never executes or applies generated code.

## Data flow

The Streamlit server previews inputs locally. On analysis, the OpenAI SDK uploads the original video including any audio, then sends its file ID and source to the [Responses API with hosted video reads](https://developers.openai.com/api/docs/guides/tools-video-understanding). The app requests `store=False`, attempts immediate file deletion and sets a one-hour file expiry as backup. Remove secrets and private information before uploading. Run locally with trusted files.
