"""WSE campaign storage. Only switch/restore while both dedicated servers are stopped."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import time
import uuid

if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here if (here / "audit_saves.py").exists() else here.parents[1] / "tools"))
from audit_saves import check_character, decode


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def documents():
    buf = ctypes.create_unicode_buffer(260)
    require(ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0,
            "No se pudo localizar Documentos.")
    return Path(buf.value)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def put(path, value):
    write(path, json.dumps(value, sort_keys=True).encode())


def get(path):
    return json.loads(path.read_bytes())


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def managed(name):
    return (name.startswith("coop ") and name.endswith(".wsedict")
            and not name.startswith("coop server cfg "))


def validate(name, raw):
    if name == "world.sav":
        require(len(raw) > 16 and raw[:4] == b"WRDR", "Mundo incompleto")
    else:
        require(managed(name) and Path(name).name == name and ":" not in name, "Nombre no valido")
        data = decode(raw)
        if name.startswith("coop char "):
            check_character(data)
        elif name.startswith("coop battle "):
            int(data["battle state"])


class Campaigns:
    def __init__(self, server, module, docs=None):
        require(bool(re.fullmatch(r"[A-Za-z0-9_-]+", module)), "Modulo incorrecto")
        self.module = module
        self.default = 2 if module == "WTLocalTest" else 0
        self.active = server / "WSE" / module
        self.base = server / "Campaigns" / module
        self.worlds = (docs or documents()) / "Mount&Blade Warband WSE2" / module / "Savegames"
        self.marker = self.active / ".campaign.json"
        self.pending = self.base / "restore.json"

    def folder(self, slot):
        require(type(slot) is int and 0 <= slot <= 8, "Usa un slot entre 0 y 8")
        return self.base / f"slot{slot:02d}"

    def world(self, slot):
        return self.worlds / f"sg{slot:02d}.sav"

    def identity(self, slot):
        info = get(self.folder(slot) / "identity.json")
        require(info["slot"] == slot and info["module"] == self.module and
                re.fullmatch("[0-9a-f]{32}", info["id"]), "Identidad de campana incorrecta")
        return info

    def check(self, slot):
        require(get(self.marker)["slot"] == slot, "Slot inactivo")
        info = self.identity(slot)
        require(get(self.marker) == info, "La carpeta activa pertenece a otra campana")
        return info

    def files(self):
        return [p for p in self.active.glob("coop *.wsedict") if managed(p.name)]

    def history(self, slot):
        return sorted((p.name for p in self.folder(slot).glob("save-*")
                       if re.fullmatch(r"save-[0-9]{19}", p.name)), reverse=True)

    def snapshot(self, slot, legacy=False):
        info = self.check(slot)
        require(not self.pending.exists(), "Hay una restauracion pendiente")
        folder = self.folder(slot)
        name = f"save-{time.time_ns():019d}"
        dest = folder / name
        # Only fully validated directories become visible to the loader.
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            stage = Path(tmp) / "stage"
            stage.mkdir()
            hashes = {}
            paths = {"world.sav": self.world(slot)}
            paths.update({p.name: p for p in self.files() if not p.name.startswith("coop client ")})
            for key, source in paths.items():
                raw = source.read_bytes()
                validate(key, raw)
                hashes[key] = digest(raw)
                write(stage / key, raw)
                require(digest((stage / key).read_bytes()) == hashes[key], "Copia incompleta")
            put(stage / "manifest.json", dict(campaign=info, files=hashes, legacy=legacy))
            stage.rename(dest)
        (folder / "restored.json").unlink(missing_ok=True)
        # Retain the migration and the eight latest complete saves.
        for old in self.history(slot)[8:]:
            path = folder / old
            try:
                meta = get(path / "manifest.json")
            except (ValueError, OSError):
                continue
            if meta.get("campaign") == info and meta.get("legacy") is False:
                for f in path.iterdir():
                    if f.name in ("manifest.json", "world.sav") or managed(f.name):
                        f.unlink()
                path.rmdir()
        return name

    def read(self, slot, name):
        require(name in self.history(slot), "Guardado desconocido")
        path = self.folder(slot) / name
        meta = get(path / "manifest.json")
        require(meta["campaign"] == self.check(slot), "El guardado pertenece a otra campana")
        hashes = meta["files"]
        require("world.sav" in hashes and set(hashes) == {p.name for p in path.iterdir()} - {"manifest.json"},
                "Conjunto incompleto")
        records = {}
        for key, expected in hashes.items():
            require(Path(key).name == key and ":" not in key, "Nombre no valido")
            raw = (path / key).read_bytes()
            require(digest(raw) == expected, "Huella incorrecta: " + key)
            validate(key, raw)
            records[key] = raw
        return records

    def restore(self, slot, name):
        records = self.read(slot, name)
        world = self.world(slot)
        if not self.pending.exists():
            # Preserve the pre-restore state, even if damaged, before replacing anything.
            rescue = self.folder(slot) / ("before-" + str(time.time_ns()))
            rescue.mkdir()
            for p in self.files():
                write(rescue / p.name, p.read_bytes())
            if world.exists():
                write(rescue / "world.sav", world.read_bytes())
            put(self.pending, [slot, name])
        require(get(self.pending) == [slot, name], "Hay otra restauracion pendiente")
        for p in self.files():
            if p.name not in records:
                p.unlink()
        for key, raw in records.items():
            if key != "world.sav":
                write(self.active / key, raw)
        write(world, records["world.sav"])
        for key, raw in records.items():
            require((world if key == "world.sav" else self.active / key).read_bytes() == raw,
                    "No se pudo verificar la restauracion")
        put(self.folder(slot) / "restored.json", name)
        put(self.folder(slot) / "branch.json", uuid.uuid4().hex)
        self.pending.unlink()
        print("Campana restaurada:", name, flush=True)

    def attach(self, slot):
        folder = self.folder(slot)
        folder.mkdir(parents=True, exist_ok=True)
        identity = folder / "identity.json"
        if not identity.exists():
            require(not any(folder.iterdir()), "Falta identidad en " + str(folder))
            put(identity, dict(slot=slot, module=self.module, id=uuid.uuid4().hex))
        parked = folder / "live"
        if parked.exists():
            require(get(parked / self.marker.name) == self.identity(slot), "Campana incorrecta")
            if self.active.exists():
                self.active.rmdir()
            parked.rename(self.active)
        else:
            self.active.mkdir(parents=True, exist_ok=True)
            require(not self.history(slot), "No se encuentra la carpeta activa de la campana")
            put(self.marker, self.identity(slot))
        self.check(slot)

    def activate(self, slot, restore=None, repair=None):
        self.folder(slot)
        if self.pending.exists():
            self.restore(*get(self.pending))
        if not self.marker.exists():
            if self.files():
                require(self.world(self.default).exists(), "Fichas antiguas sin mundo. Revisa la partida original.")
                self.attach(self.default)
            else:
                self.attach(slot)
        current = get(self.marker)["slot"]
        self.check(current)
        if current != slot:
            self.ensure(current, None, repair)
            self.active.rename(self.folder(current) / "live")
            self.attach(slot)
        self.ensure(slot, restore, repair)
        flag = b"0" if self.world(slot).exists() else b"1"
        # Bind local battle tickets to this campaign and restoration branch.
        epoch = self.folder(slot) / "branch.json"
        identity = self.identity(slot)["id"] + (get(epoch) if epoch.exists() else "")
        branch = str(1 + int(digest(identity.encode())[:7], 16)).encode()
        write(self.active / "coop server cfg initial.wsedict",
              struct.pack("<4sIIII", b"DESW", 2, 2, 7, 1) + b"initial" + flag
              + struct.pack("<II", 6, len(branch)) + b"branch" + branch)
        print(f"Campana {self.module} / slot {slot} / {self.identity(slot)['id']}", flush=True)

    def client(self, root, slot):
        """Keep unsent visit changes and camera positions on their own timeline."""
        active = root / "WSE" / self.module
        marker = active / ".campaign.json"
        parked = root / "Campaigns" / self.module
        branch = self.folder(slot) / "branch.json"
        target = self.check(slot)["id"] + (get(branch) if branch.exists() else "")
        require(re.fullmatch("[0-9a-f]{32,64}", target), "Rama no valida")
        if active.exists() and not marker.exists() and any(active.iterdir()):
            put(marker, self.identity(self.default)["id"] if self.folder(self.default).exists()
                else "legacy")
        if marker.exists():
            previous = get(marker)
            if previous == target:
                return
            require(re.fullmatch("legacy|[0-9a-f]{32,64}", previous), "Perfil de campana incorrecto")
            parked.mkdir(parents=True, exist_ok=True)
            active.rename(parked / previous)
        if (parked / target).exists():
            if active.exists():
                active.rmdir()
            require(get(parked / target / marker.name) == target, "Perfil de campana incorrecto")
            (parked / target).rename(active)
        else:
            put(marker, target)

    def intact(self, records):
        # A newer roster/claim is legitimate on resume. Missing characters
        # or a damaged ledger require recovery of the entire checkpoint.
        for key in records:
            if not key.startswith(("coop char ", "coop battle ", "coop captures.")):
                continue
            try:
                validate(key, (self.active / key).read_bytes())
            except (OSError, KeyError, ValueError, RuntimeError):
                return False
        return True

    def ensure(self, slot, restore, repair):
        world = self.world(slot)
        saves = self.history(slot)
        if restore:
            self.restore(slot, saves[0] if restore == "latest" and saves else restore)
        elif saves:
            # Normal resume keeps subsequent claims and ended battles. Never pair
            # a different world image with these newer working dictionaries.
            raw = world.read_bytes() if world.exists() else b""
            head = self.folder(slot) / "restored.json"
            preferred = get(head) if head.exists() else saves[0]
            if preferred not in saves:
                preferred = saves[0]
            for name in dict.fromkeys([preferred] + saves):
                try:
                    records = self.read(slot, name)
                except (OSError, RuntimeError, ValueError, KeyError):
                    continue
                if records["world.sav"] == raw:
                    if name != preferred or not self.intact(records):
                        self.restore(slot, name)
                    break
            else:
                for name in dict.fromkeys([preferred] + saves):
                    try:
                        self.read(slot, name)
                    except (OSError, RuntimeError, ValueError, KeyError):
                        continue
                    self.restore(slot, name)
                    break
                else:
                    raise RuntimeError("No queda un guardado completo valido")
        if repair:
            repair(self.active, self.folder(slot) / "Recovery")
        if not saves and world.exists():
            self.snapshot(slot, legacy=True)
        elif not world.exists():
            require(not any(p.name.startswith("coop char ") for p in self.files()),
                    "Mundo ausente con fichas existentes. Revisa la campana.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("slot", type=int)
    parser.add_argument("--module", default="NativeCoop")
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("--restore")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    store = Campaigns(Path.cwd(), args.module)
    if args.snapshot:
        print(store.snapshot(args.slot))
    elif args.list:
        for name in store.history(args.slot):
            print(name, time.ctime(int(name[5:]) / 1e9))
    else:
        tasks = subprocess.check_output(["tasklist.exe", "/FO", "CSV", "/NH"]).lower()
        require(b"mb_warband_wse2_dedicated" not in tasks, "Cierra los servidores antes de cambiar de campana.")
        store.activate(args.slot, args.restore)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, KeyError, IndexError) as exc:
        print("ERROR:", exc, file=sys.stderr)
        sys.exit(1)
