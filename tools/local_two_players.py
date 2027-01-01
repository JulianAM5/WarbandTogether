"""Local two-player development launcher. Run with Python 3 on Windows."""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from audit_saves import check_character, decode

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "deploy/scripts"))
from coop_campaign_store import Campaigns
GAME = Path(os.environ.get("GAMEDIR", r"C:\Program Files (x86)\Steam\steamapps\common\MountBlade Warband")).resolve()
ROOT = Path(os.environ["LOCALAPPDATA"]) / "WarbandTogether" / "TwoPlayers"
MODULE = "WTLocalTest"
SERVER = ROOT / "Server"
CLIENTS = (ROOT / "Player1", ROOT / "Player2")
CLIENT = "mb_warband_wse2.exe"
CAMPAIGN = "mb_warband_wse2_dedicated_campaign.exe"
BATTLE = "mb_warband_wse2_dedicated.exe"
# Only the exact WSE2 1145 build documented in docs/wse2-binary-patches.md.
CLIENT_SHA = "16cfa0912e963133e24546423103d19d257ddb8d043abe0593c4f23d07deb00c"
ASSETS = ("CommonRes", "Data", "GLShaders", "GLShadersOptimized", "languages",
          "music", "Skins", "Sounds", "Textures", "TexturesHD")


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def idle():
    data = subprocess.check_output(["tasklist.exe", "/FO", "CSV", "/NH"], creationflags=subprocess.CREATE_NO_WINDOW)
    names = {row[0].lower() for row in csv.reader(io.StringIO(data.decode("mbcs", "replace"))) if row}
    check(not names.intersection((CLIENT, CAMPAIGN, BATTLE, "mb_warband.exe")),
          "Cierra Warband y sus servidores antes de iniciar las pruebas.")
    import socket
    for port in (7240, 7241, 7242):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind(("0.0.0.0", port))


def guard():
    check(GAME.is_dir() and (GAME / "Modules/NativeCoop/scripts.txt").is_file(),
          "Falta Warband con NativeCoop. Comprueba GAMEDIR.")
    check(not ROOT.resolve().is_relative_to(GAME) and not GAME.is_relative_to(ROOT.resolve()),
          "La carpeta de pruebas no puede coincidir con la instalacion normal.")
    marker = ROOT / ".wt-test"
    if ROOT.exists():
        check(marker.is_file() and marker.read_text() == MODULE, "Carpeta de pruebas desconocida.")
        for base, dirs, files in os.walk(ROOT):
            for name in dirs + files:
                path = Path(base) / name
                check(not (path.lstat().st_file_attributes & 0x400), "Enlace inesperado: " + str(path))
    else:
        ROOT.mkdir(parents=True)
        marker.write_text(MODULE)


def replace(path, data):
    # Never write through a hard link, including links between test copies.
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        out.write(data)
    os.replace(out.name, path)


def pending_characters(folder):
    """Check the complete WSE journal before trusting any pending replacement."""
    path = folder / "coop delivery pending.wsedict"
    if not path.is_file():
        return set()
    try:
        plan = decode(path.read_bytes())
        count = int(plan["entries"])
        if count < 1 or len(plan) != 3 * count + 1:
            raise ValueError("numero de entradas incoherente")
        ready = set()
        for i in range(count):
            target = plan[f"target {i}"]
            if int(plan[target]) != i or not target.startswith(("coop char ", "coop battle ", "coop captures", "coop captives")):
                raise ValueError("destino incorrecto")
            data = decode((folder / f"coop delivery file {i}.wsedict").read_bytes())
            if len(data) != int(plan[f"size {i}"]):
                raise ValueError("copia incompleta")
            if target.startswith("coop char "):
                check_character(data)
                ready.add(target.casefold())
        print("Reparto pendiente verificado. WSE completara la entrega al iniciar.", flush=True)
        return ready
    except (KeyError, ValueError, OSError) as error:
        raise RuntimeError(f"Reparto incompleto en {path}. Se conservan los archivos: {error}") from error


