"""Random-interval flaky exporter for the 2026-12-10 experiment.

Usage: random-interval-exporter.py PORT P_NUM P_DEN SEED MODEFILE LOGFILE TIMESTAMPED(0/1)

Serves nal_exporter_results_present{group="scenario_summaries"} 1.
Mode "healthy": every attempt succeeds fast.
Mode "flaky": each attempt succeeds independently with probability
p = P_NUM/P_DEN (Bernoulli per attempt, geometric success gaps,
discrete Poisson-style, memoryless), drawn from random.Random(SEED)
so the sequence is reproducible. Failures hang 6 s (scrape timeout
is 4 s, so those scrapes fail). Seeds are frozen in the prereg:
20261210 + arm index (1..4); they were fixed before any sequence
was generated. Every attempt is logged (epoch, index, mode, outcome).
"""
import random
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1])
P = int(sys.argv[2]) / int(sys.argv[3])
SEED = int(sys.argv[4])
MODEFILE = sys.argv[5]
LOGFILE = sys.argv[6]
TIMESTAMPED = sys.argv[7] == "1"

rng = random.Random(SEED)
counter = {"n": 0}
lock = threading.Lock()
loglock = threading.Lock()


def log_attempt(idx, mode, outcome):
    with loglock:
        with open(LOGFILE, "a", encoding="utf-8") as f:
            f.write(f"{time.time():.3f} {idx} {mode} {outcome}\n")


def mode_now():
    try:
        with open(MODEFILE, encoding="utf-8") as f:
            return f.read().strip()
    except Exception:
        return "healthy"


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        mode = mode_now()
        with lock:
            counter["n"] += 1
            idx = counter["n"]
            draw = rng.random()
        if mode == "healthy":
            success = True
        else:
            success = draw < P
        if success:
            log_attempt(idx, mode, "success")
            ts = f" {int(time.time()*1000)}" if TIMESTAMPED else ""
            body = ('nal_exporter_results_present{group="scenario_summaries"} 1'
                    + ts + "\n").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            log_attempt(idx, mode, "hang")
            time.sleep(6)
            try:
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()
            except Exception:
                pass

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
