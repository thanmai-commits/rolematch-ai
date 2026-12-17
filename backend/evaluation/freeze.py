"""Authoring history of v1. Print a candidate dataset, never rewrite the frozen file."""

import json

roles = ["cloud", "backend", "devops", "sre", "platform", "infra"]
# Each profile has two source lines and a manually assigned concept set per line.
profiles = [
    (
        "Senior Cloud Engineer 2020-01 to 2025-12. Built private networks on Amazon Web Services.",
        "Provisioned subnets using Terraform and Python.",
        "aws",
        "terraform python",
    ),
    (
        "Backend Engineer. Implemented checkout services in Java and SQL.",
        "Reduced request latency with Redis. No JavaScript experience.",
        "java sql",
        "redis",
    ),
    (
        "Junior DevOps Engineer 2025-01 to 2025-08. Built Docker images.",
        "Automated releases with GitHub Actions and Bash.",
        "docker",
        "actions bash",
    ),
    (
        "Site Reliability Engineer. Investigated Linux production incidents.",
        "Established alerts and error budgets in Prometheus using Python.",
        "linux",
        "prometheus python",
    ),
    (
        "Platform Engineer. Shipped a Kubernetes developer portal in Go.",
        "Standardized container deployment with Helm and Docker. No CKA certification.",
        "kubernetes go",
        "helm docker",
    ),
    (
        "Infrastructure Engineer. Operated Linux routers with Ansible.",
        "Automated DNS changes using Bash. I require sponsorship.",
        "linux ansible",
        "dns bash",
    ),
    (
        "2021-02 to 2026-06 | Cloud infrastructure: migrated workloads to Azure using IaC with Terraform.",
        "Managed Linux virtual networks. Objective: learn AWS.",
        "azure terraform",
        "linux",
    ),
    (
        "Junior Backend Developer | Wrote Python APIs with PostgreSQL.",
        "Containerized services in Docker. I do not need sponsorship.",
        "python sql",
        "docker",
    ),
    (
        "Release engineer | Designed continuous delivery pipelines on Jenkins and K8s.",
        "Used Terraform to deploy to AWS. No professional Java experience.",
        "jenkins kubernetes",
        "terraform aws",
    ),
    (
        "Senior SRE 2018-05 to 2025-05 | Built on-call tooling in Golang on Linux.",
        "Instrumented availability with Prometheus and Grafana.",
        "go linux",
        "prometheus grafana",
    ),
    (
        "Developer platform | Authored Python operators for Kubernetes.",
        "Created self-service environments using Helm and GitHub Actions.",
        "python kubernetes",
        "helm actions",
    ),
    (
        "Network operations | Automated DNS and Linux host maintenance with Ansible.",
        "Authored Python tools. Keywords only: Java, Redis, AWS.",
        "dns linux ansible",
        "python",
    ),
]
# Role, title, duty, required literal, acceptable concepts, preferred, grades for all 12.
jobs = [
    (
        0,
        "Cloud Engineer",
        "Provision virtual networks",
        "AWS",
        "aws",
        "Terraform",
        "301100201001",
    ),
    (
        1,
        "Backend Engineer",
        "Optimize checkout transactions",
        "Java",
        "java",
        "SQL",
        "030000010001",
    ),
    (
        2,
        "DevOps Engineer",
        "Publish images through a release pipeline",
        "Docker",
        "docker",
        "Bash",
        "003121022010",
    ),
    (
        3,
        "SRE",
        "Reduce outage response time",
        "Linux",
        "linux",
        "Prometheus",
        "110302101302",
    ),
    (
        4,
        "Platform Engineer",
        "Build tools for internal developers",
        "Kubernetes",
        "kubernetes",
        "Helm",
        "001130012130",
    ),
    (
        5,
        "Infrastructure Engineer",
        "Configure network hosts",
        "Ansible",
        "ansible",
        "DNS",
        "100103100003",
    ),
    (
        0,
        "Senior Cloud Engineer",
        "Automate subnet provisioning",
        "Terraform or AWS",
        "terraform aws",
        "Python",
        "300100302011",
    ),
    (
        1,
        "Backend Developer",
        "Deliver transactional services",
        "SQL",
        "sql",
        "Redis",
        "030000030000",
    ),
    (
        2,
        "Release Engineer",
        "Automate continuous delivery",
        "GitHub Actions",
        "actions",
        "Docker",
        "003020012020",
    ),
    (
        3,
        "Reliability Engineer",
        "Maintain alert policies",
        "Prometheus",
        "prometheus",
        "Python",
        "100301000302",
    ),
    (
        4,
        "Platform Engineer",
        "Manage cluster packaging",
        "Helm",
        "helm",
        "Docker",
        "001030002030",
    ),
    (
        5,
        "Infrastructure Engineer",
        "Maintain DNS services",
        "Linux",
        "linux",
        "Bash",
        "101203100103",
    ),
    (
        0,
        "Cloud Operations",
        "Build cloud deployment automation",
        "Azure or AWS",
        "azure aws",
        "Linux",
        "300101302001",
    ),
    (
        1,
        "Software Engineer",
        "Build a browser user interface",
        "JavaScript",
        "javascript",
        "SQL",
        "010000010000",
    ),
    (
        2,
        "DevOps Engineer",
        "Ship cluster releases",
        "Kubernetes",
        "kubernetes",
        "Jenkins",
        "002020003120",
    ),
    (
        3,
        "Senior SRE",
        "Own on-call escalation and service health",
        "Prometheus",
        "prometheus",
        "Grafana",
        "100301000301",
    ),
    (
        1,
        "Backend SWE",
        "Serve customer requests with relational data",
        "Python",
        "python",
        "SQL",
        "120100030012",
    ),
    (
        5,
        "Network Operations",
        "Maintain name resolution across sites",
        "DNS",
        "dns",
        "Ansible",
        "100103100003",
    ),
    (
        4,
        "Developer Platform",
        "Create reusable application environments",
        "K8s",
        "kubernetes",
        "Python",
        "101120012130",
    ),
    (
        0,
        "Cloud Infrastructure SWE",
        "Transition enterprise infrastructure into hosted networks",
        "Azure",
        "azure",
        "Terraform",
        "200000301000",
    ),
    (
        2,
        "Build Engineer",
        "Orchestrate build and deploy tasks",
        "Jenkins",
        "jenkins",
        "Terraform",
        "102010003010",
    ),
    (
        1,
        "Backend Developer",
        "Develop a cache for payment requests",
        "Redis",
        "redis",
        "Java",
        "030000020000",
    ),
    (
        3,
        "Reliability Engineer",
        "Implement observability dashboards",
        "Grafana or Prometheus",
        "grafana prometheus",
        "Linux",
        "000300000301",
    ),
    (
        4,
        "Cluster Platform",
        "Run a certified container operations team",
        "CKA",
        "cka",
        "Helm",
        "000020001020",
    ),
    (
        5,
        "Systems Engineer",
        "Manage a fleet of Unix machines",
        "Ansible",
        "ansible",
        "Python",
        "100103100103",
    ),
    (
        0,
        "Cloud Engineer",
        "Construct managed compute environments",
        "AWS or Azure",
        "aws azure",
        "Terraform",
        "300100303001",
    ),
    (
        2,
        "Delivery Engineer",
        "Provide automated checks for code changes",
        "GitHub Actions",
        "actions",
        "Kubernetes",
        "002010002030",
    ),
    (
        3,
        "Site Reliability Engineer",
        "Program incident response utilities",
        "Golang",
        "go",
        "Linux",
        "010220000301",
    ),
    (
        4,
        "Platform SWE",
        "Develop an orchestration control plane",
        "Go or Python",
        "go python",
        "Kubernetes",
        "110120011230",
    ),
    (
        5,
        "Network Engineer",
        "Administer routing and server estates",
        "Linux",
        "linux",
        "DNS",
        "100103200203",
    ),
]


