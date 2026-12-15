"""WSGI endpoint. Route only /api/inquiry to application; serve site/ separately."""

from email.message import EmailMessage
import json, os, re, smtplib, ssl, time
from collections import defaultdict
from pathlib import Path
from threading import Lock

config = json.loads(Path(__file__).with_name("config.json").read_text())
limits = {
    "person": 90,
    "reply": 254,
    "company": 120,
    "country": 100,
    "timeline": 120,
    "message": 950,
    "website": 0,
    "package": 20,
    "service": 20,
    "lang": 12,
}
choices = {
    "package": {"", "day", "week", "month", "custom"},
    "service": {"", "research", "partners", "visits", "ongoing"},
    "lang": config["languages"],
}
history = defaultdict(list)
lock = Lock()


def allowed(ip):
    now = time.monotonic()
    with lock:
        for addr in list(history):
            if history[addr][-1] < now - 600:
                del history[addr]
        attempts = [t for t in history[ip] if t > now - 600]
        history[ip] = attempts + [now] if len(attempts) < 5 else attempts
        return len(attempts) < 5


def validate(payload):
    if not isinstance(payload, dict) or set(payload) != set(limits):
        return False
    for key, value in payload.items():
        if not isinstance(value, str) or len(value) > limits[key] or "\0" in value:
            return False
        if key in choices and value not in choices[key]:
            return False
    return (
        payload["person"].strip()
        and payload["message"].strip()
        and re.fullmatch(
            r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            payload["reply"],
        )
    )


def deliver(payload):
    mail = EmailMessage()
    mail["From"] = os.environ["SMTP_FROM"]
    mail["To"] = config["email"]
    mail["Subject"] = (
        config["brand"]
        + " / "
        + (payload["package"] or "Inquiry")
        + " / "
        + payload["lang"]
    )
    mail["Reply-To"] = payload["reply"]
    mail.set_content(
        "\n".join(f"{key}: {payload[key]}" for key in limits if key != "website")
    )
    with smtplib.SMTP_SSL(
        os.environ["SMTP_HOST"],
        int(os.environ.get("SMTP_PORT", "465")),
        timeout=10,
        context=ssl.create_default_context(),
    ) as smtp:
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        smtp.send_message(mail)


def application(env, start_response):
    def respond(status):
        start_response(
            status,
            [("Content-Type", "application/json"), ("Cache-Control", "no-store")],
        )
        return (json.dumps({"sent": status == "200 OK"}).encode(),)

    if env.get("PATH_INFO") != "/api/inquiry":
        return respond("404 Not Found")
    if env.get("REQUEST_METHOD") != "POST":
        return respond("405 Method Not Allowed")
    if not config["delivery"]:
        return respond("503 Service Unavailable")
    if env.get("HTTP_ORIGIN") != config["base"].rstrip("/"):
        return respond("403 Forbidden")
    if env.get("CONTENT_TYPE", "").split(";")[0] != "application/json":
        return respond("415 Unsupported Media Type")
    try:
        size = int(env.get("CONTENT_LENGTH", ""))
        if not 0 < size <= 16384:
            return respond("413 Payload Too Large")
        payload = json.loads(env["wsgi.input"].read(size))
        if not validate(payload):
            return respond("400 Bad Request")
    except (ValueError, RecursionError):
        return respond("400 Bad Request")
    if not allowed(env.get("REMOTE_ADDR", "local")):
        return respond("429 Too Many Requests")
    try:
        deliver(payload)
    except (KeyError, ValueError, OSError):
        return respond("503 Service Unavailable")
    return respond("200 OK")