def recover_characters(folder, archive):
    """Validate every pair before changing any primary. Never overwrite a backup."""
    def valid(raw):
        try:
            check_character(decode(raw))
            return True
        except (ValueError, KeyError):
            return False

    pending = pending_characters(folder)
    primaries = {p.with_name("coop char " + p.name[len("coop char bak "):])
                 if p.name.startswith("coop char bak ") else p
                 for p in folder.glob("coop char *.wsedict")}
    repairs = []
    for primary in sorted(primaries):
        if primary.stem.casefold() in pending:
            continue  # WSE publishes this image before any player can join.
        backup = primary.with_name(primary.name.replace("coop char ", "coop char bak ", 1))
        old = primary.read_bytes() if primary.is_file() else None
        if old is not None and valid(old):
            continue
        raw = backup.read_bytes() if backup.is_file() else None
        check(raw and valid(raw), f"Sin ficha ni respaldo validos para {primary.name}. Inicio cancelado.")
        repairs.append((primary, old, raw))
    for primary, old, raw in repairs:
        if old is not None:
            archive.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=archive, prefix=primary.stem + "-",
                                             suffix=".damaged", delete=False) as out:
                out.write(old)
                out.flush()
                os.fsync(out.fileno())
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())
        staged = Path(out.name)
        try:
            check(staged.read_bytes() == raw, "La copia temporal no coincide con el respaldo.")
            os.replace(staged, primary)
            check(primary.read_bytes() == raw, "Fallo al verificar " + primary.name)
        finally:
            staged.unlink(missing_ok=True)
        print("Ficha restaurada y verificada:", primary.name, flush=True)


def test_binaries():
    # Build with no automatic deployment to Steam. The normal build scripts
    # remove intermediate .obj files, so run them in a private source tree.
    h = hashlib.sha256()
    for f in sorted(p for name in ("src", "build", "enet") for p in (PROJECT / name).rglob("*")):
        if f.is_file():
            h.update(f.read_bytes())
    dest = ROOT / "client-test.asi"
    plugin = ROOT / "server-test.dll"
    stamp = ROOT / "client-test.sha256"
    def fingerprint():
        return h.hexdigest() + "".join(hashlib.sha256(p.read_bytes()).hexdigest()
                                      for p in (dest, plugin))
    if all(p.is_file() for p in (dest, plugin, stamp)) and stamp.read_text() == fingerprint():
        return dest, plugin
    print("Compilando cliente LAN y servidor de pruebas...", flush=True)
    with tempfile.TemporaryDirectory(prefix="wt-local-") as tmp:
        work = Path(tmp)
        for folder in ("src", "build", "enet"):
            shutil.copytree(PROJECT / folder, work / folder)
        env = dict(os.environ, GAMEDIR=str(work), CL="/DWT_LOCAL_TWO_PLAYERS")
        with (ROOT / "build.log").open("wb") as log:
            for script in (r"build\build.bat", r"build\build_plugin.bat"):
                subprocess.run(["cmd.exe", "/d", "/c", script], cwd=work,
                               env=env, check=True, stdout=log, stderr=subprocess.STDOUT)
        data = (work / "bin/warband_coop.asi").read_bytes()
        check(b"[test] LAN only" in data, "La compilacion no activo el modo local.")
        replace(dest, data)
        replace(plugin, (work / "bin/CoopWSEPlugin.dll").read_bytes())
        replace(stamp, fingerprint().encode())
    return dest, plugin


def files_under(folder):
    for f in folder.rglob("*"):
        if f.is_file() and f.suffix.lower() not in (".sav", ".wsedict", ".log", ".dmp"):
            yield f


