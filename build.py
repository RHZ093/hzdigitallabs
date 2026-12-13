"""Builds the HZ Digital Labs website into docs/ (served by GitHub Pages).

    python build.py

Everything the site shows comes from site.json; each app's privacy policies
come from content/<slug>/privacy-policy-<code>.md. The website owns them, so
it builds without any app's code next to it. Run this again after changing either, then commit
docs/. To add an app: copy its 256 px icon into assets/apps/, its policies into
content/<slug>/, add an entry to "apps" in site.json and run the build.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "docs"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
DOMAIN = SITE["domain"]
STUDIO = SITE["studio"]
EMAIL = SITE["support_email"]
SITE_LANGUAGES = ("en", "es")
ADSENSE = SITE.get("adsense", {})
ADS_ENABLED = bool(ADSENSE.get("enabled"))

LANGUAGE_NAMES = {
    "en": "English",
    "es": "Español",
    "pt": "Português",
    "fr": "Français",
    "de": "Deutsch",
    "it": "Italiano",
}

TEXT = {
    "en": {
        "nav_apps": "Apps",
        "nav_support": "Support",
        "nav_privacy": "Privacy",
        "home_title": f"{STUDIO}: simple, offline-friendly apps and games",
        "home_heading": "Small apps, made with care.",
        "home_lead": (
            "We make simple, polished games and apps for Android and iOS. "
            "No sign-up, and your progress stays on your device."
        ),
        "our_apps": "Our apps",
        "details": "Details",
        "privacy_policy": "Privacy policy",
        "coming_soon": "Coming soon to Google Play",
        "get_on_play": "Get it on Google Play",
        "features": "Features",
        "policy_languages": "The privacy policy is available in",
        "need_help": "Need help?",
        "need_help_body": "Write to us and we will get back to you.",
        "support_title": "Support",
        "support_lead": "Questions, problems or ideas? Email us:",
        "support_tip": (
            "To help us answer faster, tell us the app's name, your phone model "
            "and what happened."
        ),
        "faq": "Frequently asked questions",
        "faq_items": [
            (
                "I bought the Pro version and changed phones. How do I get it back?",
                "Sign in with the same Google account, open the app and go to "
                "Settings → Restore purchases.",
            ),
            (
                "How do I delete my data?",
                "Our apps do not create accounts and keep your progress only on your "
                "phone. To delete it, clear the app's data in Android settings or "
                "uninstall the app.",
            ),
            (
                "How do I change my ad consent?",
                "Open the app and go to Settings → Privacy options.",
            ),
            (
                "I was charged but did not get the purchase.",
                "Purchases are processed by Google Play. Restore purchases from the "
                "app's settings; if that does not work, email us with the order "
                "number (GPA.…) from your Google Play receipt.",
            ),
        ],
        "privacy_title": "Privacy",
        "privacy_lead": "Each app has its own privacy policy:",
        "website_privacy": "This website",
        "website_privacy_body": (
            "This website has no forms and no accounts, and we do not use analytics. "
            "Like any website, our hosting provider (GitHub Pages) may record your "
            "IP address in its server logs for security."
        ),
        "website_ads_body": (
            "This website shows ads from Google AdSense. Google and its partners use "
            "cookies and similar technologies to serve and measure ads, which may be "
            "personalized based on your visits to this and other websites. If you are "
            "in the European Economic Area, the United Kingdom or Switzerland, you are "
            "asked for consent first and can change your choice at any time from the "
            "privacy link on the page. Learn how Google uses this data: "
            "https://policies.google.com/technologies/partner-sites. You can turn off "
            "personalized ads at https://adssettings.google.com."
        ),
        "not_found_title": "Page not found",
        "not_found_body": "This page does not exist.",
        "go_home": "Go to the home page",
        "rights": "All rights reserved.",
        "google_play_note": "Google Play is a trademark of Google LLC.",
    },
    "es": {
        "nav_apps": "Apps",
        "nav_support": "Soporte",
        "nav_privacy": "Privacidad",
        "home_title": f"{STUDIO}: apps y juegos sencillos que funcionan sin conexión",
        "home_heading": "Apps pequeñas, hechas con cuidado.",
        "home_lead": (
            "Creamos juegos y apps sencillos y cuidados para Android e iOS. "
            "Sin registro, y tu progreso se queda en tu dispositivo."
        ),
        "our_apps": "Nuestras apps",
        "details": "Detalles",
        "privacy_policy": "Política de privacidad",
        "coming_soon": "Próximamente en Google Play",
        "get_on_play": "Disponible en Google Play",
        "features": "Características",
        "policy_languages": "La política de privacidad está disponible en",
        "need_help": "¿Necesitas ayuda?",
        "need_help_body": "Escríbenos y te respondemos.",
        "support_title": "Soporte",
        "support_lead": "¿Preguntas, problemas o ideas? Escríbenos:",
        "support_tip": (
            "Para responderte antes, dinos el nombre de la app, el modelo de tu "
            "teléfono y qué pasó."
        ),
        "faq": "Preguntas frecuentes",
        "faq_items": [
            (
                "Compré la versión Pro y cambié de teléfono. ¿Cómo la recupero?",
                "Entra con la misma cuenta de Google, abre la app y ve a "
                "Ajustes → Restaurar compras.",
            ),
            (
                "¿Cómo borro mis datos?",
                "Nuestras apps no crean cuentas y guardan tu progreso solo en tu "
                "teléfono. Para borrarlo, elimina los datos de la app en los ajustes "
                "de Android o desinstálala.",
            ),
            (
                "¿Cómo cambio mi consentimiento de anuncios?",
                "Abre la app y ve a Ajustes → Opciones de privacidad.",
            ),
            (
                "Me cobraron pero no recibí la compra.",
                "Las compras las procesa Google Play. Restaura las compras desde los "
                "ajustes de la app; si no funciona, escríbenos con el número de "
                "pedido (GPA.…) de tu recibo de Google Play.",
            ),
        ],
        "privacy_title": "Privacidad",
        "privacy_lead": "Cada app tiene su propia política de privacidad:",
        "website_privacy": "Este sitio web",
        "website_privacy_body": (
            "Este sitio no tiene formularios ni cuentas, y no usamos analítica. "
            "Como cualquier web, nuestro proveedor de alojamiento (GitHub Pages) "
            "puede registrar tu dirección IP en sus registros de servidor por "
            "seguridad."
        ),
        "website_ads_body": (
            "Este sitio muestra anuncios de Google AdSense. Google y sus socios usan "
            "cookies y tecnologías similares para mostrar y medir anuncios, que pueden "
            "personalizarse según tus visitas a este y a otros sitios. Si estás en el "
            "Espacio Económico Europeo, el Reino Unido o Suiza, primero se te pide "
            "consentimiento y puedes cambiar tu elección en cualquier momento desde el "
            "enlace de privacidad de la página. Cómo usa Google estos datos: "
            "https://policies.google.com/technologies/partner-sites. Puedes desactivar "
            "los anuncios personalizados en https://adssettings.google.com."
        ),
        "not_found_title": "Página no encontrada",
        "not_found_body": "Esta página no existe.",
        "go_home": "Ir al inicio",
        "rights": "Todos los derechos reservados.",
        "google_play_note": "Google Play es una marca de Google LLC.",
    },
}


# --- Paths ------------------------------------------------------------------


def site_path(language: str, path: str) -> str:
    """URL path of a studio page; English lives at the root, Spanish under /es/."""
    prefix = "" if language == "en" else f"/{language}"
    return f"{prefix}{path}"


def app_path(app: dict, language: str) -> str:
    return site_path(language, f"/apps/{app['slug']}/")


def policy_path(app: dict, language: str | None = None) -> str:
    base = f"/apps/{app['slug']}/privacy/"
    return base if language is None else f"{base}{language}/"


def play_url(app: dict) -> str:
    return f"https://play.google.com/store/apps/details?id={app['android_package']}"


# --- Markdown (the small subset the policies use) ---------------------------


def format_inline(text: str) -> str:
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", escaped)
    escaped = re.sub(r"(https?://[^\s<]+[^\s<.,;:)])", r'<a href="\1">\1</a>', escaped)
    escaped = re.sub(
        r"([\w.+-]+@[\w-]+\.[\w.]+[\w])", r'<a href="mailto:\1">\1</a>', escaped
    )
    return escaped


def markdown_to_html(markdown: str) -> tuple[str, str]:
    title = ""
    parts: list[str] = []
    paragraph: list[str] = []
    in_list = False

    def flush() -> None:
        nonlocal in_list
        if paragraph:
            parts.append("<p>" + "<br>\n".join(paragraph) + "</p>")
            paragraph.clear()
        if in_list:
            parts.append("</ul>")
            in_list = False

    for raw_line in markdown.splitlines():
        line = raw_line.rstrip()
        if not line:
            flush()
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            flush()
            level = len(heading.group(1))
            if level == 1 and not title:
                title = heading.group(2)
            parts.append(f"<h{level}>{format_inline(heading.group(2))}</h{level}>")
            continue
        item = re.match(r"^- (.*)$", line)
        if item:
            if paragraph:
                parts.append("<p>" + "<br>\n".join(paragraph) + "</p>")
                paragraph.clear()
            if not in_list:
                parts.append("<ul>")
                in_list = True
            parts.append(f"<li>{format_inline(item.group(1))}</li>")
            continue
        if in_list:
            parts.append("</ul>")
            in_list = False
        paragraph.append(format_inline(line))
    flush()
    return title, "\n".join(parts)


# --- Page shell -------------------------------------------------------------


def page(
    *,
    language: str,
    path: str,
    title: str,
    description: str,
    body: str,
    alternates: dict[str, str] | None = None,
    ads: bool = True,
) -> str:
    """Wraps body in the shared header and footer. alternates: language → path."""
    text = TEXT.get(language, TEXT["en"])
    chrome = language if language in SITE_LANGUAGES else "en"
    alternates = alternates or {}
    alternate_links = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="https://{DOMAIN}{href}">'
        for code, href in alternates.items()
    )
    switcher = " ".join(
        f'<a href="{href}" hreflang="{code}" lang="{code}">{LANGUAGE_NAMES[code]}</a>'
        for code, href in alternates.items()
        if code != language
    )
    return f"""<!DOCTYPE html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="https://{DOMAIN}{path}">
{alternate_links}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
{adsense_script() if ads and ADS_ENABLED else ''}
</head>
<body>
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="{site_path(chrome, '/')}"><span class="mark" aria-hidden="true">HZ</span>{STUDIO}</a>
    <nav aria-label="Main">
      <a href="{site_path(chrome, '/')}#apps">{TEXT[chrome]['nav_apps']}</a>
      <a href="{site_path(chrome, '/support/')}">{TEXT[chrome]['nav_support']}</a>
      <a href="{site_path(chrome, '/privacy/')}">{TEXT[chrome]['nav_privacy']}</a>
    </nav>
  </div>
