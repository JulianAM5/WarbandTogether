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

PROJECT = Path(__file__).resolve().parents[1]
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


def test_asi():
    # Build with no automatic deployment to Steam. The normal build scripts
    # remove intermediate .obj files, so run them in a private source tree.
    h = hashlib.sha256()
    for f in sorted((PROJECT / "src").rglob("*")) + [PROJECT / "build/build.bat"]:
        if f.is_file():
            h.update(f.read_bytes())
    dest = ROOT / "client-test.asi"
    stamp = ROOT / "client-test.sha256"
    if dest.exists() and stamp.exists() and stamp.read_text() == h.hexdigest() + hashlib.sha256(dest.read_bytes()).hexdigest():
        return dest
    print("Compilando el cliente LAN de pruebas...", flush=True)
    with tempfile.TemporaryDirectory(prefix="wt-local-") as tmp:
        work = Path(tmp)
        for folder in ("src", "build"):
            shutil.copytree(PROJECT / folder, work / folder)
        env = dict(os.environ, GAMEDIR=str(work), CL="/DWT_LOCAL_TWO_PLAYERS")
        subprocess.run(["cmd.exe", "/d", "/c", r"build\build.bat"], cwd=work,
                       env=env, check=True, stdout=(ROOT / "build.log").open("wb"), stderr=subprocess.STDOUT)
        data = (work / "bin/warband_coop.asi").read_bytes()
        check(b"[test] LAN only" in data, "La compilacion no activo el modo local.")
        replace(dest, data)
        replace(stamp, (h.hexdigest() + hashlib.sha256(data).hexdigest()).encode())
    return dest


def files_under(folder):
    for f in folder.rglob("*"):
        if f.is_file() and f.suffix.lower() not in (".sav", ".wsedict", ".log", ".dmp"):
            yield f


def prepare():
    idle()
    raw = bytearray((GAME / CLIENT).read_bytes())
    check(hashlib.sha256(raw).hexdigest() == CLIENT_SHA and raw[0x21DCB9] == 0x75,
          "Version WSE2 no reconocida. No se modificara el ejecutable.")
    guard()
    # Development multi-instance switch, applied only to the private clients.
    raw[0x21DCB9] = 0xEB
    asi = test_asi().read_bytes()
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
    module = GAME / "Modules/NativeCoop"
    for folder in (SERVER, *CLIENTS):
        for f in GAME.iterdir():
            if f.is_file() and (f.suffix.lower() in (".dll", ".fx", ".fxo", ".pp", ".bmp", ".h")
                                or f.name in ("input.ini", "warband_compatibility.ini", "steam_appid.txt")):
                replace(folder / f.name, f.read_bytes())
        for f in files_under(module):
            rel = f.relative_to(module)
            if rel.parts[0].lower() not in ("wse", "savegames"):
                replace(folder / "Modules" / MODULE / rel, f.read_bytes())
        cfg = (PROJECT / "deploy/coop.ini").read_text().replace("Module=NativeCoop", "Module=" + MODULE)
        check("Module=" + MODULE in cfg and "HostIP=127.0.0.1" in cfg, "Configuracion de prueba invalida.")
        replace(folder / "coop.ini", cfg.encode("ascii"))
    for exe in (CAMPAIGN, BATTLE):
        replace(SERVER / exe, (GAME / exe).read_bytes())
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


def launch():
    env = dict(os.environ, COOP_BATTLE_SLOT="0", COOP_DEBUG_REVEAL="1")
    for exe, cfg, extra in ((CAMPAIGN, "CampaignCoop", ["--load-game", "--save-no", "2"]),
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
    try:
        prepare_only = parser.parse_args().prepare
        prepare()
        if not prepare_only:
            launch()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print("ERROR:", error, file=sys.stderr)
        sys.exit(1)
