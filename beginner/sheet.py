"""Try spreadsheet formulas in a real spreadsheet (LibreOffice, headless).

    from sheet import calc
    calc(["=BINOM.DIST(14;20;0.7;0)", "=2+2"])   ->  ['0.1916...', '4']

Give rows of cells; a cell that starts with "=" is a formula.  Formulas use
commas as the book prints them.  Returns the same rows with values, as text.
Needs soffice on the PATH; raises if it is missing."""
import csv
import shutil
import subprocess
import tempfile
from pathlib import Path


def calc(rows):
    flat = rows and not isinstance(rows[0], (list, tuple))
    if flat:
        rows = [[cell] for cell in rows]
    soffice = shutil.which("soffice")
    if not soffice:
        raise RuntimeError("soffice (LibreOffice) is not on the PATH")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        src = tmp / "in.csv"
        with open(src, "w", newline="") as f:
            csv.writer(f).writerows(rows)
        out = tmp / "out"
        subprocess.run(
            [soffice, f"-env:UserInstallation=file://{tmp}/profile", "--headless",
             "--infilter=CSV:44,34,76,1,,1033,false,false", "--convert-to", "csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,true,false",
             "--outdir", str(out), str(src)],
            check=True, capture_output=True, timeout=180)
        with open(out / "in.csv", newline="") as f:
            got = list(csv.reader(f))
    return [r[0] for r in got] if flat else got


if __name__ == "__main__":
    print(calc(["=BINOM.DIST(14,20,0.7,FALSE)", "=2*ABS(NORM.DIST(10,6,2,TRUE)-0.5)",
                "=CHISQ.DIST(CHISQ.INV(0.969,1)+CHISQ.INV(0.962,1),2,TRUE)", "=POISSON.DIST(9,4,FALSE)",
                "=1/MIN(0.89,1-0.89)", "=LOG(0.89/(1-0.89),2)"]))
