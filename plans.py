packages = ("day", "week", "month")


def pricing(a, cfg):
    t = a["plans"]
    prices = [f"US${cfg['prices'][k]:,}" for k in packages]
    amounts = [*prices]
    amounts[2] = f"<small>{a['starting']}</small> {prices[2]}"
    cards = ""
    for key, price in zip(packages, amounts):
        features = "".join(
            f"<li>{t[key + s]}</li>" for s in ("Hours", "Task", "Report")
        )
        cards += f'''<article><h3>{t[key]}</h3><strong>{price}</strong>
        <ul>{features}</ul><a class="choose" data-plan="{key}" href="#contact">{t[key + "CTA"]} ↗</a></article>'''
    preview = f"""<section id="pricing"><div class="wrap block"><div class="label">{a["pricing"]} / USD</div>
    <h2>{a["pricingTitle"]}</h2><div class="grid">{cards}</div>
    <div class="actions"><a class="btn dark compare" href="pricing/index.html">{t["compare"]} →</a>
    <a class="under custom" href="#contact">{t["custom"]} ↗</a></div><p class="note">{a["note"]}</p></div></section>"""
    yes = f'<span class="tick" role="img" aria-label="{t["yes"]}">✓</span>'
    no = f'<span role="img" aria-label="{t["no"]}">—</span>'
    rows = [("time", [t[k + "Hours"] for k in packages])]
    rows.extend(
        (k, [yes] * 3) for k in ("talk", "research", "calls", "visits", "language")
    )
    rows.extend(
        [
            ("leads", [t["limited"], yes, yes]),
            ("follow", [t["during"], t["during"], t["ongoing"]]),
            ("local", [no, no, yes]),
            ("priority", [no, no, yes]),
            ("report", [t[k + "Report"] for k in packages]),
        ]
    )
    columns = "".join(
        f'<th scope="col">{t[k]}<strong>{price}</strong></th>'
        for k, price in zip(packages, amounts)
    )
    cells = ""
    for name, values in rows:
        data = "".join(
            f'<td><span class="mobile-name">{t[k]}</span>{value}</td>'
            for k, value in zip(packages, values)
        )
        cells += f'<tr><th scope="row">{t[name]}</th>{data}</tr>'
    examples = "".join(
        f'<article><h3>{t[k]}</h3><p>{t["example" + k.title()]}</p><a href="#contact" class="choose" data-plan="{k}">{t[k + "CTA"]} ↗</a></article>'
        for k in packages
    )
    faq = "".join(
        f"<details><summary>{t[q]}</summary><p>{answer}</p></details>"
        for q, answer in [
            ("project", a["note"]),
            ("expenses", t["extra"]),
            ("terms", t["policy"]),
        ]
    )
    mobile = ""
    for idx, k in enumerate(packages):
        lines = "".join(
            f"<li><span>{t[name]}</span>{vals[idx]}</li>" for name, vals in rows[1:]
        )
        mobile += f"""<article><h3>{t[k]}</h3><strong>{amounts[idx]}</strong><p>{t[k + "Hours"]}</p>
        <details><summary>{t["services"]}</summary><ul>{lines}</ul></details>
        <a class="choose" href="#contact" data-plan="{k}">{t[k + "CTA"]} ↗</a></article>"""
    full = f"""<div class="wrap block comparison"><div class="label">{a["pricing"]} / USD</div>
    <h1>{t["compare"]}</h1><p>{t["scope"]}</p>
    <div class="mobile-plans">{mobile}</div><table><thead><tr><th scope="col">{t["services"]}</th>{columns}</tr></thead><tbody>{cells}</tbody></table>
    <div class="difference"><h3>{t["why"]}</h3><p>{t["difference"]}</p></div>
    <section id="pricing"><h2>{t["pick"]}</h2><div class="grid">{examples}</div></section>
    <section class="faq"><h2>{t["faq"]}</h2>{faq}<a class="btn dark custom" href="#contact">{t["custom"]} ↗</a></section></div>"""
    return preview, full, t["compare"], t["scope"]
