# python #!
import sys
import textwrap
from io import StringIO

import sympy as sp
import tabulate
from fastcore.utils import store_attr
from sympy.abc import _clash2

from rivtlib import rst2md
from rivtlib.rvunits import *
from rivtlib.unum.core import Unum

tabulate.PRESERVE_WHITESPACE = True


class Asgn:
    """rval operations

    Methods:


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

    def veval(self, feqS):
        """eval rvar function and format

            a [EVAL] func() | unit, unit2, decimal | ref

        Returns:
            uS, r2S, rS, fD, lD, rivtD, rivL
        """
        # region
        self.enumI = int(self.lD["equI"])
        self.enumI += 1
        self.lD["equI"] = self.enumI
        snumS = str(self.lD["secnumI"])
        self.enumS = snumS + "." + str(self.enumI)
        lpL = feqS.split("|")
        eqS = lpL[0]
        eqS = eqS.replace(" [EVAL] ", " = ").strip()
        funcnmS = eqS.split("=")[1]
        funcnmS = funcnmS.split("(")[0].strip()
        unit1S, unit2S, dec1S = lpL[1].split(",")
        unit1S, unit2S, dec1S = unit1S.strip(), unit2S.strip(), dec1S.strip()
        ref1S = lpL[2].strip() + " [func: " + funcnmS + "]"
        refS = lpL[2].strip()
        decS = "%." + dec1S + "f"
        Unum.set_format(value_format=decS, auto_norm=True, unitless="")
        # print(dir(Unum.set_format))
        spL = eqS.split("=")  # ============== symbolic equation
        spS = "Eq(" + spL[0] + ",(" + spL[1] + "))"
        eq1S = sp.pretty(sp.sympify(spS, _clash2, evaluate=False))
        self.vardescD[spL[0].strip()] = refS
        # text
        eqxS = textwrap.indent(eq1S, chr(9474) + "     ")
        toptS = chr(9484) + "  Eq-" + self.enumS + " | " + ref1S + "\n"
        eqtS = toptS + chr(9474) + "\n" + eqxS + "\n" + chr(9492) + "\n"
        # rst
        eq1S = textwrap.indent(eq1S, "           ")
        erS = "\n\n**Eq. " + self.enumS + ":**  " + ref1S + "\n"
        self.vardescD[spL[0].strip()] = refS
        # print("*****", eqS)
        if unit1S != "--":  # =================== rivtD
            exec(eqS, self.rivtD)
        else:
            unit1S = unit2S = "m/m"
            exec(eqS, self.rivtD)
        valU = eval(spL[0], globals(), self.rivtD)
        self.rivtD[spL[0]] = valU
        val1U = valU.cast_unit(eval(unit1S))
        val2U = valU.cast_unit(eval(unit2S))
        eq2S = sp.pretty(sp.sympify(spL[0], _clash2, evaluate=False))  # results
        tbl1L = []  # ============ values table
        tbl2L = []
        hdr2L = []
        symeqO = sp.sympify(spL[1], _clash2, evaluate=False)
        symaO = symeqO.atoms(sp.Symbol)
        for vS in symaO:
            vS = sp.pretty(sp.sympify(vS, _clash2, evaluate=False))
            hdr2L.append(str(vS))
        for aO in symaO:
            a1U = eval(str(aO), globals(), self.rivtD)
            tbl2L.append(str(a1U))
        dL = []
        for aO in symaO:
            dL.append(self.vardescD[str(aO)])
        tblL = self.wrap_pad(dL)
        tbl1L = list(zip(*tblL))
        lnS = chr(8212) * 5
        lnL = (lnS,) * len(tbl1L[0])
        tbl1L.insert(0, lnL)
        tbl2L = [tbl2L]
        tbl3L = tbl2L + tbl1L
        tblfmt = "rst"
        sys.stdout.flush()
        old_stdout = sys.stdout
        output = StringIO()
        output.write(
            tabulate.tabulate(
                tbl3L,
                tablefmt=tblfmt,
                headers=hdr2L,
                showindex=False,
                colglobalalign="left",
            )
        )
        outputL = output.getvalue().split("\n")[1:]
        outputS = "\n".join(outputL).replace("=", chr(8212))
        eqrS = (
            "\n"
            + "\n.. code-block:: text \n\n"
            + eq1S
            + "\n\n           "
            + f"{eq2S} = {val1U}     [{eq2S}] = {val2U}   | {refS.strip()}\n\n"
            + textwrap.indent(outputS, "           ")
            + "\n\n"
            + erS
            + "\n|\n"
        )
        ureS = f"{eq2S} = {val1U}   [{eq2S}] = {val2U}  | {refS.strip()}"
        uS = tS = "\n" + eqtS + "\n" + ureS + "\n\n" + output.getvalue()
        rS = "\n" + eqrS + "\n\n"
        lS = ""
        sys.stdout = old_stdout
        sys.stdout.flush()

        # rivL append - for export
        ex2S = spL[0].strip() + " = " + str(val1U)
        exvS = f"{ex2S},{unit1S},{unit2S},{dec1S},{refS.strip()}"
        self.rivL.append(exvS)
        self.mD = {
            "uS": uS,
            "rS": rS,
            "tS": tS,
            "lS": lS,
            "lD": self.lD,
            "fD": self.fD,
            "rivtD": self.rivtD,
            "rivL": self.rivL,
        }
        return self.mD, self.vardescD
        # endregion

    def vdefine(self, deqS):
        """define value ==:

            a [IS] .5 * 2*IN | unit1, unit2, decimal | ref

            Collects successive rows until hitting a blank line

            Table is written in rvparse to _rvstor

        Returns:
            self.mD, tbL
        """
        # region
        tbL = []
        vaL = deqS.split("|")
        eqS = vaL[0].strip()
        eqS = eqS.replace(" [IS] ", " = ")
        varS = eqS.split("=")[0].strip()
        unitL = vaL[1].split(",")
        unit1S, unit2S, dec1S = (
            unitL[0].strip(),
            unitL[1].strip(),
            unitL[2].strip(),
        )
        if unit1S == "--":
            unit1S = "m/m"
        if unit2S == "--":
            unit2S = "m/m"
        # rivt store
        descripS = vaL[2].strip()
        exvS = f"{eqS},{unit1S},{unit2S},{dec1S},{descripS}"
        self.vardescD[varS] = descripS
        self.rivL.append(exvS)
        try:
            exec(eqS, globals(), self.rivtD)
        except ValueError as ve:
            print(f"A ValueError occurred: {ve}")
        except (
            ArithmeticError,
            AttributeError,
            KeyError,
            NameError,
            SyntaxError,
            TypeError,
        ) as e:
            print(f"An assignment error occurred: {e}")
        decS = "%." + dec1S + "f"
        Unum.set_format(value_format=decS, auto_norm=False, unitless="")
        valU = eval(varS, globals(), self.rivtD)
        if type(valU) is Unum:
            val2S = str(valU.cast_unit(eval(unit2S)))
            val1U = valU.cast_unit(eval(unit1S))
            if val1U.number() == 1.0:
                val1S = str((1 + 10**-10) * val1U)
            else:
                val1S = str(valU.cast_unit(eval(unit1S)))
        else:
            val1S = str(valU)
            val2S = str(valU)
        self.rivtD[varS] = valU  # add to rivt dictionary
        tbL = [varS, val1S, val2S, descripS]  # append row

        return tbL, self.rivtD, self.rivL, self.vardescD
        # endregion

    def vassign(self, aeqS):
        """assign value <=:

            a [CALC] b + 2 | unit1, unit2, decimal | ref

        Returns:
            uS, rS, tS, fD, lD, rivtD, rivL
        """
        # region
        self.enumI = int(self.lD["equI"])
        self.lD["equI"] = self.enumI + 1
        secnumS = str(self.lD["secnumI"])
        self.enumS = secnumS + "." + str(self.enumI)
        lpL = aeqS.split("|")
        eqS = lpL[0]
        eqS = eqS.replace(" [CALC] ", " = ").strip()
        unit1S, unit2S, dec1S = lpL[1].split(",")
        unit1S, unit2S, dec1S = unit1S.strip(), unit2S.strip(), dec1S.strip()
        refS = lpL[2].strip()
        decS = "%." + dec1S + "f"
        Unum.set_format(value_format=decS, auto_norm=True, unitless="")
        # print(dir(Unum.set_format))
        spL = eqS.split("=")  # ============== symbolic equation
        spS = "Eq(" + spL[0] + ",(" + spL[1] + "))"
        eq1S = sp.pretty(sp.sympify(spS, _clash2, evaluate=False))
        self.vardescD[spL[0].strip()] = refS
        # text
        eqxS = textwrap.indent(eq1S, chr(9474) + "     ")
        toptS = chr(9484) + "  Eq-" + self.enumS + " | " + refS + "\n"
        eqtS = toptS + chr(9474) + "\n" + eqxS + "\n" + chr(9492) + "\n"
        # rest
        eq1S = textwrap.indent(eq1S, "           ")
        erS = "\n\n**Eq. " + self.enumS + ":**  " + refS + "\n"
        if unit1S != "--":  # =================== rivtD
            exec(eqS, globals(), self.rivtD)
        else:
            unit1S = unit2S = "m/m"
            cmdS = spL[0] + " = " + spL[1]
            exec(cmdS, globals(), self.rivtD)
        valU = eval(spL[0], globals(), self.rivtD)
        self.rivtD[spL[0]] = valU
        if unit1S != "m/m":
            val1U = valU.cast_unit(eval(unit1S))
            val2U = valU.cast_unit(eval(unit2S))
        else:
            val1U = val2U = valU
        eq2S = sp.pretty(sp.sympify(spL[0], _clash2, evaluate=False))  # results
        tbl1L = []  # ============ values table
        tbl2L = []
        hdr2L = []
        symeqO = sp.sympify(spL[1], _clash2, evaluate=False)
        symaO = symeqO.atoms(sp.Symbol)
        for vS in symaO:
            vS = sp.pretty(sp.sympify(vS, _clash2, evaluate=False))
            hdr2L.append(str(vS))
        for aO in symaO:
            a1U = eval(str(aO), globals(), self.rivtD)
            tbl2L.append(str(a1U))
        dL = []
        for aO in symaO:
            dL.append(self.vardescD[str(aO)])
        tblL = self.wrap_pad(dL)
        tbl1L = list(zip(*tblL))
        lnS = chr(8212) * 5
        lnL = (lnS,) * len(tbl1L[0])
        tbl1L.insert(0, lnL)
        tbl2L = [tbl2L]
        tbl3L = tbl2L + tbl1L
        tblfmt = "rst"
        sys.stdout.flush()
        old_stdout = sys.stdout
        output = StringIO()
        output.write(
            tabulate.tabulate(
                tbl3L,
                tablefmt=tblfmt,
                headers=hdr2L,
                showindex=False,
                colglobalalign="left",
            )
        )
        outputL = output.getvalue().split("\n")[1:]
        outputS = "\n".join(outputL).replace("=", chr(8212))
        eqrS = (
            "\n"
            + "\n.. code-block:: text \n\n"
            + eq1S
            + "\n\n           "
            + f"{eq2S} = {val1U}     [{eq2S}] = {val2U}   | {refS.strip()}\n\n"
            + textwrap.indent(outputS, "           ")
            + "\n\n"
            + erS
            + "\n|\n"
        )
        ureS = f"{eq2S} = {val1U}    [{eq2S}] = {val2U}  | {refS.strip()}"
        uS = tS = "\n" + eqtS + "\n" + ureS + "\n\n" + output.getvalue()
        rS = "\n" + eqrS + "\n\n"
        lS = ""
        sys.stdout = old_stdout
        sys.stdout.flush()
        # rivL append - for export
        ex2S = spL[0].strip() + " = " + str(val1U)
        exvS = f"{ex2S},{unit1S},{unit2S},{dec1S},{refS.strip()}"
        self.rivL.append(exvS)
        self.mD = {
            "uS": uS,
            "rS": rS,
            "tS": tS,
            "lS": lS,
            "lD": self.lD,
            "fD": self.fD,
            "rivtD": self.rivtD,
            "rivL": self.rivL,
        }
        return self.mD, self.vardescD
        # endregion

    def vcompare(self, compS, opS):
        """compare values

            comparison operators-a space around the operator is required
            [<] ,  [>] ,  [!=] ,  [==] ,  [<=] ,  [>=]

            a < b  | unit, dec, true text, false text | ref

        Returns:
            uS, rS, tS, fD, lD, rivtD, rivL
        """
        # region
        self.enumI = int(self.lD["equI"])
        self.enumI += 1
        self.lD["equI"] = self.enumI
        snumS = str(self.lD["secnumI"])
        self.enumS = snumS + "." + str(self.enumI)
        lpL = compS.split("|")
        eqS = lpL[0].strip()
        find_list = ["[<]", "[>]", "[!=]", "[==]", "[<=]", "[>=]"]
        replace_list = ["<", ">", "!=", "==", "<=", ">="]
        for target, replacement in zip(find_list, replace_list):
            eqS = eqS.replace(target, replacement)
        spL = lpL[0].split(opS)
        unitS, decS, trueS, falseS = lpL[1].split(",")
        unitS, decS, trueS, falseS = (
            unitS.strip(),
            decS.strip(),
            trueS.strip(),
            falseS.strip(),
        )
        refS = lpL[2].strip()
        decS = "%." + decS + "f"
        Unum.set_format(value_format=decS, auto_norm=True, unitless="")
        # symbolic equation
        eq1S = sp.pretty(sp.sympify(eqS, _clash2, evaluate=False))
        # text  == symbolic
        eqxS = textwrap.indent(eqS, chr(9474) + "     ")
        toptS = chr(9484) + "  Eq-" + self.enumS + " | " + refS + "\n"
        eqtS = toptS + chr(9474) + "\n" + eqxS + "\n" + chr(9492) + "\n"
        # ====== rivtD
        valU = eval(spL[0], globals(), self.rivtD)
        self.rivtD[spL[0]] = valU
        # print(self.rivtD)
        # compare
        resultB = eval(eqS, {}, self.rivtD)
        if resultB:
            chkS = trueS
        else:
            chkS = falseS
        valU = eval(spL[0], globals(), self.rivtD)
        val1U = valU.cast_unit(eval(unitS))
        valU = eval(spL[1], globals(), self.rivtD)
        val2U = valU.cast_unit(eval(unitS))
        val1L = [val1U, val2U, str(val1U / val2U), chkS, refS]
        tblL = [val1L]
        # ==== tabulate
        term1S = sp.pretty(sp.sympify(spL[0].strip(), _clash2, evaluate=False))
        term2S = sp.pretty(sp.sympify(spL[1].strip(), _clash2, evaluate=False))
        tblfmt = "rst"
        hdrL = [
            "[1] " + term1S,
            "[2] " + term2S,
            "ratio [1]/[2]",
            "check",
            "reference",
        ]
        sys.stdout.flush()
        old_stdout = sys.stdout
        output = StringIO()
        output.write(
            tabulate.tabulate(
                tblL,
                tablefmt=tblfmt,
                headers=hdrL,
                showindex=False,
                colglobalalign="left",
            )
        )
        equL = output.getvalue().split("\n")
        eq3S = output.getvalue()
        sys.stdout = old_stdout
        sys.stdout.flush()
        # text === symbolic and table
        equS = ""
        for ln in equL:
            ln = chr(9646) + "  " + ln
            equS += ln + "\n"
        uS = equS + "\n" + eqtS + "\n"

        # rest  == symbolic and table
        erS = "\n**Eq." + self.enumS + ":** " + refS + "\n"
        outputL = output.getvalue().split("\n")[1:]
        outputS = "\n".join(outputL).replace("=", chr(8212))
        eq3L = outputS.split("\n")
        eq3S = ""
        for ln in eq3L:
            ln = "  " + chr(9646) + " " + ln
            eq3S += ln + "\n"
        rS = (
            "\n"
            + "\n.. code-block:: text \n\n  "
            + chr(9646)
            + " "
            + eq1S.strip()
            + "\n  "
            + chr(9646)
            + "\n"
            + eq3S
            + "\n"
            + erS
        )
        lS = " "

        mS = rst2md.rst_to_md(rS)
        self.mD = {
            "uS": uS,
            "rS": rS,
            "mS": mS,
            "lD": self.lD,
            "fD": self.fD,
            "rivtD": self.rivtD,
            "rivL": self.rivL,
        }

        return self.mD
        # endregion
