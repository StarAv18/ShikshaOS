"""Real HTTP loopback request with local inference enabled. No cloud route."""

import http.client
import json
import re
import threading

from local_studio import server

with server(0) as s:
    threading.Thread(target=s.serve_forever, daemon=True).start()
    conn = http.client.HTTPConnection(s.authority, timeout=60)
    conn.request("GET", "/")
    token = re.search(
        rb'name="local-session" content="([0-9a-f]+)"', conn.getresponse().read()
    )[1]
    headers = {
        "Content-Type": "application/json",
        "X-Studio-Session": token,
        "Origin": "http://" + s.authority,
    }
    for q in (
        "A pendulum has a period of 2 s. Its length quadruples. What is the new period in seconds?",
        "What is the product of two and three?",
    ):
        conn.request("POST", "/ask", json.dumps({"question": q}), headers)
        r = conn.getresponse()
        assert r.status == 200, r.status
        answer = json.loads(r.read())["answer"]
        print(answer[:180])
        if "pendulum" in q:
            assert "4 s" in answer
        else:
            assert answer.startswith("Generated draft")
    conn.close()
    s.shutdown()
