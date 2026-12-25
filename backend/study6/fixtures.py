"""AI-authored fixtures and labels. No imports from the matching engine."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAMILIES = ["Cloud", "Backend", "DevOps", "Reliability", "Platform", "Infrastructure"]
# title, duty, required, preferred, extra, independently assigned skill groups (slash separates alternatives)
DEV = [
    (
        "Cloud trainee",
        "rotate storage keys",
        "AWS and Linux",
        "Bash",
        "",
        "aws linux",
        "bash",
    ),
    (
        "Azure migration",
        "migrate lab accounts",
        "Azure or GCP",
        "Terraform",
        "2 years of Azure",
        "azure/gcp",
        "terraform",
    ),
    (
        "Cloud senior",
        "allocate tenant networks",
        "AWS and Terraform",
        "Python",
        "Eligibility: No sponsorship available",
        "aws terraform",
        "python",
    ),
    (
        "Backend apprentice",
        "validate library requests",
        "Python",
        "SQL",
        "",
        "python",
        "sql",
    ),
    (
        "Java backend",
        "cache reservation requests",
        "Java and Redis",
        "Docker",
        "",
        "java redis",
        "docker",
    ),
    (
        "API engineer",
        "index course catalogues",
        "FastAPI",
        "PostgreSQL",
        "Bachelor degree",
        "fastapi",
        "sql",
    ),
    ("DevOps intern", "verify release artifacts", "Git", "Docker", "", "git", "docker"),
    (
        "Delivery engineer",
        "publish signed packages",
        "Jenkins and Bash",
        "Linux",
        "",
        "jenkins bash",
        "linux",
    ),
    (
        "Release engineer",
        "test rollback workflows",
        "GitHub Actions",
        "Kubernetes",
        "Preferred: 2 years of CI/CD",
        "actions",
        "kubernetes",
    ),
    (
        "SRE trainee",
        "triage latency alerts",
        "Prometheus",
        "Python",
        "",
        "prometheus",
        "python",
    ),
    (
        "Incident lead",
        "coordinate outage drills",
        "Grafana and Linux",
        "Go",
        "Eligibility: Security clearance",
        "grafana linux",
        "go",
    ),
    (
        "Reliability engineer",
        "track incident budgets",
        "Prometheus",
        "Grafana",
        "3 years of Linux",
        "prometheus",
        "grafana",
    ),
    (
        "Platform junior",
        "publish student templates",
        "Docker",
        "Git",
        "",
        "docker",
        "git",
    ),
    (
        "Platform operator",
        "run cluster upgrades",
        "K8s and Helm",
        "CKA",
        "",
        "kubernetes helm",
        "cka",
    ),
    (
        "Developer portal lead",
        "build shared tooling",
        "Go",
        "Terraform",
        "",
        "go",
        "terraform",
    ),
    (
        "Network operations",
        "investigate broken routing",
        "DNS",
        "Linux",
        "",
        "dns",
        "linux",
    ),
    (
        "Systems engineer",
        "patch campus machines",
        "Ansible and Linux",
        "Bash",
        "",
        "ansible linux",
        "bash",
    ),
    (
        "Infrastructure lead",
        "plan hardware replacements",
        "Linux",
        "Azure",
        "Eligibility: No sponsorship available",
        "linux",
        "azure",
    ),
]
HELD = [
    (
        "Cloud lab intern",
        "deploy temporary training environments",
        "(AWS or Azure) and Python",
        "Terraform",
        "",
        "aws/azure python",
        "terraform",
    ),
    (
        "Cloud cost engineer",
        "audit tenant billing on Google Cloud",
        "GCP",
        "SQL",
        "Preferred: 2 years of GCP",
        "gcp",
        "sql",
    ),
    (
        "Cloud networking",
        "plan private subnets and routing",
        "Terraform and DNS",
        "AWS",
        "Eligibility: No sponsorship available",
        "terraform dns",
        "aws",
    ),
    (
        "Backend junior",
        "develop registration endpoints",
        "FastAPI and Python",
        "Redis",
        "",
        "fastapi python",
        "redis",
    ),
    (
        "Backend data services",
        "maintain SQL ledger transactions",
        "Java or Go",
        "SQL",
        "Bachelor degree",
        "java/go",
        "sql",
    ),
    (
        "Backend migration",
        "design queues for store events",
        "Go and Redis",
        "Docker",
        "3 years of Go",
        "go redis",
        "docker",
    ),
    (
        "DevOps assistant",
        "build package release checks",
        "GitHub Actions and Git",
        "Bash",
        "",
        "actions git",
        "bash",
    ),
    (
        "Build engineer",
        "manage versioned container builds",
        "CI/CD and Docker",
        "Jenkins",
        "Eligibility: No sponsorship available",
        "ci/cd docker",
        "jenkins",
    ),
    (
        "DevOps lead",
        "deploy release gates on clusters",
        "Jenkins or GitHub Actions",
        "Helm",
        "4 years of Linux",
        "jenkins/actions",
        "helm",
    ),
    (
        "Site reliability intern",
        "support alert response rotations",
        "Linux and Grafana",
        "Python",
        "",
        "linux grafana",
        "python",
    ),
    (
        "SRE observability",
        "operate distributed metrics collectors",
        "Prometheus and Go",
        "Grafana",
        "Eligibility: Security clearance",
        "prometheus go",
        "grafana",
    ),
    (
        "Reliability engineer",
        "maintain production error budgets",
        "Prometheus",
        "Kubernetes",
        "Preferred: 2 years of Linux",
        "prometheus",
        "kubernetes",
    ),
    (
        "Platform intern",
        "develop onboarding scripts",
        "Git and Python",
        "Docker",
        "",
        "git python",
        "docker",
    ),
    (
        "Platform tooling",
        "build charts for a shared runtime",
        "Kubernetes and Helm",
        "CKA",
        "Kubernetes certification",
        "kubernetes helm",
        "cka",
    ),
    (
        "Platform maintainer",
        "design internal developer portals",
        "Go or Python",
        "Helm",
        "Eligibility: No sponsorship available",
        "go/python",
        "helm",
    ),
    (
        "Infrastructure rotation",
        "support site DNS changes",
        "DNS or Linux",
        "Bash",
        "",
        "dns/linux",
        "bash",
    ),
    (
        "Systems engineer",
        "manage configuration across classrooms",
        "Ansible and Linux",
        "Azure",
        "2 years of Linux",
        "ansible linux",
        "azure",
    ),
    (
        "Infrastructure security",
        "operate directory replication",
        "Azure and DNS",
        "Terraform",
        "Eligibility: Citizenship",
        "azure dns",
        "terraform",
    ),
]
# Each three-digit group grades three postings, in family order, independent of eligibility.
PEOPLE = [
    (
        "experience",
        "At Amber Loom I automated AWS cloud storage with Linux, Terraform and Bash.",
        "aws linux terraform bash",
        "projects",
        "Replaced scripts in Python.",
        "python",
        "conflict",
        "323 101 120 111 101 122",
        "312 100 100 101 111 211",
    ),
    (
        "projects",
        "Built a library backend in Python and FastAPI with PostgreSQL.",
        "python fastapi sql",
        "education",
        "Bachelor expected 2028",
        "",
        "unknown",
        "101 303 000 100 000 000",
        "120 310 000 100 201 000",
    ),
    (
        "experience",
        "At Paper Vale I led DevOps releases with Jenkins, Docker and Git.",
        "jenkins docker git",
        "projects",
        "Shipped CI/CD through GitHub Actions.",
        "ci/cd actions",
        "meets",
        "000 010 333 000 210 000",
        "000 001 331 000 100 000",
    ),
    (
        "experience",
        "SRE at Cedar Ink, monitored Linux with Grafana and Prometheus.",
        "linux grafana prometheus",
        "projects",
        "Triaged Python alerts.",
        "python",
        "unknown",
        "201 101 010 333 000 111",
        "100 100 000 323 100 111",
    ),
    (
        "projects",
        "Built a developer portal in Go with Kubernetes, Helm and Docker.",
        "go kubernetes helm docker",
        "certifications",
        "CKA exam scheduled",
        "",
        "unknown",
        "000 010 102 010 333 000",
        "000 121 011 011 132 000",
    ),
    (
        "experience",
        "Network operations at Star Chalk, managed DNS and Ansible on Linux.",
        "dns ansible linux",
        "skills",
        "Azure and Bash",
        "azure bash",
        "meets",
        "210 000 010 010 000 333",
        "102 000 100 100 000 333",
    ),
    (
        "projects",
        "Semester practicum | AWS and Python provisioned disposable cloud labs.",
        "aws python",
        "skills",
        "Terraform",
        "terraform",
        "conflict",
        "302 101 000 100 001 000",
        "312 100 000 100 101 001",
    ),
    (
        "experience",
        "2023-04 to present GCP cloud tenant billing at Lumen Fen with SQL.",
        "gcp sql",
        "experience",
        "2024-01 to 2024-12 GCP audits with Terraform and DNS.",
        "gcp terraform dns",
        "meets",
        "032 100 000 000 001 100",
        "133 010 000 000 000 101",
    ),
    (
        "experience",
        "Career switch from museum support to a Python backend at Linen Sky.",
        "python",
        "projects",
        "FastAPI registration with Redis and Git.",
        "fastapi redis git",
        "unknown",
        "001 303 100 000 001 000",
        "100 311 100 100 201 000",
    ),
    (
        "experience",
        "2020-07 to 2025-06 Go backend ledger at Finch Drum using SQL and Redis.",
        "go sql redis",
        "education",
        "Earned bachelor degree",
        "",
        "conflict",
        "000 120 000 010 002 000",
        "010 133 000 010 001 000",
    ),
    (
        "projects",
        "Volunteer DevOps build checks with GitHub Actions, Bash and Git.",
        "actions bash git",
        "experience",
        "Learning Jenkins and Helm.",
        "",
        "unknown",
        "100 000 313 000 100 000",
        "000 000 312 000 100 100",
    ),
    (
        "experience",
        "2019-06 to present Linux release engineer at Coral Tint with Jenkins and Docker.",
        "linux jenkins docker",
        "experience",
        "CI/CD release gates using Helm.",
        "ci/cd helm",
        "meets",
        "100 010 332 010 210 121",
        "000 001 133 100 110 110",
    ),
    (
        "projects",
        "Campus reliability rotation, used Linux and Grafana to respond to alerts.",
        "linux grafana",
        "experience",
        "Keywords only: Python, Go, Prometheus and Kubernetes.",
        "",
        "unknown",
        "100 000 010 131 000 111",
        "000 000 000 311 000 110",
    ),
    (
        "experience",
        "2022-03 to present Linux SRE at Mint Reed with Prometheus and Go.",
        "linux prometheus go",
        "projects",
        "Deployed monitoring on K8s.",
        "kubernetes",
        "conflict",
        "100 000 001 323 021 111",
        "000 011 001 233 011 110",
    ),
    (
        "projects",
        "Open workshop platform onboarding with Git, Python and Docker.",
        "git python docker",
        "experience",
        "No Kubernetes experience.",
        "",
        "unknown",
        "001 101 210 100 310 000",
        "100 100 110 100 301 000",
    ),
    (
        "experience",
        "At North Lantern maintained the internal developer portal in Go using Helm and Kubernetes.",
        "go helm kubernetes",
        "certifications",
        "Active CKA",
        "cka",
        "meets",
        "000 000 001 010 133 000",
        "000 011 001 011 133 000",
    ),
    (
        "experience",
        "2018-01 to 2024-01 Linux systems engineer at Dusk Wheel, automated hosts in Ansible.",
        "linux ansible",
        "projects",
        "Patched DNS zones with Bash.",
        "dns bash",
        "unknown",
        "200 000 020 010 000 333",
        "001 000 101 100 000 331",
    ),
    (
        "experience",
        "Moved from physical facilities into infrastructure at Iris Wharf. Replicated Azure DNS directories.",
        "azure dns",
        "skills",
        "Terraform and Linux",
        "",
        "conflict",
        "020 000 000 000 000 201",
        "002 000 000 000 000 213",
    ),
]


def generate():
    people = []
    jobs = []
    labels = []
    spec = []
    for i, (a, b, c, d, e, f, status, g, h) in enumerate(PEOPLE):
        lines = [
            dict(section=a, text=b, reviewed=True),
            dict(section=d, text=e, reviewed=i != 17),
        ]
        if status != "unknown":
            lines.append(
                dict(
                    section="experience",
                    text="I require sponsorship."
                    if status == "conflict"
                    else "I do not need sponsorship.",
                    reviewed=True,
                )
            )
        people.append(dict(family=FAMILIES[i if i < 6 else (i - 6) // 2], lines=lines))
        grades = list(map(int, (g + h).replace(" ", "")))
        assert len(grades) == 36
        labels.append(
            dict(
                grade=grades,
                acceptable=[c.split(), f.split(), []][: len(lines)],
                sponsorship=status,
            )
        )
    for j, (name, duty, required, preferred, extra, rg, pg) in enumerate(DEV + HELD):
        lines = [
            ("You will " if j < 18 else "") + duty + ".",
            ("Required: " if j < 18 else "Must have ") + required,
            ("Preferred: " if j < 18 else "Preferred skill: ") + preferred,
        ]
        kinds = ["unknown", "required", "preferred"]
        if extra:
            lines.append(extra if ":" in extra else "Required: " + extra)
            kinds.append(
                "eligibility"
                if extra.startswith("Eligibility")
                else "preferred"
                if extra.startswith("Preferred")
                else "required"
            )
        if j in (2, 8, 15, 21, 26, 32):
            lines = lines[1:]
            kinds = kinds[1:]
        if j in (19, 23, 30):
            lines.append("Minimum qualification: Linux")
            kinds.append("required")
        jobs.append(dict(title=name, family=FAMILIES[(j % 18) // 3], lines=lines))
        spec.append(
            dict(
                kinds=kinds,
                required=rg.split(),
                preferred=pg.split(),
                eligibility="sponsorship"
                if "sponsorship" in extra
                else "unknown"
                if extra.startswith("Eligibility")
                else "not applicable",
            )
        )
    return {"people": people, "jobs": jobs}, {
        "profiles": labels,
        "roles": spec,
        "provenance": "AI-authored hybrid-v2 study labels, no human judgments",
    }


def check():
    for name, digest in json.loads((ROOT / "freeze.json").read_text()).items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Frozen input changed: " + name)


if __name__ == "__main__":
    data, labels = generate()
    blind = [
        "# Blind review · one unmarked copy per reviewer",
        "Use 0 unrelated, 1 isolated overlap, 2 credible fit with gaps, 3 strong fit. Ignore eligibility in grades. For each numbered job line record its kind and supporting resume line numbers, missing or uncertain. Record eligibility separately and explain briefly. Work independently before opening predictions or judgments.",
        "",
    ]
    for i in range(6, 18, 2):
        blind += ["## Profile " + str(i)] + [
            f"{n + 1}. {r['section']} ({'reviewed' if r['reviewed'] else 'unreviewed'}) — {r['text']}"
            for n, r in enumerate(data["people"][i]["lines"])
        ]
        for j in range(18, 36, 3):
            job = data["jobs"][j]
            blind += (
                [f"### Pair {i}/{j} · {job['title']}"]
                + [f"{n + 1}. {line}" for n, line in enumerate(job["lines"])]
                + [
                    "Grade ___  Kinds and evidence ___  Eligibility ___  Rationale ___",
                    "",
                ]
            )
    for name, obj in [("corpus", data), ("labels", labels)]:
        (ROOT / (name + ".json")).open("x").write(json.dumps(obj, indent=1) + "\n")
    (ROOT / "blind.md").open("x").write("\n".join(blind))
    files = [
        "corpus.json",
        "labels.json",
        "blind.md",
        "../../docs/PHASE_6_PLAN.md",
        "../rolematch/scoring.py",
        "../rolematch/aliases.json",
        "../rolematch/vectors.py",
    ]
    (ROOT / "freeze.json").open("x").write(
        json.dumps(
            {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in files},
            indent=2,
        )
        + "\n"
    )
