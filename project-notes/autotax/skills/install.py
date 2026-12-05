#!/usr/bin/env python3
"""Install only reviewed, pinned skill folders into an explicit workspace."""
import argparse, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "upstream-lock.json").read_text(encoding="utf-8"))
CUSTOM = sorted((ROOT / "custom").iterdir())
ALLOWED = {"openai/skills", "cloudflare/skills", "supabase/agent-skills"}
def git(cwd, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.check_output(["git", "-c", "core.hooksPath="+os.devnull, "-C", str(cwd), *args], env=env, text=True).strip()
def inventory(path):
    items = {}
    for p in sorted(path.rglob("*")):
        if p.is_symlink():
            raise ValueError("symlink refused: "+str(p))
        if p.is_file():
            items[str(p.relative_to(path))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return items
def install(src, dest):
    if not (src / "SKILL.md").is_file():
        raise ValueError("missing SKILL.md")
    expected = inventory(src)
    if dest.exists() or dest.is_symlink():
        if dest.is_symlink() or not dest.is_dir():
            raise ValueError("destination conflict; not overwritten")
        if inventory(dest) == expected:
            return "ALREADY_PRESENT"
        raise ValueError("different existing skill; not overwritten")
    with tempfile.TemporaryDirectory(prefix=".autotax-", dir=dest.parent) as tmp:
        stage = pathlib.Path(tmp) / "skill"
        shutil.copytree(src, stage)
        if inventory(stage) != expected:
            raise ValueError("copy verification failed")
        if dest.exists() or dest.is_symlink():
            raise ValueError("destination appeared; not overwritten")
        stage.rename(dest)
    if inventory(dest) != expected:
        raise ValueError("readback mismatch")
    return "INSTALLED"
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True, type=pathlib.Path)
    ap.add_argument("--custom-only", action="store_true")
    ap.add_argument("--client", choices=("codex", "claude-code"), default="codex",
                    help="Select project skill directory; default preserves Codex behavior")
    args=ap.parse_args()
    workspace=args.workspace.resolve(strict=True)
    if not workspace.is_dir():
        raise ValueError("workspace must be a directory")
    target=workspace / (".claude" if args.client == "claude-code" else ".agents") / "skills"
    if any(p.is_symlink() for p in [target.parent,target]):
        raise ValueError("symlink destination refused")
    target.mkdir(parents=True, exist_ok=True)
    report={}
    for src in CUSTOM:
        try: report[src.name]=install(src,target/src.name)
        except Exception as exc: report[src.name]="BLOCKED: "+str(exc)
    if not args.custom_only:
        with tempfile.TemporaryDirectory(prefix="autotax-upstream-") as temp:
            repos={}
            for spec in LOCK["sources"]:
                name=spec["name"]
                try:
                    repo, ref=spec["repo"], spec["ref"]
                    if repo not in ALLOWED or len(ref)!=40:
                        raise ValueError("unapproved source")
                    key=(repo,ref)
                    if key not in repos:
                        work=pathlib.Path(temp)/str(len(repos))
                        work.mkdir()
                        git(work,"init","-q")
                        git(work,"remote","add","origin","https://github.com/"+repo+".git")
                        git(work,"fetch","--depth=1","origin",ref)
                        if git(work,"rev-parse","FETCH_HEAD")!=ref:
                            raise ValueError("commit mismatch")
                        git(work,"checkout","--quiet","--detach",ref)
                        repos[key]=work
                    work=repos[key]
                    if git(work,"rev-parse",ref+":"+spec["path"]+"/SKILL.md")!=spec["blob"]:
                        raise ValueError("SKILL.md blob mismatch")
                    source=work/spec["path"]
                    inventory(source)
                    with tempfile.TemporaryDirectory() as copy:
                        src=pathlib.Path(copy)/name
                        shutil.copytree(source,src)
                        if spec.get("license"):
                            shutil.copy2(work/spec["license"],src/"LICENSE")
                        report[name]=install(src,target/name)
                except Exception as exc:
                    report[name]="BLOCKED: "+str(exc)
    print(json.dumps({"target":str(target),"skills":report},ensure_ascii=False,indent=2))
    return 1 if any(s.startswith("BLOCKED") for s in report.values()) else 0
if __name__=="__main__":
    sys.exit(main())
