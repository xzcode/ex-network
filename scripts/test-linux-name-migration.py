#!/usr/bin/env python3
"""Exercise the real old/new Debian packages on a disposable GitHub runner."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

OLD, NEW = "network-ex", "ex-network"
assert sys.platform == "linux"
assert os.environ.get("GITHUB_ACTIONS") == "true"
assert os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
assert os.environ.get("GITHUB_REPOSITORY") == "xzcode/ex-network"
assert os.environ.get("GITHUB_REF") == "refs/heads/master"

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def run(*args):
    subprocess.run(args, check=True, timeout=240)

def out(*args):
    return subprocess.check_output(args, text=True, timeout=30).strip()

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def package(root, name):
    root = root.resolve(strict=True)
    checks = {}
    for line in (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"([a-fA-F0-9]{64})  (.+)", line)
        require(m, "Invalid manifest")
        sha, relative = m.groups()
        p = root / relative
        require(not Path(relative).is_absolute() and ".." not in Path(relative).parts
                and p.resolve().is_relative_to(root) and p.is_file()
                and not p.is_symlink() and digest(p) == sha.lower(), "Manifest mismatch")
        require(relative not in checks, "Duplicate checksum")
        checks[relative] = sha.lower()
    files = list(root.glob("*.deb"))
    require(len(files) == 1 and files[0].name in checks, "Expected one verified DEB")
    deb = files[0]
    require(out("dpkg-deb", "-f", str(deb), "Package") == name, "Unexpected DEB name")
    require("network-ex-agent" in checks, "Missing verified sidecar")
    # No service provisioning is part of desktop package migration.
    members = out("dpkg-deb", "-c", str(deb))
    require(not any(p in members for p in ("./etc/systemd/", "./usr/lib/systemd/", "./lib/systemd/")),
            "Unexpected service payload")
    return deb, checks["network-ex-agent"]

def installed(name):
    p = subprocess.run(["dpkg-query", "-W", "-f=${db:Status-Status}", name],
                       capture_output=True, text=True, timeout=15)
    return p.returncode == 0 and p.stdout.strip() == "installed"

def verify_installed(name, sidecar):
    require(installed(name), "Expected package not installed")
    files = set(out("dpkg-query", "-L", name).splitlines())
    require("/usr/bin/network-ex" in files and "/usr/bin/network-ex-agent" in files,
            "Legacy executable/sidecar identities changed")
    require(Path("/usr/bin/network-ex").is_file()
            and digest(Path("/usr/bin/network-ex-agent")) == sidecar, "Installed sidecar mismatch")

def apt(*args):
    run("sudo", "env", "DEBIAN_FRONTEND=noninteractive", "apt-get", "-y", *args)

def main():
    require(len(sys.argv) == 4, "legacy, current and evidence paths required")
    old, old_agent = package(Path(sys.argv[1]), OLD)
    new, new_agent = package(Path(sys.argv[2]), NEW)
    report_path = Path(sys.argv[3])
    report_path.parent.mkdir(parents=True, exist_ok=True)
    for field in ("Conflicts", "Replaces", "Provides"):
        values = out("dpkg-deb", "-f", str(new), field).split(",")
        require(OLD in [v.strip() for v in values], "Missing package transition field " + field)
    require(not installed(OLD) and not installed(NEW), "Runner already contains a product package")
    report = {"schema":"ex-network.deb-name-migration.v1", "legacyRun":45791414659,
              "legacySha256":digest(old), "newSha256":digest(new), "passed":False}
    marker = uuid.uuid4().hex
    sentinels = []
    try:
        apt("install", str(old))
        verify_installed(OLD, old_agent)
        report["legacyInstalled"] = True
        for folder in (Path.home()/".config", Path.home()/".local/share"):
            p = folder / "com.xzcode.networkex" / ("naming-ci-"+marker+".txt")
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("x",encoding="ascii") as stream:
                stream.write(marker)
            sentinels.append(p)
        def preserved():
            return all(p.is_file() and p.read_text(encoding="ascii")==marker for p in sentinels)
        apt("install", str(new))
        verify_installed(NEW, new_agent)
        require(not installed(OLD), "Both package identities remain installed")
        require(preserved(), "User state sentinel changed during package transition")
        report["aptReplacedLegacy"] = True
        report["dataPreserved"] = True
        apt("remove", NEW)
        require(not installed(NEW) and not installed(OLD) and preserved(), "Removal damaged state or left packages")
        report["uninstallPreservedData"] = True
        report["passed"] = True
    finally:
        try:
            for name in (NEW, OLD):
                if installed(name):
                    apt("remove", name)
        finally:
            for p in sentinels:
                p.unlink(missing_ok=True)
            report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
            print(json.dumps(report,indent=2),flush=True)
    require(report["passed"], "Native DEB migration gate failed")

if __name__ == "__main__":
    main()
