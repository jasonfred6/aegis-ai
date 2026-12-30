"""Per-user Windows setup, no administrator, network downloads, or dependencies."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from aegis import __version__

ROOT=Path(__file__).resolve().parent
FILES=("install.py","PRIVACY.md","README.md","LICENSE","CONTRIBUTING.md","SECURITY.md","CHANGELOG.md","ROADMAP.md","run-aegis.bat","restore-backup.bat")
DIRECTORIES=("aegis","web","docs","tests")

def install(target):
    target=Path(target).resolve()
    if target.exists():
        raise FileExistsError(f"Installation already exists: {target}. Use its launcher, or choose a separate folder.")
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="aegis-setup-",dir=target.parent) as temp:
        staged=Path(temp)/"app"
        staged.mkdir()
        for filename in FILES:
            shutil.copy2(ROOT/filename,staged/filename)
        for directory in DIRECTORIES:
            shutil.copytree(ROOT/directory,staged/directory,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".env*","*.db*","*.sqlite*","*.sql*","*.dump*","*.bak","*.pem","*.key","*.pfx","*.p12","backups"))
        # Launch through the exact interpreter used to install, even if PATH changes.
        launcher=staged/"run-aegis.bat"
        launcher.write_text('@echo off\r\ncd /d "%~dp0"\r\ntitle AEGIS Learning Studio\r\n"'+sys.executable+'" -m aegis\r\nif errorlevel 1 pause\r\n',encoding="utf-8")
        (staged/"restore-backup.bat").write_text('@echo off\r\ncd /d "%~dp0"\r\n"'+sys.executable+'" -m aegis.maintenance\r\npause\r\n',encoding="utf-8")
        staged.rename(target)
    return target

def shortcut(path):
    start=Path(os.environ["APPDATA"])/"Microsoft"/"Windows"/"Start Menu"/"Programs"
    start.mkdir(parents=True,exist_ok=True)
    link=start/"AEGIS Learning Studio.lnk"
    env={**os.environ,"AEGIS_SHORTCUT":str(link),"AEGIS_LAUNCHER":str(path/"run-aegis.bat"),"AEGIS_INSTALL":str(path)}
    command='$w=New-Object -ComObject WScript.Shell; $s=$w.CreateShortcut($env:AEGIS_SHORTCUT); $s.TargetPath=$env:AEGIS_LAUNCHER; $s.WorkingDirectory=$env:AEGIS_INSTALL; $s.Description="Launch AEGIS Learning Studio"; $s.Save()'
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",command],env=env,check=True,timeout=20)
    return link

def main():
    if sys.version_info<(3,11):
        raise SystemExit("Python 3.11 or later is required. Install from python.org and try again.")
    parser=argparse.ArgumentParser(description="Install AEGIS for the current Windows user.")
    parser.add_argument("--target",help="Choose an alternate installation path (no shortcut)")
    args=parser.parse_args()
    if os.name!="nt" and not args.target:
        raise SystemExit("This setup is for Windows. Use python -m aegis to run from source.")
    target=Path(args.target) if args.target else Path(os.environ["LOCALAPPDATA"])/"Programs"/"AEGIS Learning Studio"/__version__
    try:
        path=install(target)
    except (OSError,ValueError) as e:
        raise SystemExit(str(e))
    print("Installed:",path)
    if not args.target:
        try:
            print("Start menu shortcut:",shortcut(path))
        except (OSError,subprocess.SubprocessError,KeyError) as exc:
            print("Shortcut unavailable; open folder and double-click run-aegis.bat.",exc)
    print("Your existing workspace data is unchanged. Launch AEGIS from the Start menu or run-aegis.bat.")

if __name__=="__main__":
    main()