</header>
<main class="wrap">
{f'<p class="languages">{switcher}</p>' if switcher else ''}
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p>© {date.today().year} {STUDIO}. {text['rights']}
    · <a href="mailto:{EMAIL}">{EMAIL}</a>
    · <a href="{site_path(chrome, '/privacy/')}">{TEXT[chrome]['nav_privacy']}</a></p>
    <p class="fine">{text['google_play_note']}</p>
  </div>
</footer>
</body>
</html>
"""


def adsense_script() -> str:
    """Google AdSense Auto ads: Google decides where ads fit on each page."""
    return (
        '<script async src="https://pagead2.googlesyndication.com/pagead/js/'
        f'adsbygoogle.js?client={ADSENSE["client"]}" crossorigin="anonymous"></script>'
    )


def write(path: str, content: str) -> None:
    target = OUTPUT / path.lstrip("/")
    if path.endswith("/"):
        target = target / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")


def both_languages(path_for) -> dict[str, str]:
    return {code: path_for(code) for code in SITE_LANGUAGES}


# --- Pages ------------------------------------------------------------------


def store_button(app: dict, text: dict) -> str:
    if app["status"] == "published":
        return f'<a class="button" href="{play_url(app)}">{text["get_on_play"]}</a>'
    return f'<span class="button disabled">{text["coming_soon"]}</span>'


def build_home(language: str) -> None:
    text = TEXT[language]
    cards = []
    for app in SITE["apps"]:
        app_text = app["text"][language]
        cards.append(f"""<article class="card">
  <img src="/{app['icon']}" alt="" width="96" height="96">
  <div>
    <h3><a href="{app_path(app, language)}">{html.escape(app_text['name'])}</a></h3>
    <p>{html.escape(app_text['tagline'])}</p>
    <p class="links">{store_button(app, text)}
      <a href="{app_path(app, language)}">{text['details']}</a>
      <a href="{policy_path(app, language if language in app['policy_languages'] else None)}">{text['privacy_policy']}</a></p>
  </div>
