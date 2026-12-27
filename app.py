"""VideoBugFixer • run with python -m streamlit run app.py."""
import hashlib
import json
import os
from pathlib import Path

import openai
import streamlit as st
from dotenv import load_dotenv

from analyzer import HEADINGS, LANG, analyze, inspect_video, parse_report, sources

# Optional local override. The built-in report works without a separate file.
DEMO_PATH = Path(__file__).resolve().parent / "demo_bug" / "report.md"
DEMO_REPORT = """## Bug Timestamp & Visual Summary

Orbit Project Settings · Brave · 11.95-second recording

- 00:05–00:06 — Project settings opens the “Access is private” dialog.
- 00:06.98–00:07.35 — Close shrinks and returns to its normal size. The dialog stays open.
- 00:08.64–00:09.43 — The button responds again without dismissing the dialog.
- 00:10–00:11.95 — The dialog and blurred backdrop remain visible through the end of the clip.

## Root Cause Analysis

In demo_bug/index.html line 36, the #close click handler returns the method reference modal.close without calling it. Calling modal.close() dismisses the dialog.

The button still shrinks because the CSS button:active rule on line 19 runs independently of the JavaScript handler.

## Ready-to-Copy Patch / Diff

```diff
--- a/demo_bug/index.html
+++ b/demo_bug/index.html
@@ -33,6 +33,6 @@
 <script>
   const modal = document.querySelector("dialog");
   document.querySelector("#open").onclick = () => modal.showModal();
-  document.querySelector("#close").onclick = () => modal.close;
+  document.querySelector("#close").onclick = () => modal.close();
 </script>
 </html>
```

## GitHub Issue Draft

[Bug] Close fails to dismiss the Project Settings dialog

Environment: Brave, Orbit demo
Severity: Medium

Steps to reproduce:
1. Open demo_bug/index.html in Brave.
2. Click Project settings.
3. Click Close and release the button.

Expected: The dialog closes, the blur disappears and the page becomes interactive again.

Actual: Close animates, but the dialog stays open and blocks the page.

Workaround: Press Escape.
Suggested fix: Call modal.close() in the click handler on line 36.
"""


def load_demo_report():
    report = DEMO_REPORT
    if DEMO_PATH.is_file():
        try:
            report = DEMO_PATH.read_text(encoding="utf-8-sig").strip()
            return report, parse_report(report)
        except (OSError, ValueError):
            st.warning("Could not read or parse demo_bug/report.md. Showing the built-in example.")
    return DEMO_REPORT, parse_report(DEMO_REPORT)


st.set_page_config(page_title="VideoBugFixer", page_icon=":material/bug_report:", layout="wide")
load_dotenv(Path(__file__).with_name(".env"))
key = os.getenv("OPENAI_API_KEY", "").strip()
if key == "your_key_here":
    key = ""
st.html("""
<style>
.block-container {max-width:1280px;padding:2.2rem 4%}
header[data-testid=stHeader] {background:transparent;height:1.6rem}
.brand {display:flex;align-items:center;gap:12px;margin-bottom:8px}
.brand b {font:700 26px system-ui;letter-spacing:-1px}
.brand span {color:#69e5bd}
.brand small {margin-left:auto;font:12px monospace;color:#b4c1d3}
.tag {color:#69e5bd;font:600 11px monospace;letter-spacing:1.6px}
h3 {letter-spacing:-.6px}
[data-testid=stFileUploaderDropzone] {border:1px dashed #45546a}
[data-testid=stBaseButton-primary] {color:#071913;font-weight:700}
[data-testid=stTextArea] textarea {font:13px/1.6 monospace}
[data-testid=stCode] button {opacity:1!important;visibility:visible!important}
video {max-height:330px;background:#05070a}
@media(max-width:600px){.brand small{display:none}}
</style>
<div class="brand">
<svg width="36" height="36" viewBox="0 0 36 36" fill="none">
<rect width="36" height="36" rx="10" fill="#69e5bd"/>
<path d="M11 10L19 18L11 26M20 25H27" stroke="#081816" stroke-width="3"/>
</svg><b>Video<span>Bug</span>Fixer</b><small>GPT-6.3 Astra &nbsp; / &nbsp; Native video</small></div>
""")
if not key:
    st.info("Demo mode · Load a saved report for free. For live analysis, set OPENAI_API_KEY in .env and restart Streamlit.")
