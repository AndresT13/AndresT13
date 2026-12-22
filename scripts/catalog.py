"""Build public folder indexes. Stable numeric IDs survive repository renames."""
import json
import os
import re
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = "AndresT13"
BASE = f"https://github.com/{OWNER}"
ROOT = BASE + "/AndresT13/tree/main/Repositories"
FOLDERS = {
    "Java": [1507462858,1507463004,276766103,284807626,307225319,307842029,395803909,741727705,816420715,843415220,864704104,864705323,866786382,875750618,909383375,926475795,926479830,1436604717,1486432519],
    "Spring-Boot": [1507462858,1507463004,276766103,284807626,307225319,307842029,395803909,741727705,816420715,843415220,864704104,864705323,866786382,875750618,909383375,926475795,926479830,1436604717],
    "Spring-WebFlux": [1436604717,864704104,864705323,866786382,800080996,835982403],
    "Spring-AI": [1507462858],
    "Spring-Batch": [1507463004],
    "Angular": [831511784,1443688500,336075703,895777546,907619724,348863578,909390542,212462409],
    "Unity": [310663413],
    "Kafka": [816420715],
    "Quarkus": [1486432519],
    "React": [1486432519],
    "Ionic": [212462409],
    "Databases": [214059263,395803909,864704104,864705323,1436604717,1486432519],
    "Python": [215919756],
    "PHP-Laravel-WordPress": [1097366109,258574682],
    "Web-JavaScript": [209331958,209666202,1075033198,1085822095,1086596319],
    "Commerce": [258557146,258574682,307842029,831511784],
    "Challenges": [307225319,843415220,875750618,909383375,909390542,1376340242],
    "Learning": [208916042,284807626,741727705,768164803,835982403],
    "Documentation": [696845946,1303237622],
    "Outlines": [210960632,212236386,213797271,245518577,245535581,247205510,247400763,258557146,258559473,276782326,336079209,338407093,579217559,816423311,919194840,1065932669],
    "Empty": [211198961,579217366],
    "Other": [692629665],
}
TOPICS = {
    "spring-ai": "Spring-AI", "spring-batch": "Spring-Batch",
    "webflux": "Spring-WebFlux", "spring-boot": "Spring-Boot",
    "java": "Java", "kafka": "Kafka", "angular": "Angular",
    "react": "React", "quarkus": "Quarkus", "unity": "Unity",
    "ionic": "Ionic", "python": "Python", "django": "Python",
    "laravel": "PHP-Laravel-WordPress", "php": "PHP-Laravel-WordPress",
    "javascript": "Web-JavaScript", "postgresql": "Databases",
}
LABELS = {"Spring-WebFlux": "Spring WebFlux", "PHP-Laravel-WordPress": "PHP, Laravel and WordPress",
          "Web-JavaScript": "Web and JavaScript", "Outlines": "Project outlines",
          "Empty": "Empty repositories", "Documentation": "Profile and documentation"}


def fetch():
    rows = []
    for page in range(1, 101):
        url = f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}"
        request = Request(url, headers={"Accept": "application/vnd.github+json"})
        if token := os.getenv("GH_TOKEN"):
            request.add_unredirected_header("Authorization", "Bearer " + token)
        with urlopen(request, timeout=20) as response:
            batch = json.load(response)
        rows.extend(batch)
        if len(batch) < 100:
            return rows
    raise ValueError("Incomplete inventory")


def classify(rows):
    groups = {key: set() for key in FOLDERS}
    groups["Archived"] = set()
    for r in rows:
        if r["private"] is not False or r["owner"]["login"] != OWNER:
            continue
        name = r["name"]
        if not re.fullmatch(r"[\w.-]+", name):
            raise ValueError("Invalid name")
        if r["archived"]:
            groups["Archived"].add(name)
            if r["id"] in FOLDERS["Empty"]:
                groups["Empty"].add(name)
            continue
        keys = {k for k, ids in FOLDERS.items() if r["id"] in ids}
        if not keys or keys.isdisjoint({"Outlines", "Empty", "Documentation"}):
            slug = name.lower().replace("_", "-")
            tags = set(r.get("topics", []))
            tags.add((r.get("language") or "").lower())
            for tag, key in TOPICS.items():
                if tag in tags or re.search(r"(?:^|[-.])" + re.escape(tag) + r"(?:$|[-.])", slug):
                    keys.add(key)
        for key in keys or {"Other"}:
            groups[key].add(name)
    if not any(groups.values()):
        raise ValueError("Empty inventory")
    return groups


def build(rows, root=Path(".")):
    groups = classify(rows)
    folder = root / "Repositories"
    index = ["| Folder | Repositories |", "| --- | ---: |"]
    for key, names in groups.items():
        title = LABELS.get(key, key.replace("-", " "))
        dest = folder / key
        dest.mkdir(parents=True, exist_ok=True)
        index.append(f"| [📁 {title}]({ROOT}/{key}) | {len(names)} |")
        lines = [f"# {title}", "", "[All folders](../) · [Profile](../../)", ""]
        if not names:
            lines.append("No public repositories in this category yet.")
        for name in sorted(names, key=str.casefold):
            lines.append(f"- [{name}]({BASE}/{name})")
        (dest / "README.md").write_text("\n".join(lines) + "\n")
    count = len(set().union(*groups.values()))
    summary = f"{count} public repositories, including this profile. Projects can appear in several folders."
    table = "\n".join(index)
    (folder / "README.md").write_text(f"# Repositories\n\n{summary}\n\n{table}\n")
    path = root / "README.md"
    before, rest = path.read_text().split("<!-- directory:start -->")
    _, after = rest.split("<!-- directory:end -->")
    before = before.split("## Project directory\n")[0] + "## Project directory\n\n"
    shortcuts = " · ".join(f"[{k.replace('-', ' ')}]({ROOT}/{k})" for k in
                           ("Java", "Angular", "Unity", "Spring-AI", "Spring-Batch"))
    anchors = "\n".join(f'<a id="{slug}"></a>' for slug in
                        ("java-and-spring-boot", "spring-webflux", "apache-kafka", "angular", "unity"))
    body = f"{anchors}\n\n**[Browse all folders]({ROOT})** · {shortcuts}\n\n{summary}\n\n{table}"
    path.write_text(before + "<!-- directory:start -->\n\n" + body + "\n\n<!-- directory:end -->" + after)


if __name__ == "__main__":
    build(fetch())
