"""Build a Windows x64 preview from an offline, hash-pinned CPython package."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# https://www.python.org/downloads/release/python-31411/
RUNTIME = "python-3.14.11-embed-amd64.zip"
SHA256 = "52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964"
MODULES = ("__init__ __main__ academy access curriculum erase fieldwork journey knowledge "
           "lessons maintenance missions ollama practice server storage studio").split()
WEB = "app.js journey.js styles.css journey.css index.html favicon.svg".split()
FILES = ["LICENSE", "PRIVACY.md", "SECURITY.md", "docs/Academy.md"]
FILES += ["aegis/" + m + ".py" for m in MODULES] + ["web/" + f for f in WEB]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def launcher(module):
    return ('@echo off\nsetlocal\ncd /d "%~dp0"\nif not defined LOCALAPPDATA exit /b 1\n'
            'title AEGIS Learning Studio - Academy Preview\n'
            '"%~dp0runtime\\python.exe" -I -B -m ' + module +
            ' --db "%LOCALAPPDATA%\\AEGIS AI Preview\\preview.sqlite3"\n'
            'if errorlevel 1 pause\n').replace("\n", "\r\n")


def build(runtime, output):
    if runtime.name != RUNTIME or digest(runtime) != SHA256:
        raise ValueError("Unexpected CPython archive. Verify the official release digest.")
    output.mkdir(exist_ok=True, parents=True)
    portable = output / "AEGIS-Academy-Windows-x64.zip"
    setup = output / "AEGIS-Academy-Setup-x64.exe"
    with zipfile.ZipFile(runtime) as src, zipfile.ZipFile(portable, "w", zipfile.ZIP_DEFLATED) as dest:
        for item in src.namelist():
            if "/" in item or "\\" in item or ":" in item or ".." in item:
                raise ValueError("Unexpected runtime entry")
            data = src.read(item)
            if item == "python314._pth":
                data = b"python314.zip\r\n.\r\n..\r\n"
            dest.writestr("runtime/" + item, data)
        for f in FILES:
            dest.write(ROOT / f, f)
        dest.writestr("Start AEGIS.bat", launcher("aegis"))
        dest.writestr("Restore preview backup.bat", launcher("aegis.maintenance") + "pause\r\n")
        dest.writestr("Reset preview data.bat", launcher("aegis.erase") + "pause\r\n")
        dest.writestr("Read me first.txt", (
            "AEGIS AI  /  Academy preview 3.0.0-preview.1\r\n\r\n"
            "Extract the whole package to a new folder before starting.\r\n"
            "Open Start AEGIS.bat. Use Quit AEGIS in the sidebar to stop.\r\n"
            "Your preview progress is kept in %LOCALAPPDATA%\\AEGIS AI Preview\\preview.sqlite3.\r\n"
            "This is the preview workspace, separate from the normal AEGIS installation.\r\n"
            "Close any other preview before starting. Use Settings & backup to save a copy.\r\n"
            "See docs\\Academy.md and PRIVACY.md. No account or downloads required.\r\n\r\n"
            "Bundled Python 3.14.11 for Windows x64 from python.org, license in runtime\\LICENSE.txt.\r\n"
            "Only the module path configuration was adjusted to include the app folder.\r\n"
            "This preview is unsigned. No automatic updates.\r\n"))
    compiler = Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    subprocess.run([str(compiler), "/nologo", "/target:winexe", "/platform:x64", "/optimize+",
                    "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.IO.Compression.dll",
                    "/r:Microsoft.CSharp.dll", "/resource:" + str(portable) + ",app.zip",
                    "/out:" + str(setup), str(ROOT / "packaging/Setup.cs")], check=True)
    for f in (portable, setup):
        print(digest(f), f.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    build(args.archive.resolve(), args.out.resolve())
