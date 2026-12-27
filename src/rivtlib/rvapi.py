#! python
"""
rivt API

usage:
    import rivtlib.rvapi as rv

API functions:
    rv.R(rS) - (Run) Execute markup and Python scripts
    rv.I(rS) - (Insert) Insert static text, math, images and tables
    rv.V(rS) - (Values) Evaluate values and equations
    rv.T(rS) - (Tools) External programs and shell scripts
    rv.D(rS) - (Docs) Publish formatted doc file
    rv.S(rS) - (Skip) Skip processing of section
    rv.X(rS) - (Exit) Exit file processing
where the argument rS is a triple quoted rivt string with header and content
substrings(utf-8)

Comment settings (default):
    # rv pub_folder = true, false; create _rvpublic folder in project root (false)
    # rv toggle_pub = true, false; toggles default section setting from private to public (false)
    # rv set_width = 80; character width of text output (80)
    # rv no_tag = true; false ; the API type symbol is added to the section header (false)

Globals:
    utfS (str): utf doc string
    rs2S (str): rst2pdf doc string
    lD (dict): formatting parameters
    fD (dict): fDer and file paths
    rivtD (dict): calculated values

Type Hints: Last letter of var name indicates type:
    A => array
    B => boolean
    C => class instance
    D => dictionary
    F => float
    I => integer
    L => list
    N => file name (string)
    O => object
    P => path
    S => string
    T => path + file name (path)
"""

import argparse
import fnmatch
import logging
import os
import sys
import warnings
from importlib.metadata import version
from pathlib import Path

import __main__
import rivtlib.rvunits as rvunit
from rivtlib import rvdoc, rvparse, rvrun, rvtask

# Strip trailing '# run_to: ...' comment arguments injected by VS Code's ipython extension
if "#" in sys.argv:
    sys.argv = sys.argv[: sys.argv.index("#")]

# Detect if running via VS Code's ipython extension temp file (code.py)
raw_target = Path(getattr(__main__, "__file__", sys.argv[0])).resolve()

if raw_target.name == "code.py" and ".vscode" in raw_target.parts:
    # Search workspace root and subfolders for the active rvDss-*.py file
    matches = sorted(
        Path(os.getcwd()).resolve().rglob("rv[A-Z0-9][0-9][0-9]-*.py")
    )
    if matches:
        reptP = matches[0].parent
        rivtN = matches[0].name
    else:
        reptP = Path(os.getcwd()).resolve()
        rivtN = "rv000-interactive.py"
else:
    reptP = raw_target.parent
    rivtN = raw_target.name

print(f"Current working directory: {reptP}")
print(f"Rivt file name: {rivtN}")

# Validate the rivt filename pattern
if fnmatch.fnmatch(rivtN, "rv[A-Z0-9][0-9][0-9]-*.py"):
    pass
else:
    print(f"""The rivt file name provided was {rivtN}""")
    print("""The file name must match rvDss-filename.py""")
    print("""where D is an alpha-numeric division label""")
    print("""and ss is a two-digit subdivision integer""")
    sys.exit()

# Command-line args
args = ""
parser = argparse.ArgumentParser(description="command-line-args")
parser.add_argument("-t", "--typepub", default="---", help="publication type")
parser.add_argument("-k", "--keeprst", default="false", help="keep rst files")
args = parser.parse_args()
reptypeS = args.typepub
repkeepS = args.keeprst
# Foundation paths
pypathS = os.path.dirname(sys.executable)
reptPkgP = os.path.join(pypathS, "Lib", "site-packages", "rivt")
rbaseS = rivtN.split(".")[0]
bakN = rbaseS + ".bak"
reptpubN = rivtN.replace("rv", "rv-")
docnumS = rbaseS[0:6]
srcP = Path(reptP, "rvsrc")
publicP = Path(reptP, "_rvpublic")  # not used with rvhandbk-
# print("--------------", reptP.name)
# Set paths and flags for chapter
if reptP.name[0:9] == "rvhandbk-":
    reptflagS = "chapter"
    reptlabel = reptP.name[9:]
    pubdocP = Path(reptP.parent, "_published")
    rstdocsP = Path(reptP.parent, "_rstdocs")
    storP = Path(reptP.parent, "_rvstor")
    txtdocP = Path(pubdocP, "_txtdocs")
    pdfdocP = Path(pubdocP, "_pdfdocs")
    logsP = Path(storP, "log")
    errlogN = docnumS + "log.txt"
    errlogT = Path(logsP, errlogN)
    rivtT = Path(reptP, rivtN)
    bakT = Path(logsP, bakN)
    rvreadmeT = Path(reptP.parent, "README.md")
    pubreadmeT = " "
