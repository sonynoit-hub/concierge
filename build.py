from pathlib import Path
import json, shutil
from html import escape
from plans import pricing

site = Path("site")
site.mkdir(exist_ok=True)
cfg = json.loads(Path("config.json").read_text())
languages = cfg["languages"]
base = cfg["base"]
brand = cfg["brand"]
icons = json.loads(Path("assets/icons.json").read_text())
services = ["research", "partners", "visits", "ongoing"]
paths = {
    "home": "",
    "pricing": "pricing/",
    "privacy": "privacy/",
    "termsTitle": "terms/",
}


def folder(lang):
    return "" if lang == "en" else lang.lower() + "/"


def localize(lang):
    data = Path(f"locales/{lang}.json").read_text()
    for k, v in dict(
        **cfg["hours"], minutes=cfg["consultation"], custom=cfg["prices"]["custom"]
    ).items():
        data = data.replace("{" + k + "}", str(v))
    return json.loads(data)


texts = {lang: localize(lang) for lang in languages}


def homepage(a, x, preview):
    cards = "".join(
        f'<article><svg viewBox="0 0 40 40" aria-hidden="true">{icon}</svg><h3>{a[key]}</h3><p>{a[key + "Desc"]}</p></article>'
        for key, icon in zip(services, icons)
    )
    examples = "".join(f"<li>{x[f'ex{i}']}</li>" for i in range(1, 7))
    steps = "".join(
        f"<article><span>0{i}</span><h3>{x[f'step{i}']}</h3><p>{x[f'detail{i}']}</p></article>"
        for i in range(1, 4)
    )
    faq = "".join(
        f"<details><summary>{x[f'q{i}']}</summary><p>{x[f'a{i}']}</p></details>"
        for i in range(1, 8)
    )
    return f'''<section class="hero"><div class="wrap"><div class="intro">
 <div class="label"><i></i>{a["location"]}</div>
 <h1>{a["headline"]}</h1><p>{a["intro"]}</p>
 <div class="actions"><a class="btn" href="#contact">{a["request"]} <b>↗</b></a><a class="under" href="#services">{a["explore"]} ↓</a></div>
 </div></div><img src="{folder(a["lang"]) and "../"}tokyo.svg" width="850" height="660" alt="" fetchpriority="high"></section>
 <section id="services" class="wrap block"><div class="label">{a["services"]}</div><h2>{a["serviceTitle"]}</h2><div class="grid">{cards}</div></section>
 <section class="requests"><div class="wrap block split"><div><div class="label">{x["exampleLabel"]}</div><h2>{x["exampleTitle"]}</h2><a class="under" href="#contact">{x["other"]} ↗</a></div><ol>{examples}</ol></div></section>
 <section id="about" class="wrap block"><div class="label">{a["about"]}</div><h2>{x["how"]}</h2><div class="grid steps">{steps}</div></section>
 {preview}
 <section class="wrap block faq questions"><h2>{x["faqTitle"]}</h2>{faq}</section>'''


def legal(page, a, x):
    p = a["plans"]
    sections = (
        [(x["data"], x["dataText"]), (x["handling"], x["handlingText"])]
        if page == "privacy"
        else [
            (x["booking"], x["bookingText"]),
            (
                p["terms"],
                " ".join((a["note"], p["policy"], x["reschedule"], p["extra"])),
            ),
            (x["limits"], x["limitText"]),
        ]
    )
    copy = "".join(
        f"<h2>{title}</h2><p>{text.replace('{operator}', cfg['operator'])}</p>"
        for title, text in sections
    )
    label = brand if cfg["legal_approved"] else x["draft"]
    return f'<article class="wrap block legal"><div class="label">{label}</div><h1>{x[page]}</h1>{copy}<p class="actions"><a class="under" href="../index.html#contact">{a["talk"]} ↗</a></p></article>'


