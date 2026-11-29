"""Configura y abre el kiosco de demostracion en Windows."""

import argparse
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path


PROYECTO = Path(__file__).resolve().parent

GUARDAR_CREDENCIAL = r"""
$ErrorActionPreference = 'Stop'
$usuario = (Read-Host 'Gmail emisor').Trim()
if (-not $usuario) { throw 'Falta el correo emisor.' }
$clave = Read-Host 'Contrasena de aplicacion de Google' -AsSecureString
if ($clave.Length -eq 0) { throw 'Falta la contrasena de aplicacion.' }
[System.Management.Automation.PSCredential]::new($usuario, $clave) |
    Export-Clixml -LiteralPath $env:PASE_INICIO_CREDENCIAL
"""

CREAR_ACCESOS = r"""
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell

foreach ($nombre in 'DesktopDirectory', 'Startup') {
    $carpeta = [Environment]::GetFolderPath($nombre)
    $acceso = $shell.CreateShortcut((Join-Path $carpeta 'Pase Inteligente Escolar.lnk'))
    $acceso.TargetPath = $env:PASE_INICIO_PYTHON
    $acceso.Arguments = $env:PASE_INICIO_ARGUMENTOS
    $acceso.WorkingDirectory = $env:PASE_INICIO_PROYECTO
    $acceso.Save()
}
"""

ABRIR_KIOSCO = r"""
$ErrorActionPreference = 'Stop'
$credencial = Import-Clixml -LiteralPath $env:PASE_INICIO_CREDENCIAL
$env:SMTP_USER = $credencial.UserName

try {
    $env:SMTP_PASSWORD = $credencial.GetNetworkCredential().Password -replace '\s', ''
    & $env:PASE_INICIO_PYTHON kiosco.py --camara $env:PASE_INICIO_CAMARA --umbral 60 --enviar-aviso
    exit $LASTEXITCODE
} finally {
    Remove-Item Env:SMTP_PASSWORD -ErrorAction SilentlyContinue
}
"""


def powershell(comando, entorno):
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", comando],
        cwd=PROYECTO,
        env=entorno,
        check=True,
    )


def configurar(archivo, credencial, entorno):
    camara = int(input("Indice de la camara que ya probaste [0]: ").strip() or "0")
    if camara < 0:
        raise ValueError("El indice de la camara debe ser cero o mayor.")

    obs = None
    if input("Iniciar OBS y su camara virtual con el kiosco [s/N]: ").strip().lower() == "s":
        sugerida = Path(os.environ["ProgramFiles"]) / "obs-studio/bin/64bit/obs64.exe"
        if sugerida.is_file():
            obs = sugerida
        else:
            obs = Path(input("Ruta completa de obs64.exe: ").strip().strip('"'))
            if not obs.is_absolute() or not obs.is_file():
                raise ValueError("No se encontro obs64.exe en esa ruta.")

    archivo.parent.mkdir(parents=True, exist_ok=True)
    if not credencial.is_file():
        powershell(GUARDAR_CREDENCIAL, entorno)

    archivo.write_text(
        json.dumps({"camara": camara, "obs": str(obs) if obs is not None else None}, indent=2),
        encoding="utf-8",
    )

    entorno["PASE_INICIO_ARGUMENTOS"] = subprocess.list2cmdline(
        [str(Path(__file__).resolve())]
    )
    powershell(CREAR_ACCESOS, entorno)
    print("Listo. Usa el acceso directo del escritorio para probar el arranque.")


def iniciar(archivo, credencial, entorno):
    if not archivo.is_file() or not credencial.is_file():
        raise ValueError("Primero abre Configurar-kiosco.cmd.")

    ajustes = json.loads(archivo.read_text(encoding="utf-8"))
    entorno["PASE_INICIO_CAMARA"] = str(ajustes["camara"])

    if ajustes["obs"]:
        obs = Path(ajustes["obs"])
        procesos = subprocess.check_output(["tasklist.exe", "/FI", "IMAGENAME eq obs64.exe"])
        if b"obs64.exe" not in procesos.lower():
            subprocess.Popen([str(obs), "--startvirtualcam"], cwd=obs.parent)
            time.sleep(10)

    host = entorno.get("DB_HOST", "localhost")
    for _ in range(30):
        try:
            with socket.create_connection((host, 3306), timeout=1):
                break
        except OSError:
            time.sleep(1)
    else:
        raise ValueError("MySQL no responde en el puerto 3306. Revisa el servicio de XAMPP.")

    powershell(ABRIR_KIOSCO, entorno)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configurar", action="store_true")
    args = parser.parse_args()

    try:
        if os.name != "nt" or not (PROYECTO / "kiosco.py").is_file():
            raise ValueError("Coloca estos archivos junto a kiosco.py en Windows.")

        carpeta = Path(os.environ["LOCALAPPDATA"]) / "PaseInteligenteEscolar"
        archivo = carpeta / "inicio.json"
        credencial = carpeta / "smtp.xml"

        entorno = os.environ.copy()
        entorno["PASE_INICIO_CREDENCIAL"] = str(credencial)
        entorno["PASE_INICIO_PYTHON"] = sys.executable
        entorno["PASE_INICIO_PROYECTO"] = str(PROYECTO)

        if args.configurar:
            configurar(archivo, credencial, entorno)
        else:
            iniciar(archivo, credencial, entorno)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Error de inicio: {error}", file=sys.stderr)
        if not args.configurar:
            input("Presiona Enter para cerrar.")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())