"""Downloads reference art from the Shangri-La Frontier wiki at full size into the CURRENT folder (use the scratchpad: the
art is not ours, so it never goes in the repo).

    python .../getref.py "Togetsu.png" "Gilta Brille.png"      # files by name, as on the wiki
    python .../getref.py --search Vorpal                       # list the wiki's pictures for a word
"""
import json,sys,urllib.parse,subprocess,re
A="https://shangrila-frontier.fandom.com/api.php"
if sys.argv[1:2] == ["--search"]:
    u = A + "?" + urllib.parse.urlencode({"action": "query", "list": "search", "srnamespace": 6, "srlimit": 50, "srsearch": sys.argv[2], "format": "json"})
    print("\n".join(m["title"][5:] for m in json.loads(subprocess.check_output(["curl", "-s", u]))["query"]["search"])); sys.exit()
for t in sys.argv[1:]:
    u=A+"?"+urllib.parse.urlencode({"action":"query","titles":"File:"+t,"prop":"imageinfo","iiprop":"url|size","format":"json"})
    d=json.loads(subprocess.check_output(["curl","-s",u])); p=next(iter(d["query"]["pages"].values()))
    if "imageinfo" not in p: print("missing",t); continue
    i=p["imageinfo"][0]; url=i["url"]+("&" if "?" in i["url"] else "?")+"format=original"
    n=re.sub(r"\W+","_",t.rsplit(".",1)[0]).strip("_")+".png"
    subprocess.run(["curl","-s","-L","-o",n,url],check=True); print(n,i["width"],i["height"],subprocess.check_output(["file","-b",n]).decode()[:60].strip())
