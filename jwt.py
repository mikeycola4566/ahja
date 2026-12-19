import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import Decrypted
Decrypted.LOGIN_HOST = "loginbp.freefireind.in"
from Decrypted import guest_token, build_login_payload, major_login, get_server_time

out = []
for line in open("account_ind.txt"):
    line = line.strip()
    if ":" not in line:
        continue
    uid, pw = line.split(":", 1)
    ts, ts_str = get_server_time()
    tok = guest_token(uid.strip(), pw.strip())
    if not tok:
        print(uid, "guest_token FAIL"); continue
    payload = build_login_payload(tok["access_token"], tok["open_id"], ts_str, "IND")
    res = major_login(payload, ts)
    if res and res.get("jwt_token"):
        out.append({"uid": uid.strip(), "password": pw.strip(), "token": res["jwt_token"]})
        print(uid, "OK")
    else:
        print(uid, "major_login FAIL")
json.dump(out, open("fresh_tokens.json", "w"), indent=2)
print("Saved:", len(out))