# Set paths and flags for report
elif reptP.name[0:9] == "rvreport-":
    reptlabel = reptP.name[9:]
    reptflagS = "doc"
    srcP = Path(reptP, "rvsrc")
    storP = Path(reptP, "_rvstor")
    publicP = Path(reptP, "_rvpublic-" + reptlabel)
    pubdocP = Path(reptP, "_published")
    rstdocsP = Path(reptP, "_rstdocs")
    htmldocP = Path(pubdocP, "docs")
    pdfdocP = Path(pubdocP, "pdfdocs")
    txtdocP = Path(pubdocP, "txtdocs")
    logsP = Path(storP, "log")
    tempP = Path(storP, "temp")
    datP = Path(storP, "dat")
    imgP = Path(storP, "img")
    dataP = Path(srcP, "data")
    scriptP = Path(srcP, "script")
    imageP = Path(srcP, "image")
    attachP = Path(srcP, "attach")
    errlogN = docnumS + "log.txt"
    errlogT = Path(logsP, errlogN)
    rivtT = Path(reptP, rivtN)
    bakT = Path(logsP, bakN)
    docreadmeT = Path(reptP, "README.md")
    rvreadmeT = Path(reptP.parent, "README.md")
    pubreadmeT = Path(publicP, "README.md")
else:
    print("""
    folder name must be either of: 
    rvreport-anyname
    rvhandbk-anyname
    """)
    raise ValueError(f"Unknown report or handbook folder: {reptP.name}")

print("----------------------------------", reptflagS)
# logs and backups
warnings.filterwarnings("ignore")
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)-8s  " + rbaseS + "   %(levelname)-8s %(message)s",
    datefmt="%m-%d %H:%M",
    filename=errlogT,
    filemode="w",
)
package_version = version("rivtlib")
verS = f"rivtlib version: {package_version}"
logger = logging.getLogger(__name__)
logger.info("Doc start")
logger.info(verS)
with open(rivtT, encoding="utf-8") as f2:
    rivtS = f2.read()
with open(bakT, "w", encoding="utf-8") as f3:
    f3.write(rivtS)
logger.info(f"""rivt backup : {bakT}""")
# region - folder and label dictionaries
vdescD = {}
rivtD = {}  # rivt values dictionary
rvunitD = vars(rvunit)
rivtD = rivtD | rvunitD  # add units to dictionary
metaD = {}  # metadata
fD = {
    "rivtN": rivtN,  # file name
    "rbaseS": rbaseS,  # file base name
    "rivtT": rivtT,  # full path to rivt file
    "reptP": reptP,  # full path to report folder
    "errlogT": errlogT,  # error log path
    "bakT": bakT,  # backup path
    "pdfN": rbaseS + ".pdf",  # pdf file name
    "rvreadmeT": rvreadmeT,  # markdown readme path
    "pubreadmeT": pubreadmeT,  # public readme path
    "docreadmeT": docreadmeT,  # doc readme path
    "rstdocsP": rstdocsP,  # rst docs path
    "reptpubP": pubdocP,  # report pub path
    "srcP": srcP,  # source path
    "storP": storP,  # storage path
    "txtdocP": txtdocP,  # txt docs path
    "pdfdocP": pdfdocP,
    "htmldocP": htmldocP,  # not used with rivtbooks
    "publicT": publicP,  # not used with rvhandbk
    "pthS": " ",
    "srcnS": " ",
}
lD = {
    "reptypeS": reptypeS,  # default pub type
    "repkeepS": repkeepS,  # default keep rst files
    "doctypeS": "txt",  # default doc
    "docnumS": rbaseS[0:6],  # doc number
    "divS": rbaseS[2],  # div character
    "sdivI": int(rbaseS[3:5]),  # subdiv number
    "secnumI": 0,  # section number
    "valprfx": rbaseS[0:6].replace("rv", "v"),
    "toolprfx": rbaseS[0:6].replace("rv", "t"),
    "sectS": "",  # section title
    "equI": 1,  # equation number
    "tableI": 1,  # table number
    "figI": 1,  # figure number
    "pageI": 1,  # starting page number
    "noteI": 0,  # endnote counter
    "descS": "ref",  # value description
    "deciI": 2,  # decimals
    "valexpS": "",  # list of values for export
    "argsname": "",  # name of argument dictionary
    "colorL": ["red", "blue", "yellow", "green", "gray"],  # pallete
    "colorS": "white",  # topic background color
    "reptflagS": reptflagS,  # rivt-report, rivtbook or chapter
    "cntflgI": 0,  # counter flag - skips transition for first section
    "privB": "true",  # do not write to public
    "publicB": "false",  # add to _rvpub
    "mergeB": "false",  # merge to prev section
    "autocfgB": "true",  # config format from metadata
    "runtypeS": "",  # type for rv.T
    "widthI": 80,
    "notagB": "true",
}