def test_module(installed):
    """Keep the test module current without exporting anything into Steam."""
    source = PROJECT / "wse2work/Native-Coop-master"
    output = ROOT / "ModuleBuild"
    stamp = ROOT / "module.sha256"
    variables = (installed / "variables.txt").read_bytes()
    digest = hashlib.sha256(variables)
    sources = sorted(source.glob("*.py"))
    for path in sources:
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    required = ("scripts.txt", "menus.txt", "simple_triggers.txt", "variables.txt")
    if (stamp.exists() and stamp.read_text() == digest.hexdigest()
            and all((output / name).is_file() for name in required)):
        return output
    print("Compilando WTLocalTest...", flush=True)
    python = os.environ.get("PYTHON27", r"C:\Python27\python.exe")
    log = ROOT / "module-build.log"
    with tempfile.TemporaryDirectory(prefix="wt-module-") as tmp:
        work = Path(tmp)
        for path in sources:
            shutil.copyfile(path, work / path.name)
        (work / "output").mkdir()
        (work / "module_info.py").write_text("export_dir = './output/'\n")
        # Preserve the global variable indices of the installed campaign.
        (work / "variables.txt").write_bytes(variables)
        with log.open("wb") as stream:
            result = subprocess.run([python, "-B", "run_module_build.py"], cwd=work,
                                    stdout=stream, stderr=subprocess.STDOUT,
                                    env=dict(os.environ, WT_LOCAL_SIEGE_TEST="1"))
        check(result.returncode == 0 and all((work / "output" / n).is_file() for n in required),
              "Error al compilar el modulo. Revisa " + str(log))
        replace(stamp, b"")
        for path in (work / "output").glob("*.txt"):
            replace(output / path.name, path.read_bytes())
        replace(stamp, digest.hexdigest().encode())
    return output


def prepare():
    idle()
    raw = bytearray((GAME / CLIENT).read_bytes())
    check(hashlib.sha256(raw).hexdigest() == CLIENT_SHA and raw[0x21DCB9] == 0x75,
          "Version WSE2 no reconocida. No se modificara el ejecutable.")
    guard()
    # Development multi-instance switch, applied only to the private clients.
    raw[0x21DCB9] = 0xEB
    client_binary, server_binary = test_binaries()
    asi = client_binary.read_bytes()
    module = GAME / "Modules/NativeCoop"
    compiled = test_module(module)
    for folder in (SERVER, *CLIENTS):
        for sub in ("Configs", "Logs", "Dumps", "WSE/" + MODULE, "Modules/" + MODULE):
            (folder / sub).mkdir(parents=True, exist_ok=True)
        check(not (folder / "Modules/NativeCoop").exists(), "Se encontro NativeCoop en la copia de prueba.")
    print("Preparando recursos y modulo WTLocalTest...", flush=True)
    # One independent copy of game assets. Only test installations share
    # read-only assets with each other. No links into the Steam tree.
    for name in ASSETS:
        for f in files_under(GAME / name):
            rel = f.relative_to(GAME)
            dest = SERVER / rel
            stat = f.stat()
            if not dest.exists() or dest.stat().st_size != stat.st_size or dest.stat().st_mtime_ns != stat.st_mtime_ns:
                replace(dest, f.read_bytes())
                shutil.copystat(f, dest)
            for client in CLIENTS:
                target = client / rel
                if not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    os.link(dest, target)
                elif not target.samefile(dest) and target.read_bytes() != dest.read_bytes():
                    replace(target, dest.read_bytes())
    for folder in (SERVER, *CLIENTS):
        for f in GAME.iterdir():
            if f.is_file() and (f.suffix.lower() in (".dll", ".fx", ".fxo", ".pp", ".bmp", ".h")
                                or f.name in ("input.ini", "warband_compatibility.ini", "steam_appid.txt")):
                replace(folder / f.name, f.read_bytes())
        for f in files_under(module):
            rel = f.relative_to(module)
            if rel.parts[0].lower() not in ("wse", "savegames") and not (compiled / rel).is_file():
                replace(folder / "Modules" / MODULE / rel, f.read_bytes())
        for path in compiled.glob("*.txt"):
            replace(folder / "Modules" / MODULE / path.name, path.read_bytes())
        cfg = (PROJECT / "deploy/coop.ini").read_text().replace("Module=NativeCoop", "Module=" + MODULE)
        check("Module=" + MODULE in cfg and "HostIP=127.0.0.1" in cfg, "Configuracion de prueba invalida.")
        replace(folder / "coop.ini", cfg.encode("ascii"))
    for exe in (CAMPAIGN, BATTLE):
        replace(SERVER / exe, (GAME / exe).read_bytes())
    replace(SERVER / "CoopWSEPlugin.dll", server_binary.read_bytes())
    for source in (PROJECT / "deploy/scripts/coop_campaign_store.py", PROJECT / "tools/audit_saves.py"):
        replace(SERVER / source.name, source.read_bytes())
    for name, title, port in (("CampaignCoop", "WTTestCampaign", 7240), ("BattleServer_0", "WTTestBattle", 7241)):
        lines = (PROJECT / "deploy/configs" / (name + ".txt")).read_text().splitlines()
        settings = {"set_pass_admin": secrets.token_hex(12), "set_server_name": title,
                    "set_max_players": "2 2", "set_add_to_game_servers_list": "0"}
        text = "\n".join(k + " " + settings[k] if k in settings else line
                         for line in lines for k in [line.split(" ", 1)[0]]) + "\n"
        replace(SERVER / "Configs" / (name + ".txt"), text.encode())
        ini = (PROJECT / "deploy/configs/server_config.ini").read_text().replace("iServerPort=7240", "iServerPort=" + str(port))
        check("bLoopbackServer=true" in ini, "Los servidores deben estar en modo local.")
        replace(SERVER / (name + ".ini"), ini.encode())
    for i, folder in enumerate(CLIENTS):
        replace(folder / CLIENT, raw)
        replace(folder / "warband_coop.asi", asi)
        # WSE2 saves settings to this private configuration on exit.
        config = folder / "player.ini"
        if not config.exists():
            replace(config, ("[General]\nbPauseWhenMinimized=false\niMaxFrameRate=60\n"
                             "[Graphics]\nbWindowed=true\niWindowedDisplayWidth=960\n"
                             "iWindowedDisplayHeight=640\niWindowedDisplayX=%d\niWindowedDisplayY=40\n"
                             % (20 + 980 * i)).encode())
    check(hashlib.sha256((GAME / CLIENT).read_bytes()).hexdigest() == CLIENT_SHA, "Cliente original inesperado.")
    print("Prueba lista en", ROOT, flush=True)