</article>""")
    body = f"""<section class="hero">
  <h1>{text['home_heading']}</h1>
  <p class="lead">{text['home_lead']}</p>
</section>
<section id="apps">
  <h2>{text['our_apps']}</h2>
  {''.join(cards)}
</section>"""
    path = site_path(language, "/")
    write(path, page(
        language=language, path=path, title=text["home_title"],
        description=text["home_lead"], body=body,
        alternates=both_languages(lambda code: site_path(code, "/")),
    ))


def build_app(app: dict, language: str) -> None:
    text = TEXT[language]
    app_text = app["text"][language]
    features = "\n".join(f"<li>{html.escape(item)}</li>" for item in app_text["features"])
    policies = ", ".join(
        f'<a href="{policy_path(app, code)}" lang="{code}">{LANGUAGE_NAMES[code]}</a>'
        for code in app["policy_languages"]
    )
    body = f"""<section class="app-hero">
  <img src="/{app['icon']}" alt="" width="128" height="128">
  <div>
    <h1>{html.escape(app_text['name'])}</h1>
    <p class="lead">{html.escape(app_text['tagline'])}</p>
    <p>{store_button(app, text)}</p>
  </div>
</section>
<h2>{text['features']}</h2>
<ul>
{features}
</ul>
<h2>{text['privacy_policy']}</h2>
<p>{text['policy_languages']}: {policies}.</p>
<h2>{text['need_help']}</h2>
<p>{text['need_help_body']} <a href="mailto:{EMAIL}">{EMAIL}</a></p>"""
    path = app_path(app, language)
    write(path, page(
        language=language, path=path, title=f"{app_text['name']} · {STUDIO}",
        description=app_text["tagline"], body=body,
        alternates=both_languages(lambda code: app_path(app, code)),
    ))


def build_support(language: str) -> None:
    text = TEXT[language]
    faq = "\n".join(
        f"<details><summary>{html.escape(question)}</summary><p>{html.escape(answer)}</p></details>"
        for question, answer in text["faq_items"]
    )
    body = f"""<h1>{text['support_title']}</h1>