# settings from rivt file comment settings
lnL = []
with open(rivtT) as f1:
    rivtL = f1.readlines()
for lnS in rivtL:
    if lnS[0:4] == "# rv":
        lnL = lnS.split(";")
        lnL = lnL[0].split("=")
        if lnL[0].strip() == "set_width":
            lD["widthI"] = int(lnL[1].strip())
        elif lnL[0].strip() == "no_tag":
            lD["notagB"] = lnL[1].capitalize.strip()
        elif lnL[0].strip() == "private":
            lD["privateB"] = lnL[1].capitalize.strip()
        else:
            pass
# initialize doc strings
dutfS = ""  # doc utf/markdown string
dtxtS = ""  # doc text string
drstS = ""  # doc restructured text string
dcmdS = ""  # doc command string
# doc rst string
drstS = """ 
.. raw:: pdf

   PageBreak

      
"""

# line tag list
tagitL = [
    "R",  # right justify
    "C",  # center bold
    "B",  # bold text
    "U",  # url link
    "S",  # section link
    "D",  # download link
    "G",  # glossary term
    "##",  # non-printing comment
]

tagivL = [
    "M",  # math format
    "L",  # LaTeX format
    "V",  # var value
    "T",  # table label
    "N",  # footnote
    "##",  # non-priting comment
]


def cmdhelp():
    """command line help"""

    print()
    print("Run rivt file on command line with:                     ")
    print()
    print("     python rvDss-filename.py                           ")
    print()
    print("Where D is a capital alpha-numeric division label       ")
    print("and ss is a two digit subdivision integer.              ")
    print("See User Manual at https://rivt.info for details        ")
    sys.exit()


def doc_parse(rS, tyS, tagL, cmdL):
    """convert section string to doc string
    Args:
        rS (str): section string
        tyS (str): section type (R,I,V,T,D)
        tagL (list): tag list
        cmdL (list): command list
    Calls:
        Rs (class), content (method)
    Returns:
        sutfS (str): utf output
        srstS (str): rst output
        stxtS (str): text output
    """
    global dutfS, drstS, dtxtS, fD, lD, rivtD
    rsL = rS.split("\n")
    conC = rvparse.Rst(tyS, rsL, fD, lD, rivtD, rivtL, vdescD)
    if tyS == "R" or tyS == "T":  # returns section header
        return conC.sutfS, conC.stxtS, conC.srstS
    elif tyS == "I" or tyS == "V":
        sutfS, stxtS, srstS, fD, lD, rivtD = conC.content(tyS, tagL, cmdL)
        if lD["docB"] == "true":
            dutfS += sutfS
            drstS += srstS
            dtxtS += stxtS

    return dutfS, dtxtS, drstS


