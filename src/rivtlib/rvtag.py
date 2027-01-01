import textwrap

import sympy as sp
import tabulate
from fastcore.utils import store_attr
from numpy import *
from sympy.abc import _clash2

from rivtlib import rst2md

tabulate.PRESERVE_WHITESPACE = True


class Tag:
    """formats lines and blocks of text

    Methods:
        taglx(tagS): formats line
        tagbx(tagS): formats block
    """

    def __init__(self, fD, lD, rivtD, rivL, strL):
        """tags object

        Args:
            fD (dict): fDer dictionary
            lD (dict): label dictionary
            rivD (dict): values dictionary
            rivL (list): values list for export
            strLS (str): line or block string to format
        Vars:
            uS (str): utf string
            rS (str): rst string

        """
        store_attr()
        sp.init_printing(use_unicode=True)
        # sp.init_printing()
        self.strL = strL
        self.fD = fD
        self.lD = lD
        self.rivtD = rivtD
        self.rivL = rivL
        self.wI = int(self.lD["widthI"])

    def taglx(self, tagS):
        """formats a line

         API         Syntax                         Description (output types)
        ------- ---------------------------------------- --------------------------------
         I          **text text**                        bold words
         I           *text text*                         italic words
         I,V      text  _[C]                             bold center text (all)
         I,V      text  _[R]                             right justify text (all)
         I,V      text  _[B]                             bold text (pdf, html)
         I,V      math  _[L]                             format LaTeX math (pdf, html)
         I,V      math  _[M]                             format ASCII math (all)
         I,V      title _[T]                             table number and title (all)
         I,V      text  _[N] text                        number endnote (all)
         I,V      text  _[V] var_name | text             variable substitution (all)
         I,V      text  _[G] term link | text            link term to glossary (all)
         I,V      text  _[D] label,filename | text       variable substitution (all)
         I,V      text  _[S] label, section link | text  link to section in report (all)
         I,V      text  _[U] label, external link | text external url link (all)
         all      ## text                                non-printing comment

         Args:
             tagS (str):  tag symbol
         Returns:
             uS,  rS, mS, fD, lD, rivD, rivL
        """

        cmdS = "l" + tagS[0]
        wI = int(self.lD["widthI"])
        lineS = self.strL[0].strip()
        lineL = self.strL
        # region

        if cmdS == "lC":
            """bold center text"""

            uS = lineS.center(wI) + "\n"
            rS = "\n.. rst-class:: align-center\n\n**" + lineS + "**\n"

        elif cmdS == "lB":
            """bold text"""

            uS = tS = lineS + "\n\n"
            rS = lS = "**" + lineS.strip() + "**" + "\n\n"

        elif cmdS == "lR":
            """right justify line"""

            uS = tS = lineS.rjust(wI) + "\n"
            rS = lS = "\n.. rst-class:: align-right\n\n   " + lineS + "\n"

        elif cmdS == "lS":
            """format section link"""

            txt1 = lineL[0]
            txt2 = lineL[1].split("|")[0].strip()
            txt3 = lineL[1].split("|")[1].strip()
            txt2a = txt2.split(",")[0].strip()
            txt2b = "<" + txt2.split(",")[1].strip() + ">"
            uS = f"{txt1} {txt2a} [ref: {txt2b}] {txt3}"
            rS = f"{txt1} **<** :ref:`{txt2a} {txt2b}` **>** {txt3}"
            mS = f"{txt1} **<** :ref:`{txt2a} {txt2b}` **>** {txt3}"

        elif cmdS == "lG":
            """format glossary term link"""

            lineL = lineS.split(",")
            uS = tS = lineL[0] + ": " + lineL[1]
            rS = ".. _" + lineL[0] + ": " + lineL[1]

        elif cmdS == "lU":
            """url link"""
            # print(lineL)
            txt1 = lineL[0]
            txt2 = lineL[1].split("|")[0].strip()
            txt3 = lineL[1].split("|")[1].strip()
            txt2a = txt2.split(",")[0].strip()
            txt2b = txt2.split(",")[1].strip()
            uS = tS = f"{txt1} {txt2a} {txt2b} {txt3}".strip()
            rS = lS = f"{txt1} `{txt2a} <{txt2b}>`_ {txt3}".strip()

        elif cmdS == "lD":
            """download link"""

            lineL = lineS.split(",")
            uS = tS = lineL[0] + ": " + lineL[1]
            rS = ".. _" + lineL[0] + ": " + lineL[1]
            lS = ".. _" + lineL[0] + ": " + lineL[1]

        elif cmdS == "lM":
            """format sympy"""

            self.enumI = int(self.lD["equI"])
            self.enumI += 1
            self.lD["equI"] = self.enumI
            secnumS = str(self.lD["secnumI"])
            self.enumS = secnumS + "." + str(self.enumI)
            spS = lineL[0].strip()
            refS = lineL[1]
            if "=" in spS:
                spL = spS.split("=", maxsplit=1)
                sp1S = spL[0]
                spS = "Eq(" + sp1S + ",(" + spL[1] + "))"
            eq1S = sp.pretty(sp.sympify(spS, _clash2, evaluate=False))
            # text
            eqxS = textwrap.indent(eq1S, chr(9474) + "     ")
            toptS = chr(9484) + "  Eq-" + self.enumS + " | " + lineL[1] + "\n"
            eqtS = toptS + chr(9474) + "\n" + eqxS + "\n" + chr(9492) + "\n"
            # rest
            spaS = "\n|\n"
            eq1S = textwrap.indent(eq1S, "    ")
            erS = "\n**Eq." + self.enumS + " - sym:**" + refS + "\n"
            eqrS = (
                spaS
                + "\n.. code-block:: text \n\n"
                + eq1S
                + "\n\n"
                + erS
                + "\n|\n"
            )
            uS = tS = eqtS + "\n"
            rS = eqrS + "\n\n"

        elif cmdS == "lL":
            """format latex math"""

            self.enumI = int(self.lD["equI"])
            self.enumI += 1
            self.lD["equI"] = self.enumI
            secnumS = str(self.lD["secnumI"])
            self.enumS = secnumS + "." + str(self.enumI)
            eS = "\nEq." + self.enumS + "\n"
            ebS = "\n**Eq." + self.enumS + "**\n\n"
            labellnS = eS + r"[LaTeX] " + lineS.strip()
            indlineS = textwrap.indent(lineS.strip(), "     ")
            uS = tS = labellnS + "\n"
            rS = (
                ebS
                + "\n.. container:: math-block \n\n"
                + "    .. math:: \n\n"
                + "    "
                + indlineS
                + "\n\n"
            )

        elif cmdS == "lT":
            """label and number table"""

            tnumI = int(self.lD["tableI"])
            self.lD["tableI"] = tnumI + 1
            secnumS = str(self.lD["secnumI"])
            fillS = secnumS + "." + str(tnumI)
            uS = "\nTable " + fillS + ": " + lineS
            tS = "\nTable " + fillS + ": " + lineS
            rS = "\n**Table " + fillS + "**: " + lineS + "\n\n"

        # endregion

        else:
            pass

        mS = rst2md.rst_to_md(rS)
        mD = {"uS": uS, "rS": rS, "mS": mS}
        return mD, self.lD
