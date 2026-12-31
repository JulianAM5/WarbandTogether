"""Read-only inspection of Warband Together saves. Run on a stopped server or copy."""
import argparse
from pathlib import Path
import re
import struct


def decode(raw):
    """WSE2 DESW v2 stores byte lengths followed by each key and value."""
    if len(raw) < 12 or raw[:8] != b"DESW\x02\x00\x00\x00":
        raise ValueError("cabecera desconocida o incompleta")
    count, = struct.unpack_from("<I", raw, 8)
    pos = 12
    data = {}
    for _ in range(count):
        if pos + 8 > len(raw):
            raise ValueError("faltan longitudes")
        a, b = struct.unpack_from("<II", raw, pos)
        pos += 8
        if pos + a + b > len(raw):
            raise ValueError("registro truncado")
        key = raw[pos:pos+a].decode("latin1")
        if key in data:
            raise ValueError("clave repetida")
        pos += a
        data[key] = raw[pos:pos+b].decode("latin1")
        pos += b
    if pos != len(raw):
        raise ValueError("bytes no contabilizados")
    return data


def check_character(data):
    def number(key, minimum=None, maximum=None):
        value = int(data["char " + key])
        if minimum is not None and value < minimum or maximum is not None and value > maximum:
            raise ValueError("fuera de rango: " + key)
        return value

    number("level", 1)
    number("xp", 0)
    for prefix, count in (("attr", 4), ("skl", 42), ("wp", 7)):
        for i in range(count):
            number(f"{prefix} {i}", 0)
    for key in ("gold", "spawn x", "spawn y", "pts attr", "pts skl", "pts prof"):
        number(key)
    # Slot 9 is missing in older versions.
    for slot in range(10 if "char itm 9" in data else 9):
        number(f"itm {slot}", -1)
        number(f"imd {slot}")
    for key in data:
        match = re.fullmatch(r"char bag (\d+)", key)
        if match:
            slot = int(match[1])
            if not 10 <= slot < 106:
                raise ValueError("espacio fuera de la mochila")
            number(f"bag {slot}", 1)
            number(f"bag mod {slot}")
    for prefix in ("party", "party pris"):
        for i in range(number(prefix + " stacks", 0, len(data))):
            number(f"{prefix} troop {i}", 0)
            size = number(f"{prefix} count {i}", 1)
            if prefix == "party":
                number(f"party wound {i}", 0, size)
                if f"char party upg {i}" in data:
                    number(f"party upg {i}", 0, size)


def audit(folder, world):
    files = sorted(f for f in folder.glob("coop *.wsedict")
                   if f.name.startswith(("coop char ", "coop battle ", "coop captures.")))
    errors = 0
    names = {f.name for f in files}
    if not any(n.startswith("coop char ") and not n.startswith("coop char bak ") for n in names):
        print("No hay personajes principales para revisar.")
        errors += 1
    for index, path in enumerate(files, 1):
        backup = path.name.startswith("coop char bak ")
        character = path.name.startswith("coop char ")
        kind = ("copia" if backup else "personaje") if character else "batalla/reserva"
        label = f"{index} {kind}"
        try:
            data = decode(path.read_bytes())
            detail = ""
            if character:
                check_character(data)
                peer = ("coop char " + path.name[len("coop char bak "):] if backup
                        else "coop char bak " + path.name[len("coop char "):])
                if peer not in names:
                    print(label, "sin archivo asociado")
                    errors += 1
                detail = " ".join(k + "=" + data.get("char " + k, "?")
                                  for k in ("level", "xp", "battle pending", "loot n"))
            elif path.name.startswith("coop battle "):
                detail = "estado=" + str(int(data["battle state"]))
            else:
                detail = "serie=" + str(int(data["serial"]))
            print(label, len(data), "claves", detail)
        except (OSError, KeyError, ValueError) as exc:
            print(label, "REVISAR", exc)
            errors += 1
    if world:
        for path in (world, world.with_name("last_savegame_backup.sav")):
            size = path.stat().st_size if path.is_file() else 0
            print(path.name, size, "bytes")
            errors += int(not size)
    print("Incidencias:", errors)
    return int(bool(errors))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="WSE/<module>")
    parser.add_argument("--world", type=Path, help="Savegames/sgNN.sav")
    args = parser.parse_args()
    raise SystemExit(audit(args.folder, args.world))
