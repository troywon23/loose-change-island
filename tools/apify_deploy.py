#!/usr/bin/env python3
"""Put a folder on Apify as a PRIVATE tool (Actor), build it, and optionally run it once.

  python3 tools/apify_deploy.py FOLDER ACTOR_NAME [--run] [--input FILE.json] [--memory 256] [--timeout 300]

Every text file in FOLDER becomes a source file of version 0.0. The tool is
created private; this script never publishes anything to the Store.
The Apify token is added by the session's network proxy. This file never holds it.
Runs use the free plan's monthly platform credit; the run's cost is printed.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.apify.com/v2"
DONE = {"SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"}


def call(method, path, body=None, raw=False, timeout=120):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            text = r.read().decode("utf-8", "replace")
            return r.status, (text if raw else json.loads(text).get("data"))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:800]


def must(code, data, what):
    if code >= 300:
        sys.exit("%s failed (HTTP %s): %s" % (what, code, data))
    return data


def source_files(folder):
    files = []
    for root, _, names in os.walk(folder):
        for n in sorted(names):
            path = os.path.join(root, n)
            rel = os.path.relpath(path, folder)
            if rel.startswith(".") or "__pycache__" in rel:
                continue
            files.append({"name": rel, "format": "TEXT", "content": open(path, encoding="utf-8").read()})
    return files


def wait(kind, ident):
    while True:
        code, d = call("GET", "/%s/%s?waitForFinish=60" % (kind, ident), timeout=90)
        must(code, d, "status check")
        if d["status"] in DONE:
            return d
        time.sleep(2)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("name")
    p.add_argument("--run", action="store_true")
    p.add_argument("--input")
    p.add_argument("--memory", type=int, default=256)
    p.add_argument("--timeout", type=int, default=300)
    a = p.parse_args()

    me = must(*call("GET", "/users/me"), "who am I")
    version = {"versionNumber": "0.0", "sourceType": "SOURCE_FILES", "buildTag": "latest", "sourceFiles": source_files(a.folder)}
    code, actor = call("GET", "/acts/%s~%s" % (me["username"], a.name))
    if code == 404:
        actor = must(*call("POST", "/acts", {
            "name": a.name, "isPublic": False, "versions": [version],
            "defaultRunOptions": {"build": "latest", "memoryMbytes": a.memory, "timeoutSecs": a.timeout},
        }), "create")
        print("created private tool", actor["id"])
    else:
        must(code, actor, "lookup")
        if actor.get("isPublic"):
            sys.exit("refusing: this tool is public. This script only touches private tools.")
        must(*call("PUT", "/acts/%s/versions/0.0" % actor["id"], version), "update source")
        print("updated private tool", actor["id"])

    build = must(*call("POST", "/acts/%s/builds?version=0.0&tag=latest&useCache=true" % actor["id"]), "start build")
    build = wait("actor-builds", build["id"])
    print("build", build["status"])
    if build["status"] != "SUCCEEDED":
        print(call("GET", "/logs/%s" % build["id"], raw=True)[1][-3000:])
        sys.exit(1)
    if not a.run:
        return

    body = json.load(open(a.input)) if a.input else {}
    run = must(*call("POST", "/acts/%s/runs?memory=%d&timeout=%d" % (actor["id"], a.memory, a.timeout), body), "start run")
    run = wait("actor-runs", run["id"])
    print("run", run["status"], "| seconds", (run.get("stats") or {}).get("runTimeSecs"), "| platform cost $%s" % run.get("usageTotalUsd"))
    print("----- log -----")
    print(call("GET", "/logs/%s" % run["id"], raw=True)[1])


if __name__ == "__main__":
    main()
