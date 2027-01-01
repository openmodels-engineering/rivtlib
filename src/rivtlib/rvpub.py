"""
write docs
"""

import configparser
import glob
import logging
import os
import shutil
import subprocess
import textwrap
import warnings
from datetime import datetime
from pathlib import Path

import rvdoccfg as rvd
from fastcore.utils import store_attr

import __main__
from rivtlib import rst2md


class Cmdp:
    """publish doc

    Args:
        Args:
            fD (dict): fDers
            lD (dict): labels
            rivD (dict): values
            rivL (list): values for export

        Vars:
            sS (str): rv.D API content substring
            uS (str): utf doc string
            r2S (str): rlabpdf doc string
            rS (str): reST doc string

    Command
    --------------------------------------------------------
    | PUBLISH | doc title | type
    | ENDNOTES | file name | pdfpage;--
    | ATTACHPDF | file name | front;back, title

    """

    def __init__(self, sS, fD, lD, dtxtS, drstS, dmkdS):

        # region - init
        store_attr()
        self.pthS = ""
        self.parS = ""
        self.sL = sS.split("\n")
        self.reptP = fD["reptP"]
        self.reptPubP = fD["reptpubP"]
        errlogT = fD["errlogT"]
        self.rvbaseS = fD["rbaseS"]
        self.rstdocsP = fD["rstdocsP"]
        self.reptypeS = lD["reptypeS"]
        self.repkeepS = lD["rstkeepS"]
        self.confg = []
        self.authorS = " "
        self.verS = " "
        self.copyrightS = " "
        self.repoS = " "
        self.licenS = " "
        self.f1_authorrs = " "
        self.f1_verS = " "
        self.f1_repoS = " "
        self.f1_licenS = " "
        self.coverlogo = " "
        self.logosize = " "
        self.runlogo = " "
        self.runlogosize = " "
        self.runlabelS = " "
        self.pdfpageS = " "
        self.projrefS = " "
        self.clientS = " "
        self.pdfmargins = " "
        self.linkB = "false"
        self.doctitleS = " "
        self.subtitleS = " "
        self.autoS = "true"
        self.toc_level = "1"
        self.linkcolorS = "black"
        self.privateS = " "

        warnings.filterwarnings("ignore")
        modnameS = os.path.splitext(os.path.basename(__main__.__file__))[0]
        logging.basicConfig(
            level=logging.DEBUG,
            format="%(asctime)-8s  "
            + modnameS
            + "   %(levelname)-8s %(message)s",
            datefmt="%m-%d %H:%M",
            filename=errlogT,
            filemode="w",
        )
        self.logging = logging

        # strip leading spaces and comments from section
        spL = []
        for slS in self.sL[1:]:
            if len(slS) < 5:
                continue
            if len(slS.strip()) > 0:
                spL.append(slS[4:])
        self.spL = spL  # preprocessed list
        # logging
        with open(errlogT, "a", encoding="utf-8") as f4:
            f4.write(self.sL[0] + "\n")
        self.logging.info("SECTION : " + self.sL[0])
        # copy images to static dir
        if lD["reptflagS"] == "doc" or lD["reptflagS"] == "chapter":
            src_P = str(Path(fD["reptP"], "rvsrc", "image", "*.*"))
            destP = str(Path(fD["rstdocsP"], "_static"))
            for fileP in glob.glob(src_P):
                shutil.copy(fileP, destP)
        # clean rst files if true
        if lD["rstkeepS"].strip() == "true":
            pass
        elif lD["rstkeepS"].strip() == "false":
            rstdocsP = fD["rstdocsP"]
            for file_path in rstdocsP.glob("*.rst"):
                try:
                    file_path.unlink()
                    print(f"Deleted: {file_path}")
                except OSError as e:
                    print(f"Error deleting {file_path}: {e}")
        # endregion

    def cmdx(self):
        """parse commands and blocks in Doc API
           spaces are stripped

        Commands:
            | PUBLISH | doc title | filename.ini | text or txt; html; pdf;
            | ATTACHPDF | filename | front;back, title
            | ENDNOTES | endnote file | pdfpage;--

        PUBLISH settings are read from rvsrc/script
        ENDNOTE files are read from rvsrc/data
        ATTACHPDF files are read from rvsrc/attach

        Returns:
            msgS (str): completion message
        """
        # region
        self.doctitleS = " "
        # parse Doc API
        for pS in self.spL:
            if len(pS) > 0:
                if pS[0:11] == "| PUBLISH |":
                    pL = pS.split("|")
                    if self.doctitleS == "--":
                        self.doctitleS = " "
                    else:
                        self.doctitleS = pL[2].strip()
                    self.settingfileN = pL[3].strip()
                    typeS = str(pL[4].strip())
                    if typeS == "text" or typeS == "txt":
                        typeS = "txt"
                    if typeS not in ["txt", "html", "pdf", "none"]:
                        print("Doc type must be: txt, html or pdf \n")
                    print(
                        "\033[32m| doctype -------------------- | \033[0m",
                        typeS,
                    )
                    doctypeS = typeS + ("x")
                    self.metadatax()
                    continue
                elif pS[0:12] == "| ENDNOTES |":
                    pL = pS.split("|")
                    self.pthS = pL[2].strip()
                    self.parS = pL[3].strip()
                    self.endnotesx()
                    continue
                elif pS[0:13] == "| ATTACHPDF |":
                    pL = pS.split("|")
                    self.pthS = pL[1].strip()
                    self.parS = pL[2].strip()
                    self.attachpdfx()
                    continue
                else:  # everything else
                    pass

        # write readme
        partP = self.docreadme()
        short_p2 = ".../" + "/".join(partP)
        print(
            f"\033[32m| README.md written to -------------- | \033[0m{short_p2}"
        )

        # publish doc
        obj = getattr(Cmdp, doctypeS)
        msgS = obj(self)
        return msgS
        # endregion

    def endnotesx(self):
        """insert endnotes"""
        fnameP = Path(self.fD["dataP"], self.pthS)
        with open(fnameP, encoding="utf-8") as f1:
            r1S = f1.read()
        r1L = r1S.split("\n")
        r2L = []
        for ln in r1L:
            ln = ln.strip()
            if len(ln) == 0:
                ln = "\n\n"
            r2L.append(ln)
        r2S = "".join(r2L)
        groups = r2S.split("\n\n")
        result = [group.replace("\n", " ") for group in groups]
        wI = self.lD["widthI"]
        fnI = 0
        divS = str(self.lD["divS"])
        sdivS = str(self.lD["sdivI"])
        targlinkS = f"[{divS}.{sdivS}."
        divlinkS = f"<[{divS}.{sdivS}."
        for ln in result:
            if len(ln.strip()) == 0:
                continue
            secnS = str(self.lD["secnoteL"][fnI])
            endlinkS = divlinkS + secnS + "]>"
            tarlinkS = targlinkS + secnS + "]"
            fnI += 1
            lS = ln.strip() + "\n"
            euS = f"{endlinkS} {lS}\n\n"
            euS = textwrap.fill(euS, width=wI) + "\n\n"
            lS = textwrap.indent(lS, " " * 4)
            erS = "\n\n" + f".. _{tarlinkS}-{fnI}:"
            erS = erS + f"\n\n :ref:`{tarlinkS}{endlinkS}`\\-{fnI} \n{lS}\n\n\n"
            self.dtxtS += euS
            self.drstS += erS
            self.dmkdS += rst2md.rst_to_md(erS)

    def attachpdfx(self):
        """attach pdf or insert pdf as download file"""

        msgS = "attachment"
        return msgS

    def metadatax(self):
        """read meta block for config format parameters

        Returns:
            msgS (str): metadata read
        """
        # region - metadata
        metaP = Path(self.fD["srcP"], "script", self.settingfileN)
        with open(str(metaP), encoding="utf-8") as f1:
            blockS = f1.read()
        self.configL = configparser.ConfigParser(inline_comment_prefixes=(";"))
        self.configL.read_string(blockS)
        self.doc_verbose = self.configL["process"]["doc_verbose"]
        self.auto_cfg = self.configL["process"]["auto_cfg"]
        self.authorS = self.configL["doc"]["authors"]
        self.verS = self.configL["doc"]["version"]
        self.repoS = self.configL["doc"]["repo"]
        self.licenS = self.configL["doc"]["license"]
        self.copyrightS = self.configL["doc"]["copyright"]
        self.coverlogo = self.configL["layout"]["coverlogo"]
        self.coverpageB = self.configL["layout"]["coverpage"]
        self.logosize = self.configL["layout"]["coverlogo_size"]
        self.runlogo = self.configL["layout"]["runninglogo"]
        self.runlogosize = self.configL["layout"]["runninglogo_size"]
        self.runlabelS = self.configL["layout"]["runninglabel"]
        self.pdfpageS = self.configL["layout"]["pdf_pagesize"]
        self.projrefS = self.configL["layout"]["project_ref"]
        self.clientS = self.configL["layout"]["client"]
        self.pdfmarginS = self.configL["layout"]["pdf_margins"]
        self.subtitleS = self.configL["layout"]["subtitle"]
        self.toc_level = self.configL["layout"]["toc_level"]
        self.linkcolorS = self.configL["layout"]["pdf_link_color"]
        self.linkB = self.configL["layout"]["pdf_link_underline"]

        # endregion

    def htmlx(self):
        """write html doc

        Returns:
            msgS (str): completion message

        """
        # region - htmlx
        rvd.html_confpy(self, self.fD)  # write conf.py
        rvd.html_templ(self, self.fD)  # write templates
        rvfileS = self.fD["rbaseS"] + ".rst"
        rvfileT = str(Path(self.fD["rstdocsP"], rvfileS))
        doctitleS = f"**{self.doctitleS}**"
        # doctitleS = f"**| {self.lD['divS']}.{sdivS} |** " + self.doctitleS
        self.drstS = f"{doctitleS}\n" + "=" * 80 + "\n\n" + self.drstS
        with open(rvfileT, "w", encoding="utf-8") as f5:
            f5.write(self.drstS)
        rvdocS = self.fD["rbaseS"] + ".html"
        htmldocS = self.fD["htmldocP"]
        rstdocS = self.fD["rstdocsP"]
        rvbaseS = self.fD["rbaseS"]
        rvdocT = str(Path(self.reptPubP, "docs", rvdocS))

        htmlcmdS = (
            f"sphinx-build -E -D root_doc={rvbaseS} {rstdocS} {htmldocS} \n"
        )
        try:
            result = subprocess.run(htmlcmdS, shell=True, check=True)
        except subprocess.CalledProcessError as e:
            print(f"Error executing script: {e}")
            print("Stderr:", e.stderr)
            result = f"[Error executing script]: {e}"

        parts = Path(rvdocT).parts[-3:]  # Take last 3 segments
        short_p = ".../" + "/".join(parts)

        print("\033[32m| sphinx build result ------------- | \033[0m", result)
        print(f"\033[32m| HTML doc written to >>>>>>>>>>>>> | \033[0m{short_p}")

        return "HTML doc complete"
        # endregion

    def txtx(self):
        """write text doc

        Returns:
            msgS (str): completion message
        """
        # region - txtx
        rvdocS = self.fD["rbaseS"] + ".txt"
        rvdocT = str(Path(self.fD["txtdocsP"], rvdocS))
        borderS = "-" * self.lD["widthI"]
        timeS = datetime.now().strftime("%Y-%m-%d - %I:%M%p")
        doctitleS = self.doctitleS
        versionS = "v-" + self.verS.strip()
        authorS = self.authorS.strip()
        doctitleS = self.doctitleS
        hdlS = doctitleS + " | " + authorS + " | " + versionS + " | " + timeS
        headS = "\n" + borderS + "\n" + hdlS + "\n" + borderS + "\n"
        dtxtS = headS + "\n" + self.dtxtS
        with open(rvdocT, "w", encoding="utf-8") as f5:
            f5.write(dtxtS)

        parts = Path(rvdocT).parts[-4:-1]  # Take last 3 segments
        short_p = ".../" + "/".join(parts)
        return f"\033[32mtext doc written to -------------- | \033[0m{short_p}"
        # endregion

    def nonex(self):
        """write report rst doc

        Returns:
            msgS (str): completion message

        """
        # region - nonex
        rvfileS = self.fD["rbaseS"] + ".rst"
        rstfileT = str(Path(self.fD["rstdocsP"], rvfileS))
        with open(rstfileT, "w", encoding="utf-8") as f:
            f.write(self.drstS)

        parts = Path(rstfileT).parts[-3:]  # Take last 3 segments
        short_p = ".../" + "/".join(parts)

        return f"\033[32mrst file written for doc --------------- | \033[0m{short_p}"
        # endregion

    def pdfx(self):
        """write pdf doc

        Returns:
            msgS (str): completion message
        """
        # region - pdfx
        rvd.pdf_confpy(self, self.fD)  # write conf.py
        rvd.pdf_yamlS(self, self.fD)  # write yaml file
        inS = self.pdf_insert()
        rstdP = Path(self.fD["rstdocsP"], self.fD["rbaseS"] + ".rst")
        with open(rstdP, "w", encoding="utf-8") as f2:
            f2.write(inS + self.drstS)
        rvdocS = self.fD["rbaseS"] + ".pdf"
        rvdocT = str(Path(self.reptPubP, "pdfdocs", rvdocS))
        pdfcmdS = f"python -m sphinx -a -E -b pdf -D root_doc={self.fD['rbaseS']} {self.fD['rstdocsP']!s} {self.fD['pdfdocP']}"
        try:
            result = subprocess.run(pdfcmdS, shell=True, check=True)
        except subprocess.CalledProcessError as e:
            result = f"[Error executing script]: {e}"
            print("\n")
            print("\033[32m------------ | \033[0m", result)
        parts = Path(rvdocT).parts[-4:-1]  # Take last 3 segments
        short_p = ".../" + "/".join(parts)
        print(
            f"\n\033[32m| PDF doc written to >>>>>>>>>>>>>>> | \033[0m  {short_p}\n"
        )
        return "PDF doc complete"

        # endregion

    def pdf_insert(self):
        """insert pdf header"""

        # region - insert pdf header
        timeS = datetime.now().strftime("%Y-%m-%d")
        headblkS = f"""**{self.doctitleS}** - v{self.verS} |s| |s| |s| |s|  **###Section###**"""
        foot1blkS = f"""{timeS} |s| |s| |s| **|** |s| |s| |s| {self.authorS}"""
        foot2blkS = f"""**{self.runlabelS}**"""
        imgS = f"""
.. |blklogo| image:: ./_static/{self.runlogo}
   :width: {self.runlogosize}px
   :align: bottom
   :alt: running logo


    """
        headS = f"""
.. header::
    .. list-table::
        :class: header-box
        :align: left
        :widths: 90 10
        
        * - {headblkS}
          - p. **###Page###**   

          
"""

        footS = f"""
.. footer:: 
    .. list-table::
        :class: footer-box
        :align: left
        :widths: 50 30 20
        
        * - {foot1blkS}        
          - {foot2blkS}        
          - |blklogo|

.. role:: cite
   :class: citation-reference

.. role:: btext
   :class: big-text

.. role:: mtext
    :class: medium-text

.. role:: stext
    :class: small-text

.. role:: mbtext
   :class: medbold-text

.. role:: ttext
   :class: tiny-text

                  
"""
        # endregion

        # region pdf-cover page
        coverpgS = f"""
|
|
|
|
        
.. image:: _static/{self.coverlogo}
   :width: {self.logosize}%
   :align: center
   :alt: cover logo

|
|
|
|
|

.. rst-class:: center

    :mtext:`{self.subtitleS}`

|

.. rst-class:: center

    :btext:`{self.doctitleS}`
    
|
|
|
|
|


.. rst-class:: center

    :mtext:`{self.clientS}`

|

.. rst-class:: center

    :stext:`{self.projrefS}`

   """

        instocS = f"""

.. raw:: pdf

   PageBreak noHead


.. list-table::
    :class: header-box
    :align: left
    :widths: 80 20

    * - **{self.doctitleS}**
      - v-{self.verS}        

|

.. contents:: Table of Contents 
  :depth: {self.toc_level}

  
.. raw:: pdf
 
   PageBreak mainPage
   SetPageCounter 1

"""
        # endregion

        insrstS = (
            ".. |s| unicode:: 0xA0 \n\n\n" + imgS + headS + footS + instocS
        )
        if self.coverpageB.strip() == "true":
            insrstS = (
                ".. |s| unicode:: 0xA0 \n\n\n"
                + imgS
                + headS
                + footS
                + coverpgS
                + instocS
            )
            print("\033[32m| Cover page added --------------- | \033[0m")
        return insrstS

    def docreadme(self):
        """write doc readme to root and public"""

        borderS = "-" * self.lD["widthI"]
        timeS = datetime.now().strftime("%Y-%m-%d - %I:%M%p")
        doctitleS = self.doctitleS
        versionS = "v-" + self.verS.strip()
        authorS = self.authorS.strip()
        hdlS = (
            "| rivt | "
            + doctitleS
            + " | "
            + authorS
            + " | "
            + versionS
            + " | "
            + timeS
        )
        headS = "\n" + borderS + "\n" + hdlS + "\n" + borderS + "\n"
        dmkdS = headS + "\n" + self.dmkdS

        with open(self.fD["rvreadmeT"], "w", encoding="utf-8") as f5:
            f5.write(dmkdS)
        # with open(self.fD["publreadmeT"], "w", encoding="utf-8") as f5:
        #     f5.write(dutfS)
        partP = Path(self.fD["rvreadmeT"]).parts[-3:-1]  # Take last 2 segments

        return partP
