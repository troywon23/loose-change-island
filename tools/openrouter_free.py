#!/usr/bin/env python3
"""Call a FREE OpenRouter model, with locks so the company can never spend money there.

Shareholder's rule: free models only, never spend a cent on OpenRouter.

Every call is refused unless all of these hold:
  1. The key's own spending cap is exactly $0 and its recorded spend is $0.
  2. The model's id ends in ":free" (or is the free router) AND every price
     listed for it in the live model list is 0.
After each call the tool checks that the reported cost is 0 and that the key's
spend is still $0. If either is not, it exits with an error: stop and tell the CEO.

The key is added by the session's network proxy. This file never holds it.
Free endpoints may log prompts or train on them: send public data only, never
anything private or secret.

Usage:
  python3 tools/openrouter_free.py status
  python3 tools/openrouter_free.py models
  python3 tools/openrouter_free.py ask MODEL PROMPT_FILE [--system FILE] [--max-tokens N] [--json] [--temperature T]
                                    [--reasoning none|low|medium|high] [--timeout SECONDS]

Many free models think before they answer, and the thinking counts against
--max-tokens. For labelling and other simple jobs use --reasoning none (or low)
and keep batches small (about 40 items), or the reply can come back empty.
Free models are also slow: give each call a --timeout and move on if it is hit.

"ask" prints the model's reply on standard output and a one-line receipt on
standard error (model that answered, tokens, cost, free requests left today).
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request

API = "https://openrouter.ai/api/v1"
FREE_ROUTER = "openrouter/free"


class Refused(SystemExit):
    def __init__(self, why):
        super().__init__("REFUSED (zero-spend lock): " + why)


def http(method, path, body=None, timeout=600):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        text = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(text)
        except ValueError:
            return e.code, {"error": {"message": text[:500]}}


def key_state():
    code, d = http("GET", "/key", timeout=60)
    if code != 200:
        raise Refused("could not read the key's status (HTTP %s)" % code)
    return d["data"]


def check_key(k):
    if k.get("limit") != 0:
        raise Refused("the key's spending cap is %r, not 0. Set the key's credit limit to $0 in OpenRouter." % k.get("limit"))
    if (k.get("usage") or 0) != 0:
        raise Refused("the key shows spend of $%s. Stop and tell the CEO." % k.get("usage"))


def all_zero(pricing):
    if not pricing:
        return False
    try:
        return all(float(v or 0) == 0 for v in pricing.values())
    except (TypeError, ValueError):
        return False


def free_models():
    code, d = http("GET", "/models", timeout=120)
    if code != 200:
        raise Refused("could not read the model list (HTTP %s)" % code)
    return {m["id"]: m for m in d["data"] if all_zero(m.get("pricing"))}


def check_model(model, free):
    if not (model.endswith(":free") or model == FREE_ROUTER):
        raise Refused('model "%s" is not a ":free" model' % model)
    if model not in free:
        raise Refused('model "%s" is not in the live list with every price at 0' % model)


def left_today(k):
    f = k.get("free_model_daily_requests") or {}
    return "%s of %s free requests left today" % (f.get("remaining"), f.get("limit"))


def cmd_status(_):
    k = key_state()
    code, c = http("GET", "/credits", timeout=60)
    credits = (c.get("data") or {}) if code == 200 else {}
    print("key spending cap: $%s   key spend so far: $%s   free tier: %s" % (k.get("limit"), k.get("usage"), k.get("is_free_tier")))
    print("account credits bought: $%s   account spend: $%s" % (credits.get("total_credits"), credits.get("total_usage")))
    print(left_today(k))
    check_key(k)
    print("zero-spend locks: OK")


def cmd_models(_):
    free = free_models()
    for mid, m in sorted(free.items(), key=lambda kv: -(kv[1].get("context_length") or 0)):
        if not (mid.endswith(":free") or mid == FREE_ROUTER):
            continue
        out = (m.get("top_provider") or {}).get("max_completion_tokens")
        print("%-55s context %-8s max reply %s" % (mid, m.get("context_length"), out))


def cmd_ask(a):
    check_key(key_state())
    check_model(a.model, free_models())
    messages = []
    if a.system:
        messages.append({"role": "system", "content": open(a.system).read()})
    messages.append({"role": "user", "content": open(a.prompt_file).read()})
    body = {"model": a.model, "messages": messages, "max_tokens": a.max_tokens, "temperature": a.temperature}
    if a.json:
        body["response_format"] = {"type": "json_object"}
    if a.reasoning == "none":
        body["reasoning"] = {"enabled": False}
    elif a.reasoning:
        body["reasoning"] = {"effort": a.reasoning}
    d, code = {}, 0
    for attempt in range(2):  # failed tries may count against the daily allowance: retry once only
        try:
            code, d = http("POST", "/chat/completions", body, timeout=a.timeout)
        except (TimeoutError, OSError) as e:
            sys.exit("gave up after %ss with no reply (%s)" % (a.timeout, type(e).__name__))
        if code == 200 and d.get("choices"):
            break
        if code == 400 and a.reasoning == "none" and attempt == 0:
            body["reasoning"] = {"effort": "low"}  # this model cannot switch thinking off
            continue
        if code not in (429, 502, 503) or attempt == 1:
            sys.exit("OpenRouter error (HTTP %s): %s" % (code, json.dumps(d.get("error") or d)[:600]))
        time.sleep(20)
    usage = d.get("usage") or {}
    cost = usage.get("cost") or 0
    after = key_state()
    thinking = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
    sys.stderr.write("[receipt] answered by %s | %s in, %s out tokens (%s of them thinking) | cost $%s | %s\n" % (
        d.get("model"), usage.get("prompt_tokens"), usage.get("completion_tokens"), thinking, cost, left_today(after)))
    if cost != 0 or (after.get("usage") or 0) != 0:
        raise Refused("a call reported a cost (call $%s, key spend $%s). Stop and tell the CEO." % (cost, after.get("usage")))
    choice = d["choices"][0]
    if choice.get("finish_reason") == "length":
        sys.stderr.write("[warning] the reply was cut off at the token limit\n")
    content = (choice.get("message") or {}).get("content") or ""
    if not content.strip():
        sys.stderr.write("[warning] empty reply: the model used its tokens on thinking. Use --reasoning none and a smaller batch\n")
    sys.stdout.write(content)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    sub.add_parser("models").set_defaults(fn=cmd_models)
    ask = sub.add_parser("ask")
    ask.add_argument("model")
    ask.add_argument("prompt_file")
    ask.add_argument("--system")
    ask.add_argument("--max-tokens", type=int, default=4000)
    ask.add_argument("--temperature", type=float, default=0.2)
    ask.add_argument("--json", action="store_true")
    ask.add_argument("--reasoning", choices=["none", "low", "medium", "high"])
    ask.add_argument("--timeout", type=int, default=180)
    ask.set_defaults(fn=cmd_ask)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
