"""Atalho na area de trabalho para quem instalou pelo npm.

Quem clona o repositorio tem o scripts/install.ps1, que cria o atalho. Quem
instala pelo npm nao tem o instalador: o comando `ccwidget atalho` faz o
mesmo -- pythonw.exe (sem janela de console) abrindo o run_widget.pyw do
pacote, com o icone do mascote.

O atalho e criado pelo proprio Windows (WScript.Shell via PowerShell), sem
dependencia extra. Nada roda na inicializacao do sistema.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ICONE = Path(__file__).resolve().with_name("cc-widget.ico")
# raiz que tem o run_widget.pyw: o clone do repositorio ou o pacote do npm
RAIZ = Path(__file__).resolve().parents[1]


def pythonw() -> Path:
    """pythonw.exe do mesmo Python que esta rodando (o que o lancador do npm escolheu, se for o caso)."""
    exe = Path(sys.executable)
    candidato = exe.with_name("pythonw.exe")
    return candidato if candidato.exists() else exe


def _ps(texto: str) -> str:
    """Escapa um valor para uma string entre aspas simples do PowerShell."""
    return "'" + texto.replace("'", "''") + "'"


def argumentos() -> tuple[str, Path | None]:
    """O que o atalho passa ao pythonw e a pasta de trabalho.

    Com o run_widget.pyw ao lado do pacote (clone ou npm), abre por ele, que poe
    a pasta no sys.path. Sem ele, `-m ccwidget` (pacote ja importavel).
    """
    pyw = RAIZ / "run_widget.pyw"
    if pyw.exists():
        return f'"{pyw}"', RAIZ
    return "-m ccwidget", None


def script_do_atalho(alvo: Path, icone: Path, nome: str = "CC Widget", args: str = "-m ccwidget", pasta: Path | None = None) -> str:
    """O PowerShell que cria o atalho. Separado para poder ser conferido em teste."""
    return (
        "$desk = [Environment]::GetFolderPath('Desktop'); "
        f"$link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desk {_ps(nome + '.lnk')})); "
        f"$link.TargetPath = {_ps(str(alvo))}; "
        f"$link.Arguments = {_ps(args)}; "
        + (f"$link.WorkingDirectory = {_ps(str(pasta))}; " if pasta else "$link.WorkingDirectory = [Environment]::GetFolderPath('UserProfile'); ")
        + "$link.Description = 'CC Widget - uso do Claude Code'; "
        + (f"$link.IconLocation = {_ps(str(icone) + ',0')}; " if icone.exists() else "")
        + "$link.Save(); Write-Output (Join-Path $desk "
        + _ps(nome + ".lnk")
        + ")"
    )


def criar() -> int:
    if sys.platform != "win32":
        print("O atalho e so para Windows. Abra com: python -m ccwidget")
        return 1
    args, pasta = argumentos()
    if "node_modules" in str(RAIZ) and "_npx" in str(RAIZ):
        print("Aviso: rodando pelo npx, a pasta do widget e temporaria e o atalho pode parar de")
        print("funcionar quando o cache do npm for limpo. Para um atalho fixo:")
        print("  npm install -g @luis-lhgdf/claudecode-usage-widget   e depois   ccwidget atalho")
    try:
        saida = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", script_do_atalho(pythonw(), ICONE, args=args, pasta=pasta)],
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
    except (OSError, subprocess.SubprocessError) as erro:
        print(f"Nao consegui criar o atalho: {erro}")
        return 1
    print(f"Atalho criado: {saida.stdout.strip()}")
    return 0
