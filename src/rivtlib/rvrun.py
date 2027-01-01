"""execute scripts"""

import sys
from io import StringIO
from pathlib import Path

from tabulate import tabulate

from rivtlib import rst2md


def run_script(typeS, scriptS, fD):
    """run script"""
    method = globals()[typeS + "x"]
    mD = method(scriptS, fD)

    return mD["uS"], mD["rS"], mD["mS"]


def pythonx(scriptS, fD):
    """execute Python script"""
    # look for merge
    scriptL = scriptS.split("\n")
    codeS = """"""
    for ln in scriptL:
        if "# mergefile" in ln:
            fnameS = ln.split("# mergefile")[1].strip()
            fnameS = fnameS.split("|")[0].strip()
            fnameP = Path(fD["srcP"], "script", fnameS)
            with open(fnameP, encoding="utf-8") as f1:
                codeS += f1.read()
        elif "[_img_]" in ln:
            ln = ln.replace("[_img_]", "r'" + str(fD["storP"]) + "\\img\\")
            codeS += ln[4:].strip() + "'\n"
        else:
            codeS += ln[4:] + "\n"
    # print(codeS)
    exec(codeS, globals())

    rS = """.. code python
    
    """
    rS += scriptS
    mS = rst2md.rst_to_md(rS)
    mD = {
        "uS": scriptS,
        "rS": rS,
        "mS": mS,
    }

    return mD


def pythonxy(self):
    """execute Python script

    | PYTHON | rel. path | reference
    """
    # region
    # print(f"{readL=}")
    fuS = self.fileS
    if self.lD["reptflagS"] == "chapter":
        insP = Path(self.fD["reptP"], "script", self.fileS)
        inspS = str(insP.as_posix())
    else:
        insP = Path(self.fD["reptP"], "rvsrc", "script", self.fileS)
        inspS = str(insP.as_posix())
    tnumI = int(self.lD["tableI"])
    self.lD["tableI"] = tnumI + 1
    sectnumS = str(self.lD["secnumI"])
    fillS = sectnumS + "." + str(tnumI)
    with open(inspS, encoding="utf-8") as f10:
        pyscriptS = f10.read()
    exec(pyscriptS, globals(), self.rivtD)
    tbL = []
    funcL = []
    docstrL = []
    docflg = False
    pyscriptL = pyscriptS.split("\n")
    for s in pyscriptL:
        if docflg:
            s = s.replace('"""', "")
            docstrL.append(s)
            docflg = False
        if s[0:3] == "def":
            s = s.replace("def", "")
            s = s.replace("**", "** ")
            s = s[:-1]
            funcL.append(s)
            docflg = True
    tbL = zip(funcL, docstrL)
    titleS = self.parS.strip() + " (" + fuS + ")\n"
    titlerS = self.parS.strip() + " (" + fuS + ")\n\n"
    if titleS[0:2] == "--":
        ulS = " (" + fuS + ")\n"
        tlS = "(from file)"
        rlS = llS = " (" + fuS + ")\n\n"
    else:
        ulS = "\nTable " + fillS + ": " + titleS
        tlS = "\nTable " + fillS + ": (from file)"
        rlS = llS = "\n**Table " + fillS + "**: " + titlerS
    tblfmt = "rst"
    hdrvL = ["Function", "Docstring"]
    sys.stdout.flush()
    old_stdout = sys.stdout
    output = StringIO()
    output.write(
        tabulate.tabulate(
            tbL,
            tablefmt=tblfmt,
            headers=hdrvL,
            showindex=False,
            maxcolwidths=50,
            colglobalalign="left",
        )
    )
    outS = output.getvalue()
    sys.stdout = old_stdout
    sys.stdout.flush()
    # pthxS = str(Path(*Path(pthS).parts[-3:]))
    uS = ulS + "\n" + outS + "\n"
    tS = tlS + "\n" + outS + "\n"
    rS = rlS + "\n" + outS + "\n"
    lS = llS + "\n" + outS + "\n"

    self.mD = {
        "uS": uS,
        "rS": rS,
        "tS": tS,
        "lS": lS,
        "lD": self.lD,
        "rivL": self.rivL,
        "rivtD": self.rivtD,
    }
    # endregion