left, right = st.columns(2, gap="large")
with left:
    st.html('<div class="tag">01 &nbsp; INPUT</div>')
    st.subheader("Screen recording")
    clip = st.file_uploader("MP4 or WebM · Up to 30 seconds", type=["mp4", "webm"],
                            max_upload_size=50)
    raw = clip.getvalue() if clip else b""
    mime = None
    if clip:
        try:
            mime, duration = inspect_video(clip.name, raw)
            st.video(raw, format=mime)
            st.caption(f"{duration:.2f} s  ·  {len(raw)/1024**2:.2f} MB")
        except ValueError as exc:
            st.error(str(exc))
    st.subheader("Source code")
    pasted = st.text_area("Paste code", height=150, placeholder="Paste the relevant component here…",
                          label_visibility="collapsed", max_chars=100000)
    files = st.file_uploader("Add source files", type=["py", "dart", "html", "js"],
                             accept_multiple_files=True, max_upload_size=1)
    code = {}
    try:
        code = sources(files, pasted)
    except ValueError as exc:
        st.error(str(exc))
    if code:
        with st.expander("Code preview", expanded=False):
            for name, body in code.items():
                st.text(name)
                st.code(body, language=LANG.get(Path(name).suffix.lower()), line_numbers=True,
                        height=min(280, 44 + 22 * len(body.splitlines())))
    run = st.button("Analyze Video & Generate Patch", type="primary", width="stretch",
                    icon=":material/auto_awesome:", disabled=not (key and mime and code))
    if key:
        st.caption("Analysis sends the clip, audio and code to OpenAI. Remove sensitive data first.")

digest = hashlib.sha256(raw)
digest.update(b"live" if key else b"demo")
digest.update(json.dumps(code).encode())
signature = digest.hexdigest()
if st.session_state.get("signature") != signature:
    st.session_state.signature = signature
    st.session_state.pop("result", None)

with right, st.container(border=True):
    st.html('<div class="tag">02 &nbsp; OUTPUT</div>')
    st.subheader("Bug report")
    if not key:
        st.caption("This saved example covers the Orbit modal. Your uploads are only previewed.")
        if st.button("Load Demo Report", type="primary", width="stretch",
                     icon=":material/play_circle:"):
            st.session_state.result = load_demo_report()
    elif run:
        st.session_state.pop("result", None)
        try:
            with st.spinner("Inspecting the interaction and checking the source…", show_time=True):
                st.session_state.result = analyze(key, raw, mime, code)
        except ValueError as exc:
            st.error(str(exc))
        except openai.AuthenticationError:
            st.error("Invalid API key. Update .env and restart Streamlit.")
        except openai.RateLimitError:
            st.error("Rate or usage limit reached. Check API billing and retry later.")
        except openai.APIConnectionError:
            st.error("Connection failed or timed out. Check your network and retry.")
        except openai.APIStatusError as exc:
            st.error(f"OpenAI returned HTTP {exc.status_code}. Check Astra access and clip encoding. "
                     f"Request ID: {exc.request_id or 'unavailable'}")
        except openai.OpenAIError:
            st.error("OpenAI request failed. Check the SDK installation and retry.")
    if "result" in st.session_state:
        report, (summary, cause, language, patch, issue) = st.session_state.result
        for heading, body in zip(HEADINGS, (summary, cause)):
            st.markdown(f"**{heading}**")
            st.text(body)
        st.markdown("**" + HEADINGS[2] + "**")
        st.caption("Hover over a block to copy it from the upper right. Review before applying.")
        st.code(patch, language=language)
        st.markdown("**GitHub Issue Draft**")
        st.code(issue, language=None, wrap_lines=True)
        st.download_button("Download Markdown", report,
                           "bug-report.md" if key else "demo-report.md", "text/markdown",
                           icon=":material/download:", on_click="ignore")
    elif not run:
        if key:
            st.caption("Add a recording and the code behind the interaction to get started.")
        else:
            st.caption("Select Load Demo Report above. No uploads are required.")
        st.divider()
        for icon, label, hint in [
            ("schedule", "Visual timeline", "When the interaction breaks"),
            ("code", "Root cause", "The file, line and widget involved"),
            ("difference", "Patch", "A copyable diff or corrected code"),
            ("assignment", "GitHub issue", "Reproduction steps, expected and actual behavior"),
        ]:
            st.markdown(f":green[:material/{icon}:] &nbsp; **{label}**")
            st.caption(hint)
        st.divider()
        st.caption("Try the demo · Open demo_bug/index.html, record the broken Close button, "
                   "then upload the clip and HTML file.")