<p class="lead">{text['support_lead']} <a href="mailto:{EMAIL}"><strong>{EMAIL}</strong></a></p>
<p>{text['support_tip']}</p>
<h2>{text['faq']}</h2>
{faq}"""
    path = site_path(language, "/support/")
    write(path, page(
        language=language, path=path, title=f"{text['support_title']} · {STUDIO}",
        description=f"{text['support_lead']} {EMAIL}", body=body,
        alternates=both_languages(lambda code: site_path(code, "/support/")),
    ))


def build_privacy_hub(language: str) -> None:
    text = TEXT[language]
    items = "\n".join(
        f'<li><a href="{policy_path(app, language if language in app["policy_languages"] else None)}">'
        f"{html.escape(app['text'][language]['name'])}</a></li>"
        for app in SITE["apps"]
    )
    body = f"""<h1>{text['privacy_title']}</h1>
<p>{text['privacy_lead']}</p>
<ul>
{items}
</ul>
<h2>{text['website_privacy']}</h2>
<p>{text['website_privacy_body']}</p>
{f"<p>{format_inline(text['website_ads_body'])}</p>" if ADS_ENABLED else ''}"""
    path = site_path(language, "/privacy/")
    write(path, page(
        language=language, path=path, title=f"{text['privacy_title']} · {STUDIO}",
        description=text["privacy_lead"], body=body,
        alternates=both_languages(lambda code: site_path(code, "/privacy/")),
    ))


def build_policies(app: dict) -> list[str]:
    """One page per language, plus the English one at privacy/ for the stores."""
    source = (ROOT / app["policy_source"]).resolve()
    alternates = {code: policy_path(app, code) for code in app["policy_languages"]}
    problems = []
    for code in app["policy_languages"]:
        markdown_file = source / f"privacy-policy-{code}.md"
        if not markdown_file.exists():
            sys.exit(f"Missing {markdown_file}: check policy_source in site.json")
        markdown = markdown_file.read_text(encoding="utf-8")
        if "TODO_REEMPLAZAR" in markdown:
            problems.append(f"{markdown_file.name} still has TODO_REEMPLAZAR")
        title, body = markdown_to_html(markdown)
        paths = [policy_path(app, code)] + ([policy_path(app)] if code == "en" else [])
        for path in paths:
            write(path, page(
                language=code, path=policy_path(app, code), title=title,
                description=title, body=f'<article class="policy">{body}</article>',
                alternates=alternates, ads=False,
            ))
    return problems


def build_not_found() -> None:
    body = "".join(
        f'<section lang="{code}"><h1>{TEXT[code]["not_found_title"]}</h1>'
        f'<p>{TEXT[code]["not_found_body"]} <a href="{site_path(code, "/")}">{TEXT[code]["go_home"]}</a></p></section>'
        for code in SITE_LANGUAGES
    )
    write("/404.html", page(
        language="en", path="/404.html", title=TEXT["en"]["not_found_title"],
        description=TEXT["en"]["not_found_body"], body=body, ads=False,
    ))


def build_root_files(all_paths: list[str]) -> None:
    write("/CNAME", f"{DOMAIN}\n")
    write("/.nojekyll", "")
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: https://{DOMAIN}/sitemap.xml\n")
    write("/app-ads.txt", (
        f"# app-ads.txt for every app published by {STUDIO}.\n"
        "# One line per ad network. f08c47fec0942fa0 is Google's certification\n"
        "# authority ID: keep it.\n"
        f"google.com, {SITE['admob_publisher_id']}, DIRECT, f08c47fec0942fa0\n"
    ))
    if ADS_ENABLED:
        # ads.txt (websites) is separate from app-ads.txt (apps); same line.
        write("/ads.txt", (
            f"google.com, {ADSENSE['client'].removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n"
        ))
    urls = "\n".join(f"  <url><loc>https://{DOMAIN}{path}</loc></url>" for path in all_paths)
    write("/sitemap.xml", (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n"
    ))


def main() -> int:
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(ROOT / "assets", OUTPUT / "assets")
    # Files served as-is at the site root, such as search engine verification.
    shutil.copytree(ROOT / "static", OUTPUT, dirs_exist_ok=True)

    problems: list[str] = []
    paths: list[str] = []
    for language in SITE_LANGUAGES:
        build_home(language)
        build_support(language)
        build_privacy_hub(language)
        paths += [site_path(language, p) for p in ("/", "/support/", "/privacy/")]
        for app in SITE["apps"]:
            build_app(app, language)
            paths.append(app_path(app, language))
    for app in SITE["apps"]:
        problems += build_policies(app)
        paths += [policy_path(app)] + [policy_path(app, c) for c in app["policy_languages"]]
    build_not_found()
    build_root_files(paths)

    print(f"Built {len(paths)} pages into {OUTPUT}")
    for problem in problems:
        print(f"WARNING: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
