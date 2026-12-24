#!/usr/bin/env python3
"""Check a recap against its facts, then build recap.html and recap.png.

  python3 render.py --language          # prints the computer's language
  python3 render.py recap.json --facts github.json jira.json --out ~/year-recap/2026

Opens the result in the default browser, or in the image viewer if that fails.
Standard library only. The PNG needs a Chromium-based browser; without one the
HTML draws the same image itself.
"""
import argparse, ast, base64, json, operator, os, re, shutil, subprocess, sys, tempfile, webbrowser
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
THEMES = {"silver", "midnight", "blush", "sage", "sky"}
MASCOTS = {"key", "plant", "compass", "bug", "book", "spanner", "parcel", "star"}
SLOT = re.compile(r"\{([\w.-]+)\}")
PII = {
    "an email address": re.compile(r"[\w.+-]+@[\w-]+\.\w+"),
    "an @mention": re.compile(r"(?<!\w)@[\w-]+"),
    "a link": re.compile(r"https?://|www\.", re.I),
    "a phone number": re.compile(r"\+\d[\d ().-]{7,}\d"),
}
LIMITS = {"title": 40, "archetype.name": 26, "archetype.because": 130, "stat label": 34,
          "top title": 40, "top item": 34, "trivia": 125, "footer": 90, "activity label": 40,
          "tags title": 40, "tag": 22, "note": 44}
MAC_BROWSER = ('ObjC.import("AppKit"); $.NSWorkspace.sharedWorkspace'
               '.URLForApplicationToOpenURL($.NSURL.URLWithString("https://example.com")).path.js')
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


class Problems(list):
    def add(self, where, what):
        self.append(f"{where}: {what}")


def number(v, lang):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return str(v)
    base = lang.split("-")[0]
    whole, _, frac = f"{abs(v):.1f}".rstrip("0").rstrip(".").partition(".")
    sep, dec = {"en": (",", "."), "es": (".", ","), "de": (".", ","), "it": (".", ","), "pt": (".", ","),
                "nl": (".", ","), "ca": (".", ",")}.get(base, ("\u202f", ","))
    if not (base in ("es", "ca", "pt") and len(whole) == 4):
        whole = re.sub(r"(?<=\d)(?=(\d{3})+$)", sep, whole)
    return ("-" if v < 0 else "") + whole + (dec + frac if frac else "")


def evaluate(expr, facts):
    def swap(m):
        v = facts[m[0]]["value"]
        if not isinstance(v, (int, float)):
            raise ValueError(f"{m[0]} is not a number")
        if facts[m[0]].get("at_least"):
            raise ValueError(f"{m[0]} is a minimum, so nothing can be calculated from it")
        return repr(v)
    tree = ast.parse(re.sub(r"[A-Za-z_][\w-]*(?:\.[\w-]+)+", swap, expr), mode="eval").body

    def walk(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](walk(n.left), walk(n.right))
        raise ValueError("only + - * / are allowed")
    return walk(tree)


def load_facts(paths, derived, bad):
    facts = {}
    for p in paths:
        for key, f in json.loads(Path(p).expanduser().read_text(encoding="utf-8")).get("facts", {}).items():
            if not isinstance(f, dict) or "value" not in f or not f.get("how"):
                bad.add(key, "every fact needs a 'value' and a 'how' (the query it came from)")
            else:
                facts[key] = f
    for key, d in derived.items():
        try:
            v = evaluate(d["expr"], facts)
            digits = d.get("round", 0)
            facts[key] = {"value": round(v, digits) if digits else round(v), "how": d["expr"]}
        except (KeyError, ValueError, SyntaxError, ZeroDivisionError) as e:
            bad.add(key, f"cannot be calculated ({e!r})")
    return facts


