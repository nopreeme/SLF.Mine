"""Download what game.py needs to run a real Minecraft client and server on Linux (checking every SHA-1):

    python tests/live/client/fetch.py [version]          # default 26.2; into $SLF_CLIENT_DIR (default ~/.cache/slf-client)

Gets the version's metadata, server.jar, client.jar, the client's Linux libraries and natives, and its assets
(without sounds: about 250 MB). Hosts used: piston-meta.mojang.com, piston-data.mojang.com, libraries.minecraft.net,
resources.download.minecraft.net. Running the game means accepting Mojang's EULA (game.py writes eula=true).
"""
from __future__ import annotations

import concurrent.futures as cf, hashlib, json, os, sys, urllib.request, zipfile
from pathlib import Path

MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
HOME = Path(os.environ.get("SLF_CLIENT_DIR", Path.home() / ".cache" / "slf-client"))


def get(url: str, dest: Path, sha1: str | None = None) -> None:
    if dest.exists() and (sha1 is None or hashlib.sha1(dest.read_bytes()).hexdigest() == sha1):
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            data = urllib.request.urlopen(url, timeout=60).read()
            if sha1 and hashlib.sha1(data).hexdigest() != sha1:
                raise ValueError(f"checksum mismatch: {url}")
            dest.write_bytes(data)
            return
        except Exception:
            if attempt == 3:
                raise


def allowed(lib: dict) -> bool:
    ok = True
    for r in lib.get("rules", []):
        osn = r.get("os", {}).get("name")
        if osn is None or osn == "linux":
            ok = r["action"] == "allow"
    return ok if lib.get("rules") else True


def main(version: str) -> None:
    manifest = json.loads(urllib.request.urlopen(MANIFEST, timeout=60).read())
    entry = next(v for v in manifest["versions"] if v["id"] == version)
    get(entry["url"], HOME / "version.json", entry["sha1"])
    V = json.loads((HOME / "version.json").read_text())
    get(V["downloads"]["server"]["url"], HOME / "server.jar", V["downloads"]["server"]["sha1"])
    client = HOME / "client"
    jobs = [(V["downloads"]["client"]["url"], client / "client.jar", V["downloads"]["client"]["sha1"])]
    cp, natives = [], []
    for lib in V["libraries"]:
        art = lib.get("downloads", {}).get("artifact")
        if not allowed(lib) or not art:
            continue
        if ":natives-" in lib["name"] and not lib["name"].endswith(":natives-linux"):
            continue
        dest = client / "libraries" / art["path"]
        jobs.append((art["url"], dest, art["sha1"]))
        (natives if lib["name"].endswith(":natives-linux") else cp).append(dest)
    ai = V["assetIndex"]
    idx = client / "assets" / "indexes" / f"{ai['id']}.json"
    get(ai["url"], idx, ai["sha1"])
    for name, o in json.loads(idx.read_text())["objects"].items():
        if not name.endswith(".ogg"):
            h = o["hash"]
            jobs.append((f"https://resources.download.minecraft.net/{h[:2]}/{h}",
                         client / "assets" / "objects" / h[:2] / h, h))
    print(f"fetch: {len(jobs)} files into {HOME}", flush=True)
    with cf.ThreadPoolExecutor(16) as ex:
        for i, f in enumerate(cf.as_completed([ex.submit(get, *j) for j in jobs])):
            f.result()
            if i % 500 == 0:
                print(f"  {i}/{len(jobs)}", flush=True)
    nat = client / "natives"
    nat.mkdir(exist_ok=True)
    for jar in natives:
        with zipfile.ZipFile(jar) as z:
            for n in z.namelist():
                if n.endswith(".so"):
                    (nat / os.path.basename(n)).write_bytes(z.read(n))
    (client / "classpath.txt").write_text(":".join(str(p) for p in cp + [client / "client.jar"]))
    (client / "launch.json").write_text(json.dumps({"mainClass": V["mainClass"], "assetIndex": ai["id"],
                                                    "version": V["id"], "java": V["javaVersion"]["majorVersion"]}))
    print("fetch: done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "26.2")
