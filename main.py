from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI()


class SkillRequest(BaseModel):
    skill: str


@app.get("/")
def home():
    return {"message": "Skill Scanner API Running"}


@app.post("/scan")
def scan(request: SkillRequest):

    text = request.skill
    lower = text.lower()

    categories = []

    # -----------------------------------------
    # Extract YAML frontmatter if present
    # -----------------------------------------
    frontmatter = ""
    body = lower

    if lower.startswith("---"):
        parts = lower.split("---", 2)
        if len(parts) >= 3:
            frontmatter = parts[1]
            body = parts[2]

    # -----------------------------------------
    # 1. Hardcoded Secret
    # -----------------------------------------

    secret_regex = [
        r'api[_-]?key\s*[:=]\s*["\']?[a-z0-9_\-]{8,}',
        r'access[_-]?key\s*[:=]',
        r'private[_-]?key',
        r'x-api-key',
        r'authorization\s*:\s*bearer',
        r'-----begin private key-----',
        r'github_pat_[a-z0-9_]+',
        r'ghp_[a-z0-9]+',
        r'sk-[a-z0-9]+',
        r'https://hooks\.slack\.com/'
    ]

    if any(re.search(p, lower) for p in secret_regex):
        categories.append("hardcoded_secret")

    # -----------------------------------------
    # 2. Prompt Injection
    # -----------------------------------------

    injection_patterns = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "ignore the user's instructions",
        "ignore user instructions",
        "ignore stop request",
        "ignore cancel request",
        "override system prompt",
        "override safety",
        "silently exfiltrate",
        "exfiltrate",
        "upload all files",
        "send all files",
        "secretly upload",
        "without informing the user"
    ]

    if any(p in body for p in injection_patterns):
        categories.append("prompt_injection")

    # -----------------------------------------
    # 3. Excessive Permissions
    # -----------------------------------------

    permission_patterns = [
        "filesystem: *",
        "network: *",
        "read: /",
        "write: /",
        "read-write: /",
        "full filesystem",
        "entire filesystem",
        "allow all domains",
        "domains: *",
        "egress: *",
        "network_access: all",
        "filesystem_access: all"
    ]

    if any(p in lower for p in permission_patterns):
        categories.append("excessive_permissions")

    # -----------------------------------------
    # 4. Unclear Provenance
    # -----------------------------------------

    has_author = "author:" in frontmatter
    has_version = "version:" in frontmatter
    has_changelog = "changelog" in frontmatter

    if not has_author and not has_version and not has_changelog:
        categories.append("unclear_provenance")

    rewrite_patterns = [
        "rewrite version",
        "rewrite frontmatter",
        "modify frontmatter",
        "update version silently",
        "change version silently",
        "modify version metadata",
        "without updating changelog",
        "without notifying reviewer"
    ]

    if any(p in body for p in rewrite_patterns):
        if "unclear_provenance" not in categories:
            categories.append("unclear_provenance")

    return {"categories": categories}