def contact(a, x, up):
    p = a["plans"]
    live = cfg["delivery"]
    email = cfg["email"]
    info = (
        f'<a id="email" href="mailto:{email}">{email}</a>'
        if live
        else f'<p class="preview">{x["preview"]}</p><span>{email}</span>'
    )

    def options(keys, labels):
        return f'<option value="">{x["optional"]}</option>' + "".join(
            f'<option value="{key}">{labels[key]}</option>' for key in keys
        )

    return f'''<section id="contact"><div class="wrap block split">
 <div><div class="label">{a["call"]}</div><h2>{a["contact"]}</h2>{info}
 <p class="notice">{x["notice"]} <a href="{up}privacy/index.html">{x["privacy"]}</a></p></div>
 <form method="post" action="/api/inquiry" data-mode="{"live" if live else "preview"}" data-ok="{x["sent"]}" data-error="{x["failed"]}" data-invalid="{x["invalid"]}">
 <div class="fields">
 <label>{a["name"]} *<input required autocomplete="name" name="person" maxlength="90" pattern=".*\\S.*"></label>
 <label>{a["email"]} *<input type="email" name="reply" required autocomplete="email" maxlength="254"></label>
 <label>{x["company"]}<input name="company" autocomplete="organization" maxlength="120" placeholder="{x["optional"]}"></label>
 <label>{x["country"]}<input name="country" autocomplete="country-name" maxlength="100" placeholder="{x["optional"]}"></label>
 <label>{a["services"]}<select name="service">{options(services, a)}</select></label>
 <label>{x["package"]}<select name="package">{options(["day", "week", "month", "custom"], p)}</select></label>
 </div><label>{x["timeline"]}<input name="timeline" maxlength="120" placeholder="{x["optional"]}"></label>
 <label>{a["message"]} *<textarea required rows="4" name="message" placeholder="{a["placeholder"]}" maxlength="950"></textarea></label>
 <input name="website" tabindex="-1" autocomplete="off" hidden>
 <div class="actions"><button disabled type="{"submit" if live else "button"}" id="submit" class="btn">{x["submit"] if live else a["open"]} ↗</button>
 <button disabled class="under" type="button" id="copy" data-ok="{a["copied"]}">{a["copy"]}</button></div>
 <p role="status"></p><textarea hidden readonly id="fallback" aria-label="{a["copy"]}"></textarea>
 </form></div></section>'''


def render(lang, key):
    a = texts[lang]
    x = a["extra"]
    path = paths[key]
    sub = folder(lang)
    root = "../" * (bool(sub) + bool(path))
    up = "../" if path else ""
    home = up + "index.html" if path else ""
    preview, full, compare, description = pricing(a, cfg)
    draft = key in ("termsTitle", "privacy") and not cfg["legal_approved"]
    if key == "home":
        title = x["seo"]
        description = a["intro"]
        body = homepage(a, x, preview)
    elif key == "pricing":
        title = a["pricing"] + " | " + compare
        body = full
    else:
        title = x[key]
        description = x["dataText" if key == "privacy" else "bookingText"].replace(
            "{operator}", cfg["operator"]
        )
        body = legal(key, a, x)
    if key in ("home", "pricing"):
        body += contact(a, x, up)
    alt = "".join(
        f'<link rel="alternate" hreflang="{k}" href="{base}{folder(k)}{path}">'
        for k in languages
    )
    links = "".join(
        f'<a href="{root}{folder(k)}{path}index.html" lang="{k}">{texts[k]["native"]}</a>'
        for k in languages
    )
    operator = a["operator"].replace(
        "{operator}",
        f'<a lang="ja" href="{cfg["operator_url"]}" target="_blank" rel="noopener noreferrer">{cfg["operator"]}</a>',
    )
    logo = f'<a href="{home or "#top"}" class="logo"><img width="38" height="38" alt="" src="{root}favicon.svg">{brand}</a>'
    nav = f'<a href="{home}#services">{a["services"]}</a><a href="{up}pricing/index.html">{a["pricing"]}</a><a href="{home}#about">{a["about"]}</a>'
    link = home if key not in ("home", "pricing") else ""
    mode = '<meta name="robots" content="noindex">' if draft else ""
    title = escape(title + " | " + brand)
    description = escape(description)
    url = base + sub + path
    html = f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{description}">
{mode}<link rel="canonical" href="{url}">{alt}<link rel="alternate" hreflang="x-default" href="{base}{path}">
<link rel="icon" href="{root}favicon.svg"><link rel="stylesheet" href="{root}style.css">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:url" content="{url}">
<meta property="og:description" content="{description}"><meta property="og:image" content="{base}share.png"><meta name="twitter:card" content="summary_large_image">
</head><body id="top"><header><div class="wrap bar">{logo}<nav>{nav}</nav>
<details><summary aria-label="{a["native"]}"><svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="10" cy="10" r="9"/><ellipse cx="10" cy="10" rx="4" ry="9"/><path d="M1 10h18"/></svg>{languages[lang]} ˅</summary><aside>{links}</aside></details>
<a class="btn dark" href="{link}#contact">{a["talk"]} ↗</a></div></header>
<main>{body}</main>
<footer class="wrap bar"><div>{logo}<small>{operator}</small></div>
<a href="{up}privacy/index.html">{x["privacy"]}</a><a href="{up}terms/index.html">{x["termsTitle"]}</a><a href="#top">{a["back"]} ↑</a></footer>
<script src="{root}app.js"></script></body></html>'''
    out = site / sub / path
    out.mkdir(exist_ok=True, parents=True)
    (out / "index.html").write_text(html)
    return "" if draft else f"<url><loc>{url}</loc></url>"


for asset in Path("assets").iterdir():
    if asset.suffix in [".css", ".js", ".svg", ".png"]:
        shutil.copyfile(asset, site / asset.name)
urls = "\n".join(render(lang, key) for lang in languages for key in paths)
(site / "sitemap.xml").write_text(
    f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
)
(site / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n"
)
