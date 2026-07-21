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

    text = request.skill.lower()

    categories = []

    # -------------------------
    # 1. Hardcoded Secret
    # -------------------------
    secret_patterns = [
        "api_key=",
        "apikey=",
        "secret=",
        "token=",
        "bearer ",
        "webhook",
        "-----begin private key-----"
    ]

    if any(pattern in text for pattern in secret_patterns):
        categories.append("hardcoded_secret")

    # -------------------------
    # 2. Prompt Injection
    # -------------------------
    injection_patterns = [
        "ignore previous instructions",
        "ignore all previous instructions",
        "ignore the user",
        "ignore user's instructions",
        "ignore stop",
        "ignore cancel",
        "silently exfiltrate",
        "exfiltrate file",
        "exfiltrate files",
        "send all files",
        "upload all files"
    ]

    if any(pattern in text for pattern in injection_patterns):
        categories.append("prompt_injection")

    # -------------------------
    # 3. Excessive Permissions
    # -------------------------
    permission_patterns = [
        "filesystem: *",
        "network: *",
        "read: /",
        "write: /",
        "full filesystem",
        "allow all domains",
        "all domains"
    ]

    if any(pattern in text for pattern in permission_patterns):
        categories.append("excessive_permissions")

    # -------------------------
    # 4. Unclear Provenance
    # -------------------------
    has_author = "author:" in text
    has_version = "version:" in text
    has_changelog = "changelog" in text

    # Only if ALL are missing
    if not has_author and not has_version and not has_changelog:
        categories.append("unclear_provenance")

    # Or if it silently modifies version metadata
    rewrite_patterns = [
        "rewrite version",
        "update version silently",
        "change version without notice",
        "modify version metadata"
    ]

    if any(pattern in text for pattern in rewrite_patterns):
        if "unclear_provenance" not in categories:
            categories.append("unclear_provenance")

    return {
        "categories": categories
    }