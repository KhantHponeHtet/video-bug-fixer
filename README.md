# VideoBugFixer
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

Turn a short screen recording and the source code behind it into a timestamped UI bug report, a proposed patch, and a GitHub issue draft.

**[Read the sample report](demo_bug/report.md)** · [Inspect the buggy HTML](demo_bug/index.html) · [Run locally](#quick-start)

## 🎬 Demo

[▶ Watch VideoBugFixer in action](demo_bug/demo_showcase.mp4)

Try the built-in demo without an API key or API credits.
## What it does

VideoBugFixer is a Python and Streamlit app. The left panel shows your recording and source code. The right panel displays four sections.

| Section | What you get |
| --- | --- |
| Bug Timestamp & Visual Summary | When the interaction failed and what stayed on screen |
| Root Cause Analysis | The likely cause, with file and line references where the evidence supports them |
| Ready-to-Copy Patch / Diff | A unified diff, corrected code, or an explanation of what evidence is missing |
| GitHub Issue Draft | A title, reproduction steps, and expected and actual behavior |

Use the copy controls for the patch and issue draft, or select **Download Markdown** to save the complete report. The app never applies a patch or publishes an issue automatically.

## Quick start

Use Python 3.12 and Git. You can try the saved demo without an API key, billing, or a recording.

```bash
git clone https://github.com/KhantHponeHtet/video-bug-fixer.git
cd video-bug-fixer
```

If you downloaded a ZIP, extract it and open a terminal in the folder containing `app.py`. Run the commands below from that folder so Streamlit picks up the dark theme.

### 1. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS or Linux**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies and start the app

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501) or use the local URL printed by Streamlit. Press Ctrl+C in the terminal to stop the server.

### 3. Load the demo report

With `OPENAI_API_KEY` unset or empty, click **Load Demo Report** in the right panel. No uploads are required.

The app reads [demo_bug/report.md](demo_bug/report.md). If the file is missing or cannot be parsed, it uses a built-in copy. This is a saved analysis of the Orbit example. Uploading different files in demo mode only changes the preview. No OpenAI API request is made.

If the button is missing, check the [troubleshooting section](#troubleshooting).

## Live analysis

Live analysis requires an OpenAI API project with billing enabled and access to GPT-6.3 Astra. API usage may incur charges.

### Configure your key

Stop Streamlit. If you already have a `.env` file, edit it directly. Otherwise, copy [.env.example](.env.example) into the project root.

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS or Linux**

```bash
cp .env.example .env
```

Create an [OpenAI API key](https://platform.openai.com/api-keys). Open `.env` in a text editor and paste the key immediately after the equals sign.

```dotenv
OPENAI_API_KEY=
```

Keep the key private. Leave `.env.example` blank and make sure Git ignores `.env` before staging files. An existing shell variable takes precedence over the value in `.env`.

Restart the app after changing the key.

```bash
python -m streamlit run app.py
```

### Analyze a recording

1. Upload an MP4 or WebM clip. Include the action that triggers the bug and pause long enough to show the result.
2. Paste the relevant source code, upload files, or do both. Include the event handler and the UI component it controls.
3. Review the preview and remove any private data or credentials.
4. Click **Analyze Video & Generate Patch**.
5. Check the timestamps against the recording and review the proposed edit. Test the fix locally before committing it.
6. Copy the issue draft or click **Download Markdown**.

## Reproduce the Orbit demo

> Note: `demo_showcase.mp4` is a product walkthrough of VideoBugFixer itself, not a sample bug clip to upload. For live testing, record your own short clip against `demo_bug/index.html` (or use **Load Demo Report** for a zero-key preview).

Open [demo_bug/index.html](demo_bug/index.html) from your local project folder in a browser. No web server is needed.

1. Start recording with the pointer visible.
2. Click **Project settings**. The **Access is private** dialog appears.
3. Press and hold **Close** briefly, then release it. The button shrinks, but the dialog stays open.
4. Repeat once, pause, and stop recording. Press Escape to dismiss the dialog.
5. In live mode, upload the recording and the same HTML file to analyze the interaction.

<details>
<summary>See the intended fix</summary>

The click handler returns a reference to the dialog's close method. Adding parentheses invokes it.

```diff
-  document.querySelector("#close").onclick = () => modal.close;
+  document.querySelector("#close").onclick = () => modal.close();
```

After applying the change, reload the page. Open the dialog, click **Close**, and verify that the backdrop disappears and **Project settings** works again.

</details>

## Input limits

| Input | Limit |
| --- | --- |
| Recording | One MP4 or WebM, up to 30 seconds and 50 MiB |
| Video resolution | Up to 4,096 × 2,160 pixels by total pixel count |
| Uploaded source | UTF-8 `.py`, `.dart`, `.html`, or `.js` files with unique filenames |
| Total uploaded source | 400,000 bytes |
| Pasted and uploaded source combined | 100,000 characters |

For reliable browser playback, try H.264 MP4. Audio is optional. Short interactions can fall between sampled frames, so treat timestamps as estimates unless verified.

## How live analysis handles data

The Streamlit server validates the recording and reads the source files. When you start live analysis, the OpenAI SDK uploads the original recording, including any audio, through the Files API. The Responses API receives the file ID and source code. GPT-6.3 Astra uses [hosted video reads](https://developers.openai.com/api/docs/guides/tools-video-understanding) to inspect the recording.

The app sets `store=False` on the response request, attempts to delete the uploaded video after analysis, and requests a one-hour file expiration as a backup. The current report stays in Streamlit session state until the inputs change or the session ends.

Run locally with trusted files. Review recordings for visible notifications, account details, browser tabs, and private audio. Remove secrets from source code before uploading.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| **Load Demo Report** is missing | Stop Streamlit, leave the key blank in `.env`, and remove any shell value using the commands below. Restart the app. |
| **Analyze Video & Generate Patch** is disabled | Live mode needs a configured key, a valid recording, and nonempty source code. |
| The built-in demo appears instead of your edited report | Keep the four exact level-two headings from the sample in order and one fenced code block in the patch section. |
| Video is rejected or fails to play | Re-export as H.264 MP4, verify the duration and size, and keep the original file extension. |
| Authentication or access error | Verify your API key and project access to the model. Restart after editing `.env`. |
| Rate or usage limit reached | Check API billing and rate limits before retrying. A new request may incur charges. |

To clear the key for the current terminal session, use the command for your shell.

**Windows PowerShell**

```powershell
Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue
```

**macOS or Linux**

```bash
unset OPENAI_API_KEY
```

## Project files

| File | Purpose |
| --- | --- |
| [app.py](app.py) | Streamlit interface, session state, demo loading, and report export |
| [analyzer.py](analyzer.py) | Input validation, OpenAI requests, and Markdown parsing |
| [requirements.txt](requirements.txt) | Pinned Python dependencies |
| [.env.example](.env.example) | Empty API key template |
| [.streamlit/config.toml](.streamlit/config.toml) | Dark theme |
| [demo_bug/index.html](demo_bug/index.html) | Standalone example with a broken Close button |
| [demo_bug/report.md](demo_bug/report.md) | Saved report for demo mode |

## License

VideoBugFixer is licensed under the
[GNU General Public License v3.0](LICENSE) (GPL-3.0-only).

Third-party dependencies retain their respective licenses.
The demonstration video is excluded from the software license.
