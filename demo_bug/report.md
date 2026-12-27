## Bug Timestamp & Visual Summary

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
