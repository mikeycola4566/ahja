import sys, os, json, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import Decrypted
Decrypted.LOGIN_HOST = "loginbp.freefireind.in"

from Decrypted import (
    guest_token, build_login_payload, major_login,
    get_server_time, LANG, CLIENT_VERSION
)

def make_jwt(uid, password, region="IND"):
    sync_ts, sync_time_str = get_server_time()
    tok = guest_token(uid, password)
    if not tok:
        print(f"  [FAIL] guest_token for {uid}")
        return None
    payload = build_login_payload(
        tok["access_token"], tok["open_id"], sync_time_str, region
    )
    res = major_login(payload, sync_ts)
    if res and res.get("jwt_token"):
        return {
            "uid": str(uid),
            "password": password,
            "token": res["jwt_token"],
            "server_url": res.get("server_url"),
            "region": res.get("region"),
            "account_id": res.get("account_id"),
        }
    print(f"  [FAIL] major_login for {uid}")
    return None

if __name__ == "__main__":
    src = "account_ind.txt"
    if not os.path.exists(src):
        src = "../M/account_ind.txt"

    accounts = []
    with open(src, "r", encoding="utf-8") as f:
        for l in f:
            l = l.strip()
            if not l or l.startswith("#") or ":" not in l:
                continue
            uid, pw = l.split(":", 1)
            accounts.append((uid.strip(), pw.strip()))

    print(f"Total accounts: {len(accounts)}")
    out = []
    for i, (uid, pw) in enumerate(accounts):
        print(f"[{i+1}/{len(accounts)}] {uid}", end=" -> ", flush=True)
        r = make_jwt(uid, pw, "IND")
        if r:
            print("OK")
            out.append(r)
        if (i + 1) % 5 == 0:
            json.dump(out, open("fresh_tokens.json", "w"), indent=2)

    json.dump(out, open("fresh_tokens.json", "w"), indent=2)
    print(f"\nDone. {len(out)}/{len(accounts)} tokens saved to fresh_tokens.json")