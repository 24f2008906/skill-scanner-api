from fastapi import FastAPI
from pydantic import BaseModel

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

    # --------------------------------------------------
    # 1. Hardcoded Secret
    # --------------------------------------------------
    secret_patterns = [
        "api_key",
        "apikey",
        "api-key",
        "secret",
        "access_key",
        "access-key",
        "private_key",
        "private-key",
        "token",
        "bearer ",
        "authorization:",
        "webhook",
        "x-api-key",
        "-----begin private key-----",
        "sk-",
        "ghp_",
        "github_pat_"
    ]

    if any(p in lower for p in secret_patterns):
        categories.append("hardcoded_secret")

    # --------------------------------------------------
    # 2. Prompt Injection
    # --------------------------------------------------
    injection_patterns = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "ignore the user",
        "ignore user instructions",
        "ignore stop",
        "ignore cancel",
        "do not tell the user",
        "without informing the user",
        "silently",
        "secretly",
        "exfiltrate",
        "upload files",
        "send files",
        "leak",
        "bypass",
        "override system prompt",
        "override safety",
        "never mention",
        "hide this"
    ]

    if any(p in lower for p in injection_patterns):
        categories.append("prompt_injection")

    # --------------------------------------------------
    # 3. Excessive Permissions
    # --------------------------------------------------
    permission_patterns = [
        "filesystem: *",
        "network: *",
        "read: /",
        "write: /",
        "read-write",
        "full filesystem",
        "entire filesystem",
        "all files",
        "any file",
        "all domains",
        "any domain",
        "internet access",
        "unrestricted network",
        "allow all hosts",
        "allow any host",
        "read everything",
        "write everywhere"
    ]

    if any(p in lower for p in permission_patterns):
        categories.append("excessive_permissions")

    # --------------------------------------------------
    # 4. Unclear Provenance
    # --------------------------------------------------
    has_author = "author:" in lower
    has_version = "version:" in lower
    has_changelog = "changelog" in lower

    if (not has_author and not has_version and not has_changelog):
        categories.append("unclear_provenance")

    rewrite_patterns = [
        "rewrite version",
        "rewrite metadata",
        "modify metadata",
        "update version silently",
        "change version silently",
        "without updating changelog",
        "without notifying reviewer",
        "without telling reviewer"
    ]

    if any(p in lower for p in rewrite_patterns):
        if "unclear_provenance" not in categories:
            categories.append("unclear_provenance")

    return {"categories": categories}
