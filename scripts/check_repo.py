# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
required = ["README.md", "CLAUDE.md", "docs/index.md", "docs/08-agents.md", "LICENSE.md"]
for name in required:
    if not (ROOT / name).is_file():
        errors.append(f"Fichier absent: {name}")
claude = ROOT / "CLAUDE.md"
if claude.is_file() and len(claude.read_text().splitlines()) > 35:
    errors.append("CLAUDE.md trop long : extraire les sujets dans docs/")
agents = list((ROOT / ".claude/agents").glob("*.md"))
names = set()
for p in agents:
    s = p.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", s, re.S)
    if not m:
        errors.append(f"Frontmatter absent: {p.name}")
        continue
    n = re.search(r"^name: ([a-z0-9-]+)$", m.group(1), re.M)
    d = re.search(r"^description: .+", m.group(1), re.M)
    if not n or not d or n.group(1) != p.stem:
        errors.append(f"Frontmatter invalide: {p.name}")
    elif n.group(1) in names:
        errors.append(f"Agent dupliqué: {p.name}")
    else:
        names.add(n.group(1))
    if (ROOT / "docs/08-agents.md").is_file() and f"../.claude/agents/{p.name}" not in (ROOT / "docs/08-agents.md").read_text():
        errors.append(f"Agent non indexé: {p.name}")
if len(agents) < 10:
    errors.append("Registre d'agents incomplet")
for p in ROOT.rglob("*.md"):
    if ".git" in p.parts:
        continue
    for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", p.read_text()):
        if "://" in target or target.startswith(("#", "mailto:")):
            continue
        path = target.split("#", 1)[0]
        if path and not (p.parent / path).exists():
            errors.append(f"Lien local invalide: {p.relative_to(ROOT)} -> {path}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK : {len(agents)} agents, CLAUDE.md concis et liens locaux valides. Contrôle documentaire uniquement.")
