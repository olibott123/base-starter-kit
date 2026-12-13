"""Push a note to the owner's phone through ntfy: `py core/push.py "Title" "text"`. The topic is never printed."""
import json
import sys
import urllib.request

from db import secret

SERVER = "https://ntfy.sh"


def push(title: str, text: str, click: str = "") -> None:
    body = {"topic": secret("ntfy-topic"), "title": title[:120], "message": text[:1000]}
    if click:
        body["click"] = click
    req = urllib.request.Request(SERVER, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            r.read()
    except Exception as e:  # the URL and body hold the topic: report the kind of failure only
        raise RuntimeError(f"push failed ({type(e).__name__})") from None


if __name__ == "__main__":
    push(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
    print("pushed")