def resolve(recap, facts, bad):
    lang = recap.get("lang") or system_language()
    year = str(recap["year"])
    used = {}

    def lookup(key, where):
        if key not in facts:
            bad.add(where, f"unknown fact '{key}'")
            return None
        used[key] = facts[key]["how"]
        return facts[key]["value"]

    def shown(v, key):
        return number(v, lang) + ("+" if facts.get(key, {}).get("at_least") else "")

    def text(raw, where, limit):
        raw = str(raw or "").strip()
        if re.search(r"\d", SLOT.sub("", raw).replace(year, "")):
            bad.add(where, "contains a typed-in number. Use a {fact.key} slot so it can be traced")

        def fill(m):
            v = lookup(m[1], where)
            if isinstance(v, list):
                bad.add(where, f"'{m[1]}' is a list, not a value")
            return shown(v, m[1])
        return clean(SLOT.sub(fill, raw), where, limit)

    def clean(s, where, limit):
        for what, rx in PII.items():
            if rx.search(s):
                bad.add(where, f"looks like {what}; remove it")
        if len(s) > LIMITS[limit]:
            bad.add(where, f"{len(s)} characters, the limit is {LIMITS[limit]}")
        return s

    theme = recap.get("theme", "silver")
    if theme not in THEMES:
        bad.add("theme", "choose one of " + ", ".join(sorted(THEMES)))
    mascot = recap.get("mascot", "star")
    if mascot not in MASCOTS:
        bad.add("mascot", "choose one of " + ", ".join(sorted(MASCOTS)))
    stats = recap.get("stats", [])
    if not 3 <= len(stats) <= 5:
        bad.add("stats", "use 3 to 5; the first is the hero number")
    if not 1 <= len(recap.get("trivia", [])) <= 5:
        bad.add("trivia", "use 1 to 5")

    out = {"year": year, "lang": lang, "theme": theme, "mascot": mascot, "stats": [], "trivia": [],
           "title": text(recap.get("title"), "title", "title"),
           "archetype": {k: text(recap.get("archetype", {}).get(k), f"archetype.{k}", f"archetype.{k}")
                         for k in ("name", "because")},
           "footer": clean(str(recap.get("footer", "")), "footer", "footer")}
    for k, v in out["archetype"].items():
        if not v:
            bad.add(f"archetype.{k}", "is missing")
    for i, s in enumerate(stats):
        where = f"stats[{i}]"
        v = lookup(s.get("fact"), where)
        if v is not None and not isinstance(v, (int, float)):
            bad.add(where, "must point at a number")
        out["stats"].append({"value": shown(v, s.get("fact")), "label": text(s.get("label"), where, "stat label")})
    for i, t in enumerate(recap.get("trivia", [])):
        out["trivia"].append(text(t, f"trivia[{i}]", "trivia"))
    if recap.get("activity"):
        a = recap["activity"]
        v = lookup(a.get("fact"), "activity")
        if v is not None and not (isinstance(v, list) and len(v) == 12 and all(isinstance(x, (int, float)) and x >= 0 for x in v)):
            bad.add("activity", "needs 12 monthly numbers")
        out["activity"] = {"label": text(a.get("label"), "activity", "activity label"), "months": v,
                           "note": text(a.get("note"), "activity note", "note")}
    tops = recap.get("top") or []
    tops = [tops] if isinstance(tops, dict) else tops
    if len(tops) > 2:
        bad.add("top", "use 1 or 2 lists")
    out["top"] = []
    for t in tops:
        items = lookup(t.get("fact"), "top") or []
        hidden = t.get("hide_names")
        out["top"].append({"title": text(t.get("title"), "top", "top title"),
                           "note": text(t.get("note"), "top note", "note"), "items": [
            {"name": f"{hidden} {chr(65 + i)}" if hidden else clean(str(x["name"]), f"top item {i + 1}", "top item"),
             "value": x["value"], "shown": number(x["value"], lang)} for i, x in enumerate(items[:5])]})
    if recap.get("tags"):
        t = recap["tags"]
        items = [x if isinstance(x, dict) else {"name": x} for x in lookup(t.get("fact"), "tags") or []]
        if not 3 <= len(items) <= 10:
            bad.add("tags", "needs 3 to 10 names")
        out["tags"] = {"title": text(t.get("title"), "tags", "tags title"), "note": text(t.get("note"), "tags note", "note"),
                       "items": [
            {"name": clean(str(x["name"]), "tag", "tag"),
             **({"value": x["value"], "shown": number(x["value"], lang)} if "value" in x else {})} for x in items]}
    return out, used


def build_html(data):
    page = (ASSETS / "template.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    title = data["title"].replace("&", "&amp;").replace("<", "&lt;")
    page = re.sub(r"<script src=\"recap-data.js\">.*\n", "", page)  # the data is inlined instead
    return (page.replace("__TITLE__", title).replace("__LANG__", re.sub(r"[^\w-]", "", data["lang"]))
            .replace("__RECAP_DATA__", payload))


def system_language():
    """The computer's display language, such as 'es-ES'. English when unknown."""
    found = ""
    try:
        if sys.platform == "darwin":
            found = subprocess.run(["defaults", "read", "-g", "AppleLanguages"], capture_output=True, text=True).stdout
        elif os.name == "nt":
            found = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-UICulture).Name"],
                                   capture_output=True, text=True).stdout
        else:
            found = next((os.environ[k] for k in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(k)), "")
    except OSError:
        pass
    code = re.search(r"\b([a-z]{2,3})(?:[-_](?:[A-Z][a-z]{3}[-_])?([A-Z]{2}))?\b", found)
    return "-".join(filter(None, code.groups())) if code else "en"