def R(rS):
    """Run API - run scripts

    Args:
        rS (str): rivt string
    """
    global dutfS, dtxtS, drstS, fD, lD, rivtD

    typeL = [
        "python",  # execute python code block in section namespace
        "ruby",  # execute ruby code block
        "latex",  # execute latex code block
        "sphinx",  # execute sphinx code block
        "rst",  # process and insert restructured text
        "html",  # process and insert html block
    ]
    tagL = []
    cmdL = []
    hS = rS.split("\n", 1)[0]
    r1S = rS.split("\n", 1)[1]
    hL = hS.split("|")
    sutfS, stxtS, srstS = doc_parse(rS, "R", tagL, cmdL)
    typeS = hL[2].strip()
    if typeS.lower() in typeL:
        pass
    else:
        print(
            f"\033[31m{typeS} is not a valid type for rv.R() - type reset to 'text'\033[0m"
        )

    rvrun.run_script(typeS, r1S, fD)
    print(sutfS + "\n")
    dutfS += sutfS
    drstS += srstS
    dtxtS += stxtS


def I(rS):
    """Insert API - Insert static files

    Args:
        rS (str): rivt string
    """
    global dutfS, dtxtS, drstS, fD, lD

    cmdL = [
        "TEXT",  # insert text from file and format
        "IMAGE",  # insert image from file
        "IMAGE2",  # insert adjacent images from file
        "TABLE",  # insert table from file
    ]
    tagL = tagivL + tagitL
    dutfS, dtxtS, drstS = doc_parse(rS, "I", tagL, cmdL)


def V(rS):
    """Values API - Evaluate rval functions and equations.

    Args:
        rS (str): rivt string
    """
    global dutfS, dtxtS, drstS, fD, lD, rivtD, vdescD

    compL = [
        " < ",
        " > ",
        " != ",
        " == ",
        " <= ",
        " >= ",
        "<",
        ">",
        "!=",
        "==",
        "<=",
        ">=",
    ]
    cmdL = [
        compL,  # comparisons
        "IMAGE",  # image
        "IMAGE2",  # adjacent images
        "PYTHON",  # read functions
        "TABLE",  # table from file
        "VALTABLE",  # value table from file
        "FUNCTION",  # load functions from file
        " [IS] ",  # define value
        " [CALC] ",  # assign value
        " [EVAL] ",  # assign function value
    ]
    tagL = tagivL
    dutfS, dtxtS, drstS = doc_parse(rS, "V", tagL, cmdL)


def T(rS):
    """Task API - run shell scripts

    Args:
        rS (str): rivt string
    """
    global dutfS, dtxtS, drstS, fD, lD
    cmdL = [
        "COPY",  # copy file from source to target
        "SHELL",  # execute shell command
    ]
    tagL = tagitL
    sutfS, srstS = doc_parse(rS, "T", tagL, cmdL)
    r1S = rS.split("\n", 1)[1]
    uS, rS = rvtask.run_shell(r1S, lD, fD, rivtD)
    sutfS += uS
    srstS += rS
    dutfS += sutfS
    drstS += srstS


def D(rS):
    """Doc API - Publish docs as txt, pdf, html

    Args:
        rS (str): rivt string

    """
    wrtdoc = rvdoc.Cmdp(rS, fD, lD, dutfS, drstS, dtxtS)
    print(f"{wrtdoc.cmdx()}")
    print("\n\033[32m>>>>>>>>>>>>>>>>>>> End of rivt file\033[0m\n\n")
    sys.exit()


def S(rS):
    """Skip rivt string processing

    Args:
        rS (str): rivt string
    """
    shL = rS.split("\n")
    logger.info("section skipped at: " + shL[0])
    print("\n\033[32m[" + shL[0].strip() + "] : section skipped \033[0m" + "\n")


def X():
    """Exit rivt file"""
    logger.info("exit rivt file with rv.X()")
    print("\n\033[31m------------------------------------------------\033[0m")
    print("\n\033[31mrivtlib exited with rv.X()\033[0m")
    print("\n\033[31m------------------------------------------------\033[0m")
    sys.exit()
