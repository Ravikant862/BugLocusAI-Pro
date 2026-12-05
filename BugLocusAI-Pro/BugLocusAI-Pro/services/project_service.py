import io, os, zipfile

ALLOWED = {".py"}
MAX_FILES = 80
MAX_FILE_SIZE = 250_000
MAX_TOTAL_SIZE = 5_000_000


def scan_project(file_storage, analyzer):
    raw = file_storage.read()
    if len(raw) > MAX_TOTAL_SIZE:
        return {"success": False, "message": "Project archive is larger than 5 MB."}
    try:
        archive = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile:
        return {"success": False, "message": "Please upload a valid ZIP archive."}
    files = []
    total = 0
    for info in archive.infolist():
        if info.is_dir() or len(files) >= MAX_FILES: continue
        name = info.filename.replace("\\", "/")
        if name.startswith("/") or ".." in name.split("/"): continue
        if os.path.splitext(name)[1].lower() not in ALLOWED: continue
        if info.file_size > MAX_FILE_SIZE: continue
        content = archive.read(info); total += len(content)
        if total > MAX_TOTAL_SIZE: break
        try: code = content.decode("utf-8")
        except UnicodeDecodeError: continue
        files.append((name, code))
    if not files: return {"success": False, "message": "No supported Python files were found in the ZIP."}
    findings=[]; invalid=0; scores=[]
    for name, code in files:
        result=analyzer.analyze(code)
        if not result["success"]: invalid += 1; continue
        bugs=result["bugs"]; findings += [{**b, "file": name} for b in bugs]
        counts={s:0 for s in ("CRITICAL","HIGH","MEDIUM","LOW")}
        for b in bugs: counts[str(b.get("severity","LOW")).upper()]=counts.get(str(b.get("severity","LOW")).upper(),0)+1
        scores.append(max(0,100-counts["CRITICAL"]*25-counts["HIGH"]*12-counts["MEDIUM"]*6-counts["LOW"]*3))
    counts={s:0 for s in ("CRITICAL","HIGH","MEDIUM","LOW")}
    for b in findings: counts[str(b.get("severity","LOW")).upper()]=counts.get(str(b.get("severity","LOW")).upper(),0)+1
    overall=round(sum(scores)/len(scores)) if scores else 100
    return {"success":True,"files_scanned":len(files),"invalid_files":invalid,"findings":findings,"counts":counts,"score":overall}