def browsers():
    env = os.environ
    if env.get("CHROME_PATH"):
        yield env["CHROME_PATH"]
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge",
              "brave-browser", "chrome", "msedge"):
        if shutil.which(n):
            yield shutil.which(n)
    for app in ("Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser"):  # Vivaldi hangs with --dump-dom
        yield f"/Applications/{app}.app/Contents/MacOS/{app}"
    for root in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        for tail in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"):
            if env.get(root):
                yield str(Path(env[root]) / tail)
    # Browsers downloaded by Puppeteer and Playwright, newest first.
    home, names = Path.home(), {"chrome-headless-shell", "headless_shell", "chrome", "Google Chrome for Testing", "Chromium"}
    for cache in (home / ".cache/puppeteer", home / "Library/Caches/ms-playwright", home / ".cache/ms-playwright",
                  Path(env.get("LOCALAPPDATA") or home) / "ms-playwright"):
        found = [p for p in cache.glob("chrom*/**/*") if (p.stem if p.suffix == ".exe" else p.name) in names and p.is_file()]
        yield from map(str, sorted(found, key=lambda p: p.stat().st_mtime, reverse=True))


def snapshot(page):
    """The page draws its own PNG; read it back from the DOM. Exact size, no cropping.

    Returns (base64 PNG, description, body style), or None without a usable browser."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:  # Windows may still hold a file
        html = Path(tmp) / "draw.html"
        html.write_text(page, encoding="utf-8")
        for n, exe in enumerate(browsers()):
            if not Path(exe).exists():
                continue
            cmd = [exe, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-component-update",
                   "--disable-background-networking", f"--user-data-dir={tmp}/profile{n}",
                   "--virtual-time-budget=15000", "--dump-dom", html.as_uri()]
            if hasattr(os, "geteuid") and os.geteuid() == 0:
                cmd.insert(1, "--no-sandbox")
            try:
                dom = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30).stdout
            except (OSError, subprocess.TimeoutExpired):
                continue
            image = re.search(r'src="data:image/png;base64,([A-Za-z0-9+/=]+)"', dom or "")
            if image:
                alt = re.search(r'<img id="poster" alt="([^"]*)"', dom)
                style = re.search(r'<body style="([^"]*)"', dom)
                return image[1], alt[1] if alt else "", style[1] if style else ""
    return None


def image_page(data, image, alt, style):
    """A page with the image and nothing else."""
    title = data["title"].replace("&", "&amp;").replace("<", "&lt;")
    return f"""<!DOCTYPE html>
<html lang="{re.sub(r"[^A-Za-z0-9-]", "", data["lang"])}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="margin:0;{style}">
<img style="display:block;margin:auto;width:min(100%,720px)" alt="{alt}" src="data:image/png;base64,{image}">
</body>
</html>
"""


def show(html, png):
    """Open the page in the default browser, or else the picture in the image viewer. Says which one."""
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return None
    try:
        if sys.platform == "darwin":
            # A plain "open" uses the app for .html files, which can be an editor. Ask for the web browser itself.
            app = subprocess.run(["osascript", "-l", "JavaScript", "-e", MAC_BROWSER], capture_output=True, text=True).stdout.strip()
            if app and subprocess.run(["open", "-a", app, str(html)], capture_output=True).returncode == 0:
                return "the default browser"
        if webbrowser.open(html.as_uri()):
            return "the default browser"
    except (OSError, webbrowser.Error):
        pass
    if not png.exists():
        return None
    try:
        if os.name == "nt":
            os.startfile(png)
        else:
            subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(png)], check=True, capture_output=True)
        return "the image viewer"
    except (OSError, subprocess.CalledProcessError):
        return None


def main():
    if sys.argv[1:] == ["--language"]:
        print(system_language())
        return 0
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recap")
    ap.add_argument("--facts", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-open", action="store_true", help="only write the files")
    a = ap.parse_args()
    bad = Problems()
    recap = json.loads(Path(a.recap).expanduser().read_text(encoding="utf-8"))
    facts = load_facts(a.facts, recap.get("derived", {}), bad)
    data, used = resolve(recap, facts, bad)
    if bad:
        print("Not rendered. Fix these:\n- " + "\n- ".join(bad), file=sys.stderr)
        return 1
    out = Path(a.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    html, png = out / "recap.html", out / "recap.png"
    png.unlink(missing_ok=True)
    drawing = build_html(data)
    shot = snapshot(drawing)
    html.write_text(image_page(data, *shot) if shot else drawing, encoding="utf-8")
    print(f"page:  {html.as_uri()}")
    if shot:
        png.write_bytes(base64.b64decode(shot[0]))
        print(f"image: {png.as_uri()}")
    else:
        print("image: no Chromium-based browser found. Save the picture from the page")
    print("where the numbers come from:")
    for k, how in used.items():
        print(f"  {k}: {how}")
    if not a.no_open:
        where = show(html, png)
        print(f"opened in {where}" if where else "could not open it here. Use the page address above")
    return 0


if __name__ == "__main__":
    sys.exit(main())
