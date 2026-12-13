"""A Windows toast, plus an ntfy phone push if secrets.json has a topic (never printed): py core/push.py Title text"""
import json
import os
import subprocess
import sys
import urllib.request

from db import secret

SERVER = "https://ntfy.sh"
APP = r"{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe"  # Windows PowerShell's app id
TOAST = r"""$m = [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
$x = $m::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
$t = $x.GetElementsByTagName('text')
[void]$t.Item(0).AppendChild($x.CreateTextNode($env:PUSH_TITLE)); [void]$t.Item(1).AppendChild($x.CreateTextNode($env:PUSH_TEXT))
$m::CreateToastNotifier($env:PUSH_APP).Show([Windows.UI.Notifications.ToastNotification]::new($x))"""


def powershell(script: str, **env: str) -> str:
    """Built-in Windows PowerShell, no window flash. Values go in as environment variables, never pasted in."""
    r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                       env={**os.environ, **env}, capture_output=True, text=True, timeout=60,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        raise RuntimeError("PowerShell failed: " + (r.stderr.strip().splitlines() or ["no detail"])[0][:300])
    return r.stdout.strip()


def push(title: str, text: str) -> str:
    powershell(TOAST, PUSH_TITLE=title[:120], PUSH_TEXT=text[:1000], PUSH_APP=APP)
    topic = secret("ntfy-topic", required=False)
    if topic:
        body = {"topic": topic, "title": title[:120], "message": text[:1000]}
        req = urllib.request.Request(SERVER, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                r.read()
        except Exception as e:  # the URL and body hold the topic: report the kind of failure only
            raise RuntimeError(f"phone push failed ({type(e).__name__})") from None
    return "shown on the desktop" + (" and pushed to the phone" if topic else " (no phone set up)")


if __name__ == "__main__":
    print(push(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""))
