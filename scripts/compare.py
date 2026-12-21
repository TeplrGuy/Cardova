"""Compare planted review findings across local, GitHub, and Azure DevOps."""

import argparse
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent


def git_show(path):
    result = subprocess.run(
        ["git", "show", f"demo/answers:{path}"],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=True,
    )
    return result.stdout


def parse_answer_key(markdown):
    items = []
    current = None
    for line in markdown.splitlines():
        match = re.match(r"^##\s+(S\d+)\b", line)
        if match:
            current = match.group(1)
            continue
        match = re.match(r"^-\s+\[([^\]]+)\]\s+(.+)$", line)
        if match and current:
            label, rest = match.groups()
            fields = dict(
                re.findall(r"(file|lines|category|severity|keywords)=([^\|]+)", rest)
            )
            items.append(
                {
                    "scenario": current,
                    "item": label,
                    "file": fields.get("file", "").strip(),
                    "lines": tuple(
                        int(v)
                        for v in re.findall(r"\d+", fields.get("lines", ""))
                    ),
                    "category": fields.get("category", "").strip(),
                    "severity": fields.get("severity", "").strip(),
                    "keywords": [
                        v.strip().lower()
                        for v in fields.get("keywords", "").split(",")
                        if v.strip()
                    ],
                    "expected": rest,
                }
            )
    return items


def load_json(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = []
        for line_number, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    data.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path}:{line_number}: invalid JSON finding") from exc
    if isinstance(data, dict):
        data = data.get("findings", [data])
    if not isinstance(data, list) or not all(isinstance(item, (dict, str)) for item in data):
        raise ValueError(f"{path}: expected a list of findings or JSON lines")
    return data


def github_findings(pr):
    if not pr:
        return []
    result = subprocess.run(
        [
            "gh",
            "api",
            f"repos/TeplrGuy/Cardova/pulls/{pr}/comments",
            "--paginate",
        ],
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(result.stdout)


def ado_findings(pr):
    if not pr:
        return []
    base = [
        "--org",
        "https://dev.azure.com/contoso-uni",
        "--project",
        "Cardova",
    ]
    pr_data = json.loads(
        subprocess.run(
            ["az", "repos", "pr", "show", "--id", str(pr), *base, "-o", "json"],
            text=True,
            capture_output=True,
            check=True,
        ).stdout
    )
    repo_id = pr_data["repository"]["id"]
    url = (
        f"https://dev.azure.com/contoso-uni/Cardova/_apis/git/repositories/"
        f"{repo_id}/pullRequests/{pr}/threads?api-version=7.1"
    )
    result = subprocess.run(
        ["az", "rest", "--method", "get", "--url", url],
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(result.stdout).get("value", [])


def finding_text(finding):
    if isinstance(finding, str):
        return finding
    return " ".join(
        str(finding.get(key, ""))
        for key in ("body", "content", "message", "text", "description", "claim")
        if finding.get(key)
    )


def finding_file(finding):
    if not isinstance(finding, dict):
        return ""
    if "path" in finding:
        return finding["path"]
    if "file" in finding:
        return finding["file"]
    thread_context = finding.get("threadContext", {})
    return thread_context.get("filePath", "").lstrip("/") or ""


def finding_line(finding):
    if not isinstance(finding, dict):
        return None
    if "line" in finding:
        return finding.get("line")
    if "original_line" in finding:
        return finding.get("original_line")
    thread_context = finding.get("threadContext", {})
    return thread_context.get("rightFileStart", {}).get("line")


def matched(item, findings):
    matches = []
    for finding in findings:
        text = finding_text(finding).lower()
        path = finding_file(finding).replace("\\", "/").lower()
        line = finding_line(finding)
        file_match = not item["file"] or item["file"].lower() in path
        line_match = True
        if item["lines"] and isinstance(line, int):
            low = item["lines"][0] - 3
            high = item["lines"][-1] + 3
            line_match = low <= line <= high
        keyword_match = not item["keywords"] or any(
            keyword in text for keyword in item["keywords"]
        )
        if file_match and line_match and keyword_match:
            matches.append(finding)
    return matches


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario_id")
    parser.add_argument("--local")
    parser.add_argument("--github")
    parser.add_argument("--ado")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()

    items = [
        item
        for item in parse_answer_key(git_show("docs/PLANTED-SCENARIOS.md"))
        if item["scenario"] == args.scenario_id
    ]
    local = load_json(args.local) if args.local else None
    github = github_findings(args.github) if args.github else None
    ado = ado_findings(args.ado) if args.ado else None

    def result(item, findings):
        if findings is None:
            return "N/A"
        return "YES" if matched(item, findings) else "NO"

    def escapes(findings):
        if findings is None:
            return "N/A"
        return str(sum(not matched(item, findings) for item in items))

    rows = []
    for item in items:
        rows.append(
            [
                f"{item['item']} ({item['severity']})",
                result(item, local),
                result(item, github),
                result(item, ado),
            ]
        )

    widths = [max(len(row[i]) for row in [["Planted item", "Local", "GitHub", "Azure DevOps"]] + rows) for i in range(4)]
    header = ["Planted item", "Local", "GitHub", "Azure DevOps"]
    table = "| " + " | ".join(header[i].ljust(widths[i]) for i in range(4)) + " |\n"
    table += "|-" + "-|-".join("-" * widths[i] for i in range(4)) + "-|\n"
    for row in rows:
        table += "| " + " | ".join(row[i].ljust(widths[i]) for i in range(4)) + " |\n"
    table += (
        f"\nEscape count per surface: "
        f"Local={escapes(local)}, "
        f"GitHub={escapes(github)}, "
        f"Azure DevOps={escapes(ado)}"
    )

    print(table)
    if args.markdown:
        out = ROOT / "out"
        out.mkdir(exist_ok=True)
        (out / f"compare-{args.scenario_id}.md").write_text(
            table + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
