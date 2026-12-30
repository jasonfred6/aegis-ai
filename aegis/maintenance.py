"""User-invoked local workspace recovery. Never imports or executes backup code."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
from .storage import Store, default_db, backup_workspace

REQUIRED={
 "workspace":{"key","value"},
 "practice":{"topic","attempts","passed"},
 "conversations":{"id","title","mode","updated"},
 "messages":{"id","conversation_id","role","content"},
}

def restore(source, target):
    source=Path(source).resolve()
    target=Path(target).resolve()
    if source==target or not source.is_file():
        raise ValueError("Choose a different, existing backup file.")
    if source.stat().st_size>512*1024*1024:
        raise ValueError("Backup exceeds the 512 MB recovery limit.")
    with closing(sqlite3.connect(source.as_uri()+"?mode=ro", uri=True)) as src:
        src.execute("PRAGMA trusted_schema=OFF")
        if src.execute("PRAGMA quick_check").fetchone()[0]!="ok":
            raise ValueError("The backup did not pass SQLite's integrity check.")
        entries=src.execute("SELECT name,type FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchall()
        tables={name for name,kind in entries if kind=="table"}
        if not set(REQUIRED)<=tables or tables-set(REQUIRED)-{"feedback"} or any(kind not in ("table","index") for _,kind in entries):
            raise ValueError("This is not a recognized AEGIS workspace backup.")
        expected = REQUIRED.copy()
        if "feedback" in tables:
            expected["feedback"] = {"id","message_id","category","comment","created"}
        for name,cols in expected.items():
            if {row[1] for row in src.execute(f"PRAGMA table_info({name})")}!=cols:
                raise ValueError("Backup schema does not match AEGIS.")
        if src.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Backup contains inconsistent linked records.")
        safety=None
        if target.exists():
            old=Store(target)
            try:
                safety=backup_workspace(old)
            finally:
                old.close()
        target.parent.mkdir(parents=True,exist_ok=True)
        with closing(sqlite3.connect(target)) as dest:
            src.backup(dest)
        return safety

def main():
    parser=argparse.ArgumentParser(description="Recover a local AEGIS workspace from a backup you created.")
    parser.add_argument("--db",default=str(default_db()))
    parser.add_argument("--source",help="Path to your own AEGIS SQLite backup")
    args=parser.parse_args()
    target=Path(args.db).resolve()
    print("Close ALL AEGIS windows and local AEGIS server terminals before restoring.")
    print("Restore replaces the selected workspace. An existing workspace is backed up first.")
    print("Workspace:",target)
    folder=target.parent/"backups"
    try:
        if args.source:
            source=Path(args.source)
        else:
            files=sorted(folder.glob("aegis-*.sqlite3"),reverse=True)
            if not files:
                print("No snapshots found. Create one under Settings > Create backup first.")
                return
            for i,f in enumerate(files,1):
                print(f"{i}. {f.name}")
            n=input("Choose backup number (blank to cancel): ").strip()
            if not n:return
            index=int(n)-1
            if not 0<=index<len(files):raise ValueError("Invalid backup number.")
            source=files[index]
        print("Selected snapshot:",source)
        if input("Type RESTORE to replace this workspace: ").strip()!="RESTORE":
            print("Cancelled.");return
        safety=restore(source,target)
        print("Restored successfully.")
        if safety:print("Pre-restore safety snapshot:",safety)
    except (OSError,sqlite3.Error,ValueError) as exc:
        print("Restore failed:",exc)
        print("Keep your original backup. If a safety snapshot was created, it remains in backups.")

if __name__=="__main__":
    main()
