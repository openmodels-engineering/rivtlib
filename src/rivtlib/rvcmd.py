# python #!
import csv
import os
import sys
import textwrap
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
import sympy as sp
import tabulate
from fastcore.utils import store_attr

from rivtlib import rst2md
from rivtlib.rvunits import *
from rivtlib.unum.core import Unum

tabulate.PRESERVE_WHITESPACE = True


class Cmd:
    """read, write and format files in rv.I and rv.V

    Methods:

     API            Command                                                      File Types
    ---------  ------------------------------------------------------------- ------------------------
    rv.I        | TEXT | file name | type                                     :ref:`Text file`
    rv.I, V     | IMAGE | file name | caption, scale, num;non, time;not       :ref:`Image file`
    rv.I, V     | IMAGE2 | file1, file2 | c1,c2,s1,s2,n1,n2                   :ref:`Adjacent images`
    rv.I, V     | TABLE | file name | title,width,head;nohead,num;non         :ref:`Table file`
    rv.V        | RVTABLE | file name | title, width, num;non                 :ref:`rvtable file`
    rv.V        | FUNCTION | function name | args, var, type, label           :ref:`Function value`
    rv.T        | COPY | abs src path | abs dest path | file pattern          :ref:`Copy file`
    rv.T        | SHELL | abs file path | os, wait                            :ref:`Shell file`
    rv.T        | CHECKOS | logfilename | override                            :ref:`Check OS
    """

    def __init__(self, stS, fD, lD, rivtD, rivL, parL, vardescD):
        """command object

        Args:
            fD (dict): folders
            lD (dict): labels
            rivtD (dict): values
            rivL (list): values for export
            parL ( list): parameter list

        Vars:
            uS (str): utf string
            rS (str): rst string
            mS (str): markdown string
        """
        # region
        store_attr()
        sp.init_printing(use_unicode=True)

        self.file2L = parL[1].split(",")  # for image2
        self.cmdfileS = parL[1].strip()
        self.parS = parL[2].strip()
        self.uS = ""
        self.rS = ""
        self.wI = self.lD["widthI"]
        self.rivtD = rivtD
        # endregion

    def cmdx(self, cmdS):
        """call command

        Args:
            cmdS (str): command keyword

        Returns:
            uS, rS, tS, lS, fD, lD, rivtD, rivL
        """
        method = getattr(self, cmdS)
        method()

        return self.mD

    def _rst_rel_path(self, fileP):
        """Return a portable path relative to report path to use inside generated RST directives."""
        srcP = Path(fileP)
        rst_rootP = Path(self.fD.get("rstdocsP", self.fD["reptP"]))
        try:
            relS = os.path.relpath(srcP, rst_rootP)
            return Path(relS).as_posix()
        except ValueError:
            # Fallback for mixed-drive local paths on Windows.
            return srcP.as_posix()

    def wrap_pad(self, sentences, width=20):
        # Step 1: Wrap all sentences into lists of lines
        wrapped_data = [textwrap.wrap(s, width=width) for s in sentences]

        # Step 2: Identify the maximum number of lines
        max_height = max(len(lines) for lines in wrapped_data)

        # Step 3: Pad shorter sentences with empty lines to match max_height
        padded_data = []
        for lines in wrapped_data:
            # Create a copy and add empty strings until length matches max_height
            padded = lines + ["-"] * (max_height - len(lines))
            padded_data.append(padded)

        return padded_data

    def SCRIPT(self):
        """insert text

        | TEXT | rel. pth |  plain; rivt

        "text",  # format literal
        "boldn",  # insert bold text with indent
        "italicn",  # insert italic text with indent
        "wrapn",  # wrap with indent
        "python",  # print python code block
        "ruby",  # print ruby code block
        """
        # region
        if self.lD["reptflagS"] == "chapter":
            insP = Path(self.fD["reptP"], "data", self.cmdfileS)
            inspS = str(insP.as_posix())
        else:
            insP = Path(self.fD["reptP"], "rvsrc", "data", self.cmdfileS)
            inspS = str(insP.as_posix())
        with open(insP, encoding="utf-8") as fileO:
            fileS = fileO.read()
        typS = self.parS.strip()
        # endregion

        if "bold" in typS.strip():
            """bold text block"""
            n = int(typS.split("bold")[1].strip())
            utS = ttS = fileS
            riS = "**" + fileS.strip() + "**"
            riS = textwrap.indent(riS, " " * n)
            rtS = "\n\n" + riS + "\n\n"
            ltS = ""

        elif "italic" in typS.strip():
            """italic text block"""
            n = int(typS.split("italic")[1].strip())
            utS = ttS = fileS
            riS = "*" + fileS.strip() + "*"
            riS = textwrap.indent(riS, " " * n)
            rtS = "\n\n" + riS + "\n\n"
            ltS = ""

        elif "indent" in typS.strip():
            """indent text block"""
            n = int(typS.split("indent")[1].strip())
            paraL = fileS.split("\n\n")
            blkS = ""
            for ln in paraL:
                ln = ln.lstrip("\n")
                ln = ln.replace("\n", " ")
                blkS += textwrap.indent(blkS, prefix=n * " ") + "\n\n"

        elif "wrap" in typS.strip():
            """wrap text block"""
            paraL = fileS.split("\n\n")
            blkS = ""
            for ln in paraL:
                ln = ln.lstrip("\n")
                ln = ln.replace("\n", " ")
                blkS += textwrap.fill(ln, 80) + "\n\n"

        elif "note" in typS.strip():
            """note text block"""
            paraL = fileS.split("\n\n")
            blkS = ""
            for ln in paraL:
                ln = ln.lstrip("\n")
                ln = ln.replace("\n", " ")
                blkS += textwrap.fill(ln, 80) + "\n\n"
            utS = ttS = blkS
            rtS = (
                "\n"
                + "\n.. note::  "
                + "\n\n"
                + textwrap.indent(blkS, prefix=n * " ")
                + "\n"
            )
            ltS = ""

        elif "text" in typS.strip():
            """literal text block"""
            utS = ttS = fileS
            rtS = (
                "\n\n.. code-block:: text \n\n"
                + textwrap.indent(fileS, "        ")
                + "\n\n"
            )
            ltS = ""

        self.mD = {
            "uS": utS,
            "rS": rtS,
            "tS": ttS,
            "lS": ltS,
            "lD": self.lD,
            "fD": self.fD,
            "rivtD": self.rivtD,
            "rivL": self.rivL,
        }

    def IMAGE(self):
        """insert image

        | IMAGE | rel. path file | caption, scale, num;non
        """
        # region
        lablS = ""
        parL = self.parS.split(",")
        capS = parL[0].strip()
        scS = parL[1].strip()
        figS = parL[2].strip()
        timS = parL[3].strip()
        if self.lD["reptflagS"] == "doc":
            if Path(self.cmdfileS).parts[0] == "image":
                rst_imgS = self._rst_rel_path(Path("rvsrc", self.cmdfileS))
            elif Path(self.cmdfileS).parts[0] == "img":
                rst_imgS = self._rst_rel_path(Path("_rvstor", self.cmdfileS))
        elif self.lD["reptflagS"] == "chapter":
            rst_imgS = self._rst_rel_path("image", self.cmdfileS)
        if capS == "--":
            capS = ""
        if figS == "num":
            numS = str(self.lD["figI"])
            self.lD["figI"] = int(numS) + 1
            snumS = str(self.lD["secnumI"])
            lablS = "**Fig. " + snumS + "." + numS + "** - "
            lablxS = "Fig. " + snumS + "." + numS + " - "
        else:
            lablS = ""
        lablS = lablS + capS + " "
        bordS = " " * 10 + "-" * 40 + "\n"
        if timS.strip() != "--":
            timeS = " | time: " + timS.strip()
        else:
            timeS = " "
        uS = (
            bordS
            + lablxS
            + capS
            + f" [file: {self.cmdfileS}{timeS} ]\n"
            + bordS
        )
        rS = f"""
.. figure:: {rst_imgS}
   :width: {scS}%
   :align: center

   {lablS} {timeS}
    

"""
        mS = rst2md.rst_to_md(rS)
        self.mD = {
            "uS": uS,
            "rS": rS,
            "mS": mS,
            "lD": self.lD,
            "rivL": self.rivL,
            "rivtD": self.rivtD,
        }
        # endregion

    def IMAGE2(self):
        """insert side by side images

        |IMG2| rel. pth, rel. pth | sf1, sf2, c1, c2 (_[F])
        """
        # region
        # print(f"{parS=}")

        file1S = self.file2L[0].strip()
        file2S = self.file2L[1].strip()
        if self.lD["reptflagS"] == "doc":
            if Path(self.cmdfileS).parts[0] == "image":
                rst_img1S = self._rst_rel_path(Path("rvsrc", file1S))
                rst_img2S = self._rst_rel_path(Path("rvsrc", file2S))
            elif Path(self.cmdfileS).parts[0] == "img":
                rst_img1S = self._rst_rel_path(Path("_rvstor", file1S))
                rst_img2S = self._rst_rel_path(Path("_rvstor", file2S))
            elif self.lD["reptflagS"] == "chapter":
                rst_img1S = self._rst_rel_path("rvsrc", self.cmdfileS)
                rst_img2S = self._rst_rel_path("rvsrc", self.cmdfileS)
        parL = self.parS.split(",")
        cap1S = parL[0].strip()
        cap2S = parL[1].strip()
        scale1S = parL[2].strip()
        scale2S = parL[3].strip()
        fig1S = parL[4].strip()
        fig2S = parL[5].strip()
        if cap1S == "--":
            cap1S = ""
        if cap2S == "--":
            cap2S = ""
        if fig1S == "num":
            num1S = str(self.lD["figI"])
            self.lD["figI"] = int(num1S) + 1
            snumS = str(self.lD["secnumI"])
            labl1S = "**Fig. " + snumS + "." + num1S + " -** " + cap1S + " "
            labl1xS = "Fig. " + snumS + "." + num1S + " - " + cap1S + " "
        else:
            labl1S = ""
            labl1xS = ""
        if fig2S == "num":
            num2S = str(self.lD["figI"])
            self.lD["figI"] = int(num2S) + 1
            snumS = str(self.lD["secnumI"])
            labl2S = "**Fig. " + snumS + "." + num2S + " -** " + cap2S + " "
            labl2xS = "Fig. " + snumS + "." + num2S + " - " + cap2S + " "
        else:
            labl2S = ""
            labl2xS = ""
        bordS = " " * 10 + "-" * 40 + "\n"
        uS = f"{bordS}{labl1xS} | {labl2xS}\nfiles: {self.cmdfileS} \n{bordS}\n"
        rS = f"""
.. list-table::
    :widths: {scale1S} {scale2S}
    :header-rows: 0

    * - .. figure:: {rst_img1S}
          :width: 100%

          {labl1S}
      - .. figure:: {rst_img2S}
          :width: 100%
            
          {labl2S}

                     
"""
        mS = rst2md.rst_to_md(rS)

        self.mD = {
            "uS": uS,
            "rS": rS,
            "mS": mS,
            "lD": self.lD,
            "rivL": self.rivL,
            "rivtD": self.rivtD,
        }
        # endregion

    def TABLE(self):
        """insert table

            | TABLE | file | title, width, head;nohead, num;non

        Returns:
            mD{dict)}

        """
        # region
        parL = self.parS.split(",")
        titleS = parL[0].strip()
        if titleS == "--":
            titleS = ""
        maxwI = int(parL[1].strip())  # max col. width
        numS = parL[3].strip()
        fiS = " [file: " + self.cmdfileS + "]" + "\n\n"
        if numS == "num":
            tnumI = int(self.lD["tableI"])
            self.lD["tableI"] = tnumI + 1
            snumS = str(self.lD["secnumI"])
            utlS = "\nTable " + snumS + "." + str(tnumI) + ": " + titleS
            rtlS = "\n**Table " + snumS + "." + str(tnumI) + "**: " + titleS
            xtlS = utlS + fiS  # file path text
        else:
            utlS = "\nTable : " + titleS
            rtlS = "\n**Table**: " + titleS
            xtlS = utlS + fiS  # file path - text
        if self.lD["reptflagS"] == "chapter":
            insP = Path(self.fD["reptP"], "data", self.cmdfileS)
            inspS = str(insP.as_posix())
        else:
            insP = Path(self.fD["reptP"], "rvsrc", "data", self.cmdfileS)
            inspS = str(insP.as_posix())
        extS = insP.suffix  # file extension
        readL = []
        if extS == ".csv":  # read csv file
            with open(inspS) as csvfile:
                reader = csv.reader(csvfile)
                for row in reader:
                    # print(f"{row=}")
                    if row and row[0].startswith("#"):
                        continue
                    else:
                        readL.append(row)
        elif extS == "xlsx":  # read xls file
            pDF1 = pd.read_excel(self.pthS, header=None)
            readL = pDF1.values.tolist()
        if parL[2].strip() == "head":
            flgS = "firstrow"
        else:
            flgS = "None"
        sys.stdout.flush()
        old_stdout = sys.stdout
        output = StringIO()
        output.write(
            tabulate.tabulate(
                readL,
                tablefmt="rst",
                headers=flgS,
                numalign="decimal",
                maxcolwidths=maxwI,
                colglobalalign="left",
            )
        )
        uS = output.getvalue()
        sys.stdout = old_stdout

        utS = rtS = ttS = ""
        utS = utlS + "\n\n" + uS + "\n"
        rtS = rtlS + "\n\n" + uS + "\n"
        ttS = xtlS + "\n\n" + uS + "\n"

        self.mD = {
            "uS": utS,
            "rS": rtS,
            "tS": ttS,
            "lD": self.lD,
            "fD": self.fD,
            "rivtD": self.rivtD,
            "rivL": self.rivL,
        }
        # endregion

    def RVTABLE(self):
        """read file from rvsrc/data or _rvstor/dat and insert values

        | RVTABLE | file name | title, width
        """
        # region
        fuS = self.cmdfileS
        if self.lD["reptflagS"] == "chapter":
            if Path(self.cmdfileS).parent == Path("dat"):
                insP = Path(self.fD["reptP"], "rvstor", self.cmdfileS)
            if Path(self.cmdfileS).parent == Path("data"):
                insP = Path(self.fD["reptP"], "rvsrc", self.cmdfileS)
        if self.lD["reptflagS"] == "doc":
            if Path(self.cmdfileS).parent == Path("dat"):
                insP = Path(self.fD["reptP"], "rvstor", self.cmdfileS)
            if Path(self.cmdfileS).parent == Path("data"):
                insP = Path(self.fD["reptP"], "rvsrc", self.cmdfileS)
        inspS = str(insP.as_posix())
        parL = self.parS.split(",")
        titleS = parL[0].strip()
        tnumI = int(self.lD["tableI"])
        self.lD["tableI"] = tnumI + 1
        secnumS = str(self.lD["secnumI"])
        fillS = secnumS + "." + str(tnumI)
        titleS = parL[0].strip() + fuS + "\n"
        titlerS = parL[0].strip() + fuS + "\n\n"
        if titleS[0:2] == "--":
            utlS = " (" + fuS + ")\n"
            xtlS = " (" + fuS + ")\n"
            rtlS = " (" + fuS + ")\n\n"
        else:
            utlS = xtlS = "\nTable " + fillS + ": " + titleS
            rtlS = "|\n\n**Table " + fillS + "**: " + titlerS
        with open(insP) as csvfile:
            readL = list(csv.reader(csvfile))
        tbL = []
        for vaL in readL:
            # print(f"{vaL=}")
            if len(vaL) != 5:
                continue
            eqS = vaL[0].strip()
            varS = vaL[0].split("=")[0].strip()
            valS = vaL[0].split("=")[1].strip()
            unit1S, unit2S = vaL[1], vaL[2]
            dec1S, descripS = vaL[3].strip(), vaL[4].strip()
            decS = "%." + dec1S + "f"
            Unum.set_format(value_format=decS, auto_norm=True, unitless="")
            if unit1S != "-":
                if isinstance(eval(valS), list):
                    val1U = np.array(eval(valS)) * eval(unit1S)
                    val2U = [varS.cast_unit(eval(unit2S)) for varS in val1U]
                else:
                    eqS = varS + " = " + valS
                    try:
                        exec(eqS, globals(), self.rivtD)
                    except ValueError as ve:
                        print(f"A ValueError occurred: {ve}")
                    except Exception as e:
                        print(f"An unexpected error occurred: {e}")
                    valU = eval(varS, globals(), self.rivtD)
                    val1U = str(valU.cast_unit(eval(unit1S)))
                    val2U = str(valU.cast_unit(eval(unit2S)))
            else:
                eqS = varS + " = " + valS
                exec(eqS, globals(), self.rivtD)
                valU = eval(varS)
                val1U = str(valU)
                val2U = str(valU)
            tbL.append([varS, val1U, val2U, descripS])
        # print("tbl", tbL)
        for ln in readL:
            symS = str(ln[0].split("=")[0].strip())
            self.vardescD[symS] = ln[4].strip()
        tblfmt = "rst"
        hdrvL = ["variable", "value", "[value]", "description"]
        sys.stdout.flush()
        old_stdout = sys.stdout
        output = StringIO()
        output.write(
            tabulate.tabulate(
                tbL,
                tablefmt=tblfmt,
                headers=hdrvL,
                showindex=False,
                colglobalalign="left",
            )
        )
        outS = output.getvalue()
        sys.stdout = old_stdout
        sys.stdout.flush()
        # pthxS = str(Path(*Path(pthS).parts[-3:]))
        uS = utlS + outS + "\n\n"
        rS = rtlS + outS + "\n\n"
        tS = xtlS + outS + "\n"
        lS = ""

        self.mD = {
            "uS": uS,
            "rS": rS,
            "tS": tS,
            "lS": lS,
            "lD": self.lD,
            "rivL": self.rivL,
            "rivtD": self.rivtD,
        }

        return self.mD, self.vardescD

        # endregion

    def FUNCTION(self):
        """load functions into rivtD

           | FUNCTION | file | title

        Returns:
            uS, rS, tS, fD, lD, rivtD, rivL
        """

        # region
        fuS = self.cmdfileS
        if self.lD["reptflagS"] == "chapter":
            insP = Path(self.fD["reptP"], "script", self.cmdfileS)
            inspS = str(insP.as_posix())
        else:
            insP = Path(self.fD["reptP"], "rvsrc", "script", self.cmdfileS)
            inspS = str(insP.as_posix())
        tnumI = int(self.lD["tableI"])
        self.lD["tableI"] = tnumI + 1
        sectnumS = str(self.lD["secnumI"])
        fillS = sectnumS + "." + str(tnumI)
        with open(inspS, encoding="utf-8") as f10:
            pyscriptS = f10.read()
        # print(pyscriptS)
        exec(pyscriptS, self.rivtD)  # exec script
        # print(self.rivtD)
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
            rlS = " (" + fuS + ")\n\n"
        else:
            ulS = "\nTable " + fillS + ": " + titleS
            tlS = "\nTable " + fillS + ": (from file)"
            rlS = "\n**Table " + fillS + "**: " + titlerS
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

        self.mD = {
            "uS": uS,
            "rS": rS,
            "tS": tS,
            "lD": self.lD,
            "rivL": self.rivL,
            "rivtD": self.rivtD,
        }
        # endregion
