"""Regenerate Hugo inputs on edits. Drafts stay in a separate tree and in memory."""
import subprocess
import time
import traceback

from content import SITE, source_dirs
from prepare import prepare


def snapshot():
    return {p: p.stat().st_mtime_ns for root in source_dirs() for p in root.rglob("*") if p.is_file()}


def main():
    previous = snapshot()
    prepare(True)
    server = subprocess.Popen(["hugo", "server", "--config", "hugo.yaml,.wiki-dev/config.json",
                               "--buildDrafts", "--renderToMemory", "--disableFastRender",
                               "--bind", "127.0.0.1"], cwd=SITE)
    try:
        while server.poll() is None:
            time.sleep(0.75)
            try:
                current = snapshot()
                if current != previous:
                    previous = current
                    prepare(True, dependencies=False)
            except Exception:
                traceback.print_exc()
        raise SystemExit(server.returncode)
    except KeyboardInterrupt:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    main()
