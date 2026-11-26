"""Create separate bare PCB and assembly packages after KiCad checks pass."""
import json
import shutil
import subprocess
import sys
from pathlib import Path


CLI = Path(r"C:\Program Files\KiCad\9.0\bin\kicad-cli.exe")
GERBER_LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts"


def run(*args):
    result = subprocess.run([str(CLI), *map(str, args)], capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    print(result.stdout.strip())


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent
    pcb = root / "T1S_W5500_Lite.kicad_pcb"
    schematic = pcb.with_suffix(".kicad_sch")
    for report, args, lists in [
        ("erc.json", ("sch", "erc", schematic), ("sheets",)),
        ("drc.json", ("pcb", "drc", "--schematic-parity", pcb),
         ("violations", "unconnected_items", "schematic_parity")),
    ]:
        output = root / report
        run(*args[:-1], "--severity-all", "--exit-code-violations",
            "--format", "json", "-o", output, args[-1])
        data = json.loads(output.read_text(encoding="utf-8"))
        if report == "erc.json":
            issues = [v for sheet in data["sheets"] for v in sheet["violations"]]
        else:
            issues = [v for key in lists for v in data[key]]
        if issues:
            raise RuntimeError(f"{report} contains {len(issues)} issues")

    output = root / "fabrication"
    output.mkdir(exist_ok=True)
    run("pcb", "export", "gerbers", "--layers", GERBER_LAYERS,
        "--subtract-soldermask", "-o", output, pcb)
    run("pcb", "export", "drill", "--excellon-separate-th", "-o", output, pcb)
    shutil.make_archive(str(root / "T1S_W5500_Lite_bare_PCB"), "zip", output)

    assembly = root / "assembly"
    assembly.mkdir(exist_ok=True)
    run("pcb", "export", "gerbers", "--layers", "F.Paste,B.Paste", "-o", assembly, pcb)
    run("pcb", "export", "pos", "--side", "both", "--format", "csv",
        "--units", "mm", "--smd-only", "--exclude-dnp",
        "-o", assembly / "positions.csv", pcb)
    shutil.copyfile(root / "bom.csv", assembly / "bom.csv")


if __name__ == "__main__":
    main()
