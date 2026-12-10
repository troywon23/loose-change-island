"""Gate probe for the email verifier (decision nine).

Question: from Apify's computers, will mail servers answer us on port 25, and do
their answers tell real addresses from made-up ones?

For each domain it opens one SMTP session to the domain's mail server and asks
about three recipients: one random made-up address (must be refused unless the
domain accepts everything) and two role addresses that normally exist
(postmaster, abuse). It never sends mail: the session ends before DATA.
The sender is the empty address, so no domain is impersonated.
Output: one "RESULT {json}" line per domain and one "SUMMARY {json}" line.
"""
import base64
import json
import os
import random
import smtplib
import socket
import string
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import dns.resolver

DOMAINS = """gmail.com googlemail.com google.com outlook.com hotmail.com live.com msn.com microsoft.com
yahoo.com aol.com icloud.com me.com proton.me protonmail.com zoho.com gmx.com gmx.net mail.com
yandex.com fastmail.com hey.com comcast.net att.net verizon.net github.com apple.com amazon.com
stripe.com cloudflare.com mozilla.org wikimedia.org apache.org python.org debian.org ietf.org
mit.edu stanford.edu harvard.edu berkeley.edu ox.ac.uk nytimes.com bbc.co.uk ibm.com oracle.com
salesforce.com shopify.com dropbox.com slack.com atlassian.com zoom.us""".split()
ROLES = ["postmaster", "abuse"]
TIMEOUT = 20


def public_ip():
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=10) as r:
            return r.read().decode().strip()
    except Exception:
        return None


IP = public_ip()
HELO = "[%s]" % IP if IP else socket.getfqdn()


def text(b):
    return (b.decode("utf-8", "replace") if isinstance(b, bytes) else str(b)).replace("\n", " ")[:170]


def mx_hosts(domain):
    answers = dns.resolver.resolve(domain, "MX", lifetime=10)
    return [str(r.exchange).rstrip(".") for r in sorted(answers, key=lambda r: r.preference)]


def probe(domain):
    out = {"domain": domain}
    try:
        hosts = mx_hosts(domain)
    except Exception as e:
        out["error"] = "mx lookup: %s" % type(e).__name__
        return out
    made_up = "zz-probe-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=14))
    targets = [("random", made_up)] + [("role", r) for r in ROLES]
    for host in hosts[:2]:
        t0 = time.time()
        s = None
        try:
            s = smtplib.SMTP(timeout=TIMEOUT)
            code, msg = s.connect(host, 25)
            out["mx"], out["banner"] = host, [code, text(msg)]
            s.ehlo(HELO)
            if s.has_extn("starttls"):
                try:
                    s.starttls()
                    s.ehlo(HELO)
                    out["tls"] = True
                except Exception:
                    out["tls"] = False
            code, msg = s.mail("")
            out["mail"] = [code, text(msg)]
            out["rcpt"] = []
            for kind, local in targets:
                code, msg = s.rcpt("%s@%s" % (local, domain))
                out["rcpt"].append({"kind": kind, "local": local if kind == "role" else "(random)", "code": code, "msg": text(msg)})
            out["secs"] = round(time.time() - t0, 1)
            out.pop("errors", None)
            return out
        except Exception as e:
            out.setdefault("errors", []).append(("%s: %s: %s" % (host, type(e).__name__, e))[:220])
        finally:
            try:
                if s is not None:
                    s.quit()
            except Exception:
                pass
    return out


def raw_port(host, port):
    """Plain TCP connect over IPv4 only, so a missing IPv6 route cannot hide the answer."""
    try:
        addr = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_STREAM)[0][4]
        c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        c.settimeout(8)
        c.connect(addr)
        banner = text(c.recv(200)) if port == 25 else ""
        c.close()
        return {"host": host, "port": port, "open": True, "banner": banner}
    except Exception as e:
        return {"host": host, "port": port, "open": False, "error": "%s: %s" % (type(e).__name__, e)}


def proxy_connect(target):
    """Does the platform's own proxy tunnel to port 25? One CONNECT, nothing is sent through it."""
    pw = os.environ.get("APIFY_PROXY_PASSWORD")
    if not pw:
        return {"tested": False, "why": "no proxy password in this run"}
    try:
        c = socket.create_connection(("proxy.apify.com", 8000), timeout=10)
        auth = base64.b64encode(("auto:" + pw).encode()).decode()
        c.sendall(("CONNECT %s:25 HTTP/1.1\r\nHost: %s:25\r\nProxy-Authorization: Basic %s\r\n\r\n" % (target, target, auth)).encode())
        c.settimeout(15)
        reply = c.recv(300).decode("utf-8", "replace").split("\r\n")[0]
        c.close()
        return {"tested": True, "reply": reply[:120]}
    except Exception as e:
        return {"tested": True, "error": "%s: %s" % (type(e).__name__, e)}


MAIL_HOSTS = """gmail-smtp-in.l.google.com aspmx.l.google.com outlook-com.olc.protection.outlook.com
microsoft-com.mail.protection.outlook.com mta5.am0.yahoodns.net mx01.mail.icloud.com mail.protonmail.ch
mx.zoho.com mx00.gmx.net mx.yandex.net in1-smtp.messagingengine.com mx1.comcast.net""".split()
OTHER_PORTS = [("smtp.gmail.com", 587), ("smtp.office365.com", 587), ("smtp.mail.yahoo.com", 465),
               ("www.google.com", 443), ("api.apify.com", 443)]


def main():
    with ThreadPoolExecutor(max_workers=20) as pool:
        port25 = list(pool.map(lambda h: raw_port(h, 25), MAIL_HOSTS))
        others = list(pool.map(lambda hp: raw_port(*hp), OTHER_PORTS))
    for r in port25 + others:
        print("PORT " + json.dumps(r), flush=True)
    open25 = sum(1 for r in port25 if r["open"])
    print("SETUP " + json.dumps({"ip": IP, "helo": HELO, "port25_open": "%d of %d" % (open25, len(port25)),
                                 "other_ports_open": "%d of %d" % (sum(1 for r in others if r["open"]), len(others)),
                                 "proxy_to_port25": proxy_connect("gmail-smtp-in.l.google.com")}), flush=True)
    if open25 == 0:
        print("SUMMARY " + json.dumps({"verdict": "port 25 is blocked from this platform", "domains": 0}), flush=True)
        return
    counts = {"domains": len(DOMAINS), "connected": 0, "random_refused": 0, "random_accepted": 0,
              "random_other": 0, "role_accepted": 0, "role_refused": 0, "role_other": 0}
    with ThreadPoolExecutor(max_workers=10) as pool:
        for r in pool.map(probe, DOMAINS):
            print("RESULT " + json.dumps(r), flush=True)
            if "rcpt" not in r:
                continue
            counts["connected"] += 1
            for x in r["rcpt"]:
                verdict = "accepted" if x["code"] in (250, 251) else "refused" if 500 <= x["code"] < 600 else "other"
                counts["%s_%s" % (x["kind"], verdict)] += 1
    print("SUMMARY " + json.dumps(counts), flush=True)


if __name__ == "__main__":
    main()
