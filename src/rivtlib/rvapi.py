#! python
"""
rivt API

Each API function takes a triple quoted string and outputs a utf and rst string
that is converted to a PDF, HTML and README.md file.

usage:
    import rivtlib.rvapi as rv

API functions:
    rv.R(rstS) - (Run) Run Python and markup scripts
    rv.I(rstS) - (Insert) Insert static text, math, images and tables
    rv.V(rstS) - (Vals) Evaluate rivt vals and equations
    rv.T(rstS) - (Tasks) External programs and shell scripts
    rv.D(rstS) - (Docs) Publish formatted doc file
    rv.S(rstS) - (Skip) Skip processing of section
    rv.X(rstS) - (Exit) Exit file processing
where the argument rS is a triple quoted rivt string with header and content
substrings(utf-8)

Comment settings (default):

    # rv set_width = 80; character width of text output (80)
    # rv no_tag = true,false; the API type symbol is added to the section header (false)

Globals:
    utfS (str): utf doc string
    rs2S (str): rst2pdf doc string
    rmdS (str): markdown doc string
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
from rivtlib import rvparse, rvpub, rvrun, rvtask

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
    print("""and ss is a two-digit doc number""")
    sys.exit()

# Command-line args
args = ""
parser = argparse.ArgumentParser(description="command-line-args")
parser.add_argument("-t", "--typepub", default="---", help="publication type")
parser.add_argument("-k", "--keeprst", default="false", help="keep rst files")
args = parser.parse_args()
reptypeS = args.typepub
rstkeepS = args.keeprst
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
    storP = Path(reptP.parent, "_rvstor")
    pubdocP = Path(reptP.parent, "_published")
    rstdocsP = Path(reptP.parent, "_rstdocs")
    txtdocP = Path(pubdocP, "txtdocs")
    pdfdocP = Path(pubdocP, "pdfdocs")
    mddocP = Path(pubdocP, "mddocs")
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
    "rstdocsP": rstdocsP,  # rst docs path
    "reptpubP": pubdocP,  # report pub path
    "dataP": dataP,  # data path
    "scriptP": scriptP,  # script settings path
    "srcP": srcP,  # source path
    "storP": storP,  # storage path
    "txtdocP": txtdocP,  # txt docs path
    "pdfdocP": pdfdocP,  # pdf docs path
    "htmldocP": htmldocP,  # not used with rivtbooks
    "publicT": publicP,  # not used with rvhandbk
    "pthS": " ",
    "srcnS": " ",
}
lD = {
    "reptypeS": reptypeS,  # default pub type
    "rstkeepS": rstkeepS,  # default keep rst files
    "reptflagS": reptflagS,  # rivt-report, rivtbook or chapter
    "docnumS": rbaseS[0:6],  # doc number
    "divS": rbaseS[2],  # div character
    "sdivI": int(rbaseS[3:5]),  # subdiv number
    "valprfx": rbaseS[0:6].replace("rv", "v"),
    "toolprfx": rbaseS[0:6].replace("rv", "t"),
    "secnumI": 0,  # section number
    "sectS": "",  # section title
    "equI": 1,  # equation number
    "tableI": 1,  # table number
    "figI": 1,  # figure number
    "pageI": 1,  # starting page number
    "secnoteL": [],  # endnote section list
    "noteI": 0,  # endnote counter
    "cntflgI": 0,  # counter flag - skips transition for first section
    "deciI": 2,  # decimals
    "widthI": 80,
    "doctypeS": "txt",  # default doc
    "descS": "ref",  # value description
    "valexpS": "",  # list of values for export
    "privB": "true",  # do not write to public
    "publicB": "false",  # add to _rvpub
    "mergeB": "false",  # merge to prev section
    "autocfgB": "true",  # config format from metadata
    "runtypeS": "",  # type for rv.T
    "notagB": "true",
    "colorS": "white",  # topic background color
    "colorL": ["red", "blue", "yellow", "green", "gray"],  # pallete
}

# comment settings
lnL = []
with open(rivtT, encoding="utf-8") as f1:
    rivtL = f1.readlines()
for lnS in rivtL:
    if lnS[0:4] == "# rv":
        lnL = lnS.split(";")
        lnL = lnL[0].split("=")
        if lnL[0].strip() == "set_width":
            lD["widthI"] = int(lnL[1].strip())
        elif lnL[0].strip() == "no_tag":
            lD["notagB"] = lnL[1].capitalize.strip()
        else:
            pass
# initialize cumulative doc strings
dtxtS = """"""  # doc text string
drstS = """"""  # doc restructured text string
dmkdS = """"""  # doc markdown string


# tag list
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
    print("Run rivt file on command line with:                 ")
    print()
    print("     python rvDss-filename.py                       ")
    print()
    print("Where D is a capital alpha-numeric division label   ")
    print("and ss is a two digit doc number.                   ")
    print("See User Manual at https://rivt.info for details    ")
    sys.exit()


def doc_parse(rS, tyS, tagL, cmdL):
    """convert section string to doc string
    Args:
        rS (str): section string
        tyS (str): section type (R,I,V,T,D)
        tagL (list): tag list
        cmdL (list): command list
    Calls:
        Rs (class)
        content (method)
    Returns:
        sutfS (str): utf output
        srstS (str): rst output
        stxtS (str): text output
    """
    global dmkdS, drstS, dtxtS, fD, lD, rivtD
    rsL = rS.split("\n")
    conC = rvparse.Rst(tyS, rsL, fD, lD, rivtD, rivtL, vdescD)
    if tyS == "R" or tyS == "T" or tyS == "D":  # returns section header
        return (
            conC.sutfS,
            conC.srstS,
            conC.smkdS,
        )
    elif tyS == "I" or tyS == "V":  # returns section
        sutfS, srstS, smkdS, fD, lD, rivtD = conC.content(tyS, tagL, cmdL)
        if lD["docB"] == "true":
            drstS += srstS
            dtxtS += sutfS
            dmkdS += smkdS

    return dtxtS, drstS, dmkdS


def R(rvS):
    """Run API - run scripts

    Args:
        rS (str): rivt string
    """
    global dmkdS, dtxtS, drstS, fD, lD, rivtD

    typeL = [
        "python",  # execute python code block in an isolated namespace
        "latex",  # execute latex code block (requires latex installation)
        "mmd",  # generate mermaid diagrams
        "sphinx",  # execute sphinx code block
        "rst",  # process and insert restructured text
        "html",  # process and insert html block
    ]
    tagL = []
    cmdL = []
    hS = rvS.split("\n", 1)[0]
    r1S = rvS.split("\n", 1)[1]
    hL = hS.split("|")

    typeS = hL[2].strip()
    if typeS.lower() in typeL:
        pass
    else:
        print(
            f"\033[31m{typeS} is not a valid type for rv.R() - type set to 'text'\033[0m"
        )

    uS, rS, mS = doc_parse(rvS, "R", tagL, cmdL)  # section header
    sutfS, srstS, smkdS = rvrun.run_script(typeS, r1S, fD)  # script
    print(uS + "\n" + sutfS + "\n")
    dtxtS += uS + sutfS
    drstS += rS + srstS
    dmkdS += mS + smkdS


def I(rvS):
    """Insert API - Insert static files

    Args:
        rS (str): rivt string
    """
    global dtxtS, drstS, dmkdS, fD, lD

    cmdL = [
        "TEXT",  # insert text from file and format
        "IMAGE",  # insert image from file
        "IMAGE2",  # insert adjacent images from file
        "TABLE",  # insert table from file
    ]
    tagL = tagivL + tagitL
    dtxtS, drstS, dmkdS = doc_parse(rvS, "I", tagL, cmdL)


def V(rvS):
    """Values API - Evaluate rval functions and equations.

    Args:
        rS (str): rivt string
    """
    global dtxtS, drstS, dmkdS, fD, lD, rivtD, vdescD

    compL = [" < ", " > ", " != ", " == ", " <= ", " >= "]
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
    dtxtS, drstS, dmkdS = doc_parse(rvS, "V", tagL, cmdL)


def T(rvS):
    """Task API - run shell scripts

    Args:
        rS (str): rivt string
    """
    global dmkdS, dtxtS, drstS, fD, lD
    cmdL = [
        "COPY",  # copy file from source to target
        "SHELL",  # execute shell command
    ]
    tagL = tagitL
    # get section header
    uS, rS, mS = doc_parse(rvS, "T", tagL, cmdL)
    r1S = rS.split("\n", 1)[1]
    # get section body
    sutfS, srstS, smkdS = rvtask.run_shell(r1S, lD, fD, rivtD)
    dtxtS += uS + sutfS
    drstS += rS + srstS
    dmkdS += mS + smkdS


def D(rvS):
    """Doc API - Publish docs as txt, pdf, html

    Args:
        rS (str): rivt string

    Publish docs and exit
    """
    global dmkdS, dtxtS, drstS, fD, lD

    tagL = ["| D |"]
    cmdL = [
        "PUBLISH",  # publish doc
        "ENDNOTES",  # insert endnotes from file
        "ATTACHPDF",  # attach PDF files at front or back of doc]
    ]

    print("\033[32m| Begin doc processing ------------------ |\033[0m")
    uhS, rhS, mhS = doc_parse(rvS, "R", tagL, cmdL)  # section header
    dtxtS += uhS
    drstS += rhS
    dmkdS += mhS

    wrtdoc = rvpub.Cmdp(rvS, fD, lD, dtxtS, drstS, dmkdS)
    docmsg = wrtdoc.cmdx()
    print(f"\033[32m| ------------------{docmsg} |\033[0m")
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