def build():
    resumes = []
    for i, (a, b, x, y) in enumerate(profiles):
        resumes.append(
            dict(
                role=roles[i % 6],
                split="dev" if i < 6 else "holdout",
                lines=[a, b],
                support=[x.split(), y.split()],
            )
        )
    postings = []
    for i, (r, title, duty, must, concepts, preferred, grades) in enumerate(jobs):
        dev = i < 15
        lines = [
            ("Responsibilities: " if dev else "You will ") + duty,
            ("Required: " if dev else "Must have ") + must,
            ("Preferred: " if dev else "Preferred skill: ") + preferred,
        ]
        labels = ["duty", "required", "preferred"]
        if i in (0, 19):
            lines.append("Required: 5 years of experience with AWS")
            labels.append("experience")
        if i in (5, 16):
            lines.append("Eligibility: No sponsorship available")
            labels.append("eligibility")
        if i in (2, 17):
            lines.append("Maybe Java would be useful")
            labels.append("unknown")
        pref = {"GitHub Actions": "actions"}.get(preferred, preferred.lower())
        postings.append(
            dict(
                role=roles[r],
                split="dev" if dev else "holdout",
                title=title,
                lines=lines,
                labels=labels,
                groups=[concepts.split(), [pref]],
                grades=list(map(int, grades)),
            )
        )
    return {
        "version": 1,
        "provenance": "AI-authored provisional labels, zero independent reviewers",
        "profiles": resumes,
        "jobs": postings,
    }


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
