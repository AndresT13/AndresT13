import json
import re
from pathlib import Path
from urllib.request import urlopen

owner = "AndresT13"
curated = {
  "Java and Spring Boot": [
    "plantilla_hexagonal_spring_boot",
    "plantilla_spring_boot",
    "SpringBootAPIREST",
    "Spring-Boot-App",
    "ProcedureSpring-Boot",
    "prueba-backend-thymeleaft"
  ],
  "Spring WebFlux": [
    "reactive-ticketing-platform",
    "spring-boot-webflux-client",
    "API-RESTFULL-RestController-WEBFLUX",
    "thymeleaf-webflux",
    "WebFLux"
  ],
  "Apache Kafka": [
    "example-kafka"
  ],
  "Quarkus and React": [
    "quarkus-react-prestamos"
  ],
  "Angular": [
    "Crud-Angular",
    "SPA-Angular",
    "Angular-user",
    "form-angular",
    "ANGULAR",
    "Angular8C"
  ],
  "Unity": [
    "VideoJuego3D-Unity"
  ],
  "JavaScript and web applications": [
    "JS-2019",
    "Ajax",
    "spotify-app",
    "adminpro",
    "store_express",
    "wordpress",
    "web-Bar",
    "proyectBank"
  ],
  "Ionic": [
    "app_ionic",
    "portafolio_ionic"
  ],
  "PostgreSQL and database integration": [
    "postgreSQL",
    "ProcedureSpring-Boot",
    "quarkus-react-prestamos"
  ],
  "Django and Laravel": [
    "django",
    "FlexGigs-Laravel"
  ],
  "Commerce and hospitality": [
    "e-commerce",
    "Tienda-Virtual",
    "Shopping_cart",
    "restaurant",
    "Restaurant-final",
    "Diamond_Dust_Drinks-"
  ],
  "Portfolios and other projects": [
    "portfolio",
    "ProyectoPortafolio",
    "Ecoleo",
    "FlexGigs",
    "Makers",
    "documentation"
  ],
  "Courses and exercises": [
    "bootcamp_2019",
    "FinalBootcamp",
    "Proyecto-Grado-uniagustiniana",
    "LiteThinking01app",
    "FibonacciSeries",
    "semillero-softlond",
    "prueba"
  ],
  "Technical challenges": [
    "admissionTest",
    "alianza-test",
    "prueba-backend",
    "prueba-frontend",
    "prueba_nexos"
  ],
  "Project outlines": [
    "Angular-Calculadora",
    "Calcuadora-Angular",
    "curso-kafka-spring"
  ]
}
topics = {"spring-ai":"Spring AI", "spring-batch":"Spring Batch", "angular":"Angular",
          "unity":"Unity", "java":"Java and Spring Boot", "spring-boot":"Java and Spring Boot",
          "webflux":"Spring WebFlux", "spring-webflux":"Spring WebFlux", "kafka":"Apache Kafka"}

def render(repos):
    public = {r["name"]:r for r in repos if r["private"] is False and not r["archived"]
              and r["owner"]["login"] == owner and r["name"] != owner}
    if not public:
        raise ValueError("Empty inventory")
    groups = {key:[n for n in names if n in public] for key,names in curated.items()}
    curated_names = {n for names in groups.values() for n in names}
    for name,r in sorted(public.items()):
        if name in curated_names:
            continue
        tags = set(r.get("topics", []))
        slug = name.lower().replace("_", "-")
        group = next((v for k,v in topics.items() if k in tags or re.search(r"(?:^|[-.])" + re.escape(k) + r"(?:$|[-.])", slug)), None)
        if not group and r.get("language") == "Java":
            group = "Java and Spring Boot"
        groups.setdefault(group or "Other projects", []).append(name)
    def link(name):
        return f"[{name}](https://github.com/{owner}/{name})"
    def section(key, names):
        links = " · ".join(map(link, names))
        if key == "Project outlines":
            return f"<details>\n<summary>Project outlines · {len(names)}</summary>\n\n{links}\n\n</details>"
        return f"### {key}\n\n{links}"
    return "\n\n".join(section(key, names)
                       for key,names in groups.items() if names)

if __name__ == "__main__":
    repos = []
    page = 1
    while True:
        with urlopen(f"https://api.github.com/users/{owner}/repos?type=owner&per_page=100&page={page}", timeout=20) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    path = Path("README.md")
    before, body = path.read_text().split("<!-- directory:start -->")
    _, after = body.split("<!-- directory:end -->")
    path.write_text(before + "<!-- directory:start -->\n\n" + render(repos) + "\n\n<!-- directory:end -->" + after)