def launch(slot=2, restore=None):
    # Handle unreadable or zero-length files before WSE can mistake them
    # for a new character. --prepare never modifies any existing saves.
    idle()
    campaigns = Campaigns(SERVER, MODULE)
    campaigns.activate(slot, restore, recover_characters)
    for client in CLIENTS:
        campaigns.client(client, slot)
    env = dict(os.environ, COOP_BATTLE_SLOT="0", COOP_DEBUG_REVEAL="1",
               WT_CAMPAIGN_PYTHON=sys.executable, COOP_SAVE_NO=str(slot))
    for exe, cfg, extra in ((CAMPAIGN, "CampaignCoop", ["--load-game", "--save-no", str(slot)]),
                            (BATTLE, "BattleServer_0", [])):
        proc = subprocess.Popen([str(SERVER / exe), "--config-path", cfg + ".ini",
                                 "-r", "Configs\\" + cfg + ".txt", "--module", MODULE] + extra,
                                cwd=SERVER, env=env)
        time.sleep(3)
        check(proc.poll() is None, "No arranco " + exe)
    print("Crea perfiles distintos: WT_Prueba1 y WT_Prueba2. Entra en Multijugador > LAN > WTTestCampaign.", flush=True)
    for folder in CLIENTS:
        profile = folder / "AppData"
        profile.mkdir(exist_ok=True)
        proc = subprocess.Popen([str(folder / CLIENT), "--config-path", str(folder / "player.ini"),
                                 "--module", MODULE], cwd=folder, env=dict(env, APPDATA=str(profile)))
        time.sleep(3)
        check(proc.poll() is None, "No arranco " + folder.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true", help="Preparar y verificar sin abrir el juego")
    parser.add_argument("--slot", type=int, choices=range(9), default=2)
    parser.add_argument("--restore", help="Identificador save-... o latest")
    parser.add_argument("--list", action="store_true", help="Listar copias completas")
    try:
        args = parser.parse_args()
        if args.list:
            for name in Campaigns(SERVER, MODULE).history(args.slot):
                print(name, time.ctime(int(name[5:]) / 1e9))
            sys.exit(0)
        prepare()
        if not args.prepare:
            launch(args.slot, args.restore)
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print("ERROR:", error, file=sys.stderr)
        sys.exit(1)
