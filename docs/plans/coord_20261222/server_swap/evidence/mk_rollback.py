
import os, hashlib, shutil, datetime, json, csv, subprocess
LIVE="/mnt/D/EyeKB/mcp_server"
OUT="/mnt/D/EyeKB/plans/coord_20261222/server_swap"
BAK=os.path.join(OUT,"live_backup_20261222")
os.makedirs(BAK, exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
files=[f for f in sorted(os.listdir(LIVE)) if os.path.isfile(os.path.join(LIVE,f)) and '.bak' not in f and not f.startswith('__')]
assert len(files)==12, (len(files), files)
rows=[]
for f in files:
    p=os.path.join(LIVE,f); st=os.stat(p)
    rows.append(dict(relpath=f, bytes=st.st_size, sha256=sha(p), mtime_iso=datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec='seconds'), mtime_epoch=int(st.st_mtime), path=p))
    shutil.copy2(p, os.path.join(BAK,f))
# rollback sha256 file (sha256sum -c format, absolute paths, two spaces)
lines=[f"{r['sha256']}  {r['path']}\n" for r in rows]
open(os.path.join(OUT,"ROLLBACK_POINT.sha256"),"w").write("".join(lines))
# also relative-path copy for cd-verification
open(os.path.join(OUT,"ROLLBACK_POINT.rel.sha256"),"w").write("".join(f"{r['sha256']}  {r['relpath']}\n" for r in rows))
json.dump({"taken_at":datetime.datetime.now().isoformat(timespec='seconds'),"live_dir":LIVE,"n_files":len(rows),"files":rows}, open(os.path.join(OUT,"ROLLBACK_POINT.json"),"w"), indent=2, ensure_ascii=False)
# verify
p=subprocess.run(["sha256sum","-c",os.path.join(OUT,"ROLLBACK_POINT.sha256")],capture_output=True,text=True)
print("sha256sum -c rc=",p.returncode)
print(p.stdout[-2000:])
p2=subprocess.run(["sha256sum","-c","ROLLBACK_POINT.rel.sha256"],cwd=OUT,capture_output=True,text=True)
print("rel check rc=",p2.returncode, p2.stdout.count("OK"))
print("backup files:", len(os.listdir(BAK)))
