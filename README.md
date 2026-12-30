Links
------------------------------------

<https://pypi.org/project/rivtlib> - rivtlib on PyPI

<https://rivt.info> - rivt user manual

<https://rivtinfo.dev> - rivt user manual source code 

<https://rivtlib.dev> - rivtlib source code

<https://rivt.download> - rivt download repos 

<https://rivt.tools> - rivt-tool repos

<https://openmodels.engineering> - A project for writing and sharing basic engineering documents and sources

<https://openmodels.info> - Filter driven document and model databases 



rivtlib
-------------------------------------

<p align="center">
  <img src="./logo1.png" width="175" alt="rivt logo">
</p>


[rivtlib]: https://pypi.org/project/rivtlib
[Miniconda]: https://www.anaconda.com/docs/getting-started/concepts/anaconda-or-miniconda#miniconda
[VSCodium]: https://vscodium.com/
[distributed here]: https://rivt.download


**rivtlib** is the runtime library for **rivt** and is distributed as a Python
package under the MIT license. **rivt** is a portable desktop distribution for
writing and sharing engineering documents and their sources. See
<https://rivt.info> for more information. Similar to *MATLAB*, *Mathcad* and
*ENERCALC*, **rivt** incorporates text, images, tables, equations, functions and
scripts into a formatted document. In particular, **rivt** processes a **rivt
file (.py)** into a text, PDF or HTML document (**doc**). **Docs** can then be
organized into reports. **rivt** is [distributed here] as an open source,
cross-platform, portable zip file that includes three open-source components. 


<p align="center"><b>rivt Components</b></p>

<div align="center">

| Component | Description |
|---|---|
| [rivtlib] | Python package on PyPI, similar to the *MATLAB* runtime |
| [Miniconda] | Python distribution with engineering libraries |
| [VSCodium] | IDE with rivt profile and extensions |

</div>



## rivtlib Modules - Summary

```text
 
================================================================================
Total Line Count:  6140
================================================================================ 


================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvapi.py   | Total Lines: 489
================================================================================

IMPORTS:
  - import argparse
  - import fnmatch
  - import logging
  - import os
  - import sys
  - import warnings
  - from importlib.metadata import version
  - from pathlib import Path
  - import __main__
  - import rivtlib.rvunits as rvunit
  - from rivtlib import rvparse, rvpub, rvrun, rvtask

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - cmdhelp() -> 12 lines
  - doc_parse() -> 32 lines
  - R() -> 36 lines
  - I() -> 16 lines
  - V() -> 23 lines
  - T() -> 20 lines
  - D() -> 29 lines
  - S() -> 9 lines
  - X() -> 7 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvbook.py   | Total Lines: 327
================================================================================

IMPORTS:
  - import configparser
  - import glob
  - import logging
  - import os
  - import subprocess
  - import sys
  - import textwrap
  - import warnings
  - from datetime import datetime
  - from pathlib import Path
  - import __main__
  - import rvrepcfg as rvb

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - pdfx() -> 88 lines
  - txtx() -> 29 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvcmd.py   | Total Lines: 1045
================================================================================

IMPORTS:
  - import csv
  - import os
  - import sys
  - import textwrap
  - from io import StringIO
  - from pathlib import Path
  - import numpy as np
  - import pandas as pd
  - import sympy as sp
  - import tabulate
  - from fastcore.utils import store_attr
  - from sympy.abc import _clash2
  - from rivtlib import rst2md
  - from rivtlib.rvunits import *
  - from rivtlib.unum.core import Unum

CLASSES & METHODS:
    Class: Cmd (1022 lines total)
    └─ Method: __init__() -> 28 lines
    └─ Method: cmdx() -> 13 lines
    └─ Method: _rst_rel_path() -> 10 lines
    └─ Method: wrap_pad() -> 15 lines
    └─ Method: TEXT() -> 99 lines
    └─ Method: IMAGE() -> 61 lines
    └─ Method: IMAGE2() -> 77 lines
    └─ Method: TABLE() -> 82 lines
    └─ Method: VALTABLE() -> 107 lines
    └─ Method: FUNCTION() -> 84 lines
    └─ Method: vfunc() -> 114 lines
    └─ Method: vdefine() -> 56 lines
    └─ Method: vassign() -> 113 lines
    └─ Method: vcompare() -> 123 lines

 TOP-LEVEL FUNCTIONS:
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvdoccfg.py   | Total Lines: 727
================================================================================

IMPORTS:
  - import glob
  - import os
  - import shutil
  - from datetime import datetime
  - from pathlib import Path

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - copy_docs() -> 11 lines
  - pdf_confpy() -> 146 lines
  - pdf_yamlS() -> 424 lines
  - html_templ() -> 41 lines
  - html_confpy() -> 81 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvparse.py   | Total Lines: 342
================================================================================

IMPORTS:
  - import logging
  - import os
  - import re
  - import sys
  - import textwrap
  - import warnings
  - from io import StringIO
  - from pathlib import Path
  - import tabulate
  - from fastcore.utils import store_attr
  - import __main__
  - from rivtlib import rst2md
  - from . import rvcmd, rvtag

CLASSES & METHODS:
    Class: Rst (319 lines total)
    └─ Method: __init__() -> 126 lines
    └─ Method: prt_tabl() -> 22 lines
    └─ Method: remove_aster() -> 10 lines
    └─ Method: content() -> 154 lines

 TOP-LEVEL FUNCTIONS:
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvpub.py   | Total Lines: 570
================================================================================

IMPORTS:
  - import configparser
  - import glob
  - import logging
  - import os
  - import shutil
  - import subprocess
  - import textwrap
  - import warnings
  - from datetime import datetime
  - from pathlib import Path
  - import rvdoccfg as rvd
  - from fastcore.utils import store_attr
  - import __main__
  - from rivtlib import rst2md

CLASSES & METHODS:
    Class: Cmdp (548 lines total)
    └─ Method: __init__() -> 83 lines
    └─ Method: cmdx() -> 66 lines
    └─ Method: endnotesx() -> 33 lines
    └─ Method: attachpdfx() -> 5 lines
    └─ Method: metadatax() -> 33 lines
    └─ Method: htmlx() -> 38 lines
    └─ Method: txtx() -> 24 lines
    └─ Method: nonex() -> 17 lines
    └─ Method: pdfx() -> 25 lines
    └─ Method: pdf_insert() -> 152 lines
    └─ Method: docreadme() -> 28 lines

 TOP-LEVEL FUNCTIONS:
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvrepcfg.py   | Total Lines: 801
================================================================================

IMPORTS:
  - import glob
  - import os
  - import shutil
  - from pathlib import Path

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - copy_docs() -> 10 lines
  - pdf_confpy() -> 146 lines
  - pdf_yamlS() -> 410 lines
  - pdf_coverS() -> 71 lines
  - html_confpy() -> 81 lines
  - html_index() -> 57 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvreport.py   | Total Lines: 518
================================================================================

IMPORTS:
  - import configparser
  - import glob
  - import logging
  - import os
  - import shutil
  - import subprocess
  - import sys
  - import textwrap
  - import warnings
  - from datetime import datetime
  - from itertools import groupby
  - from pathlib import Path
  - import __main__
  - import rvrepcfg as rvr

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - pdfx() -> 92 lines
  - htmlx() -> 155 lines
  - txtx() -> 40 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvrun.py   | Total Lines: 134
================================================================================

IMPORTS:
  - import sys
  - from io import StringIO
  - from pathlib import Path
  - from tabulate import tabulate
  - from rivtlib import rst2md

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - run_script() -> 6 lines
  - pythonx() -> 31 lines
  - pythonxy() -> 81 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvtag.py   | Total Lines: 204
================================================================================

IMPORTS:
  - import textwrap
  - import sympy as sp
  - import tabulate
  - from fastcore.utils import store_attr
  - from numpy import *
  - from sympy.abc import _clash2

CLASSES & METHODS:
    Class: Tag (193 lines total)
    └─ Method: __init__() -> 23 lines
    └─ Method: taglx() -> 161 lines

 TOP-LEVEL FUNCTIONS:
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvtask.py   | Total Lines: 100
================================================================================

IMPORTS:
  - import glob
  - import os
  - import shutil
  - import subprocess
  - import textwrap
  - from pathlib import Path

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - run_shell() -> 85 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvtextexec.py   | Total Lines: 264
================================================================================

IMPORTS:
  - import ast
  - import io
  - import sys
  - import textwrap
  - from pathlib import Path
  - from docutils.core import publish_parts

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
  - build_transcript() -> 67 lines
  - format_text() -> 164 lines
  - mermaidx() -> 2 lines
  - dotx() -> 2 lines
  - latexx() -> 2 lines
  - htmlx() -> 2 lines
  - rstx() -> 2 lines
================================================================================



 
================================================================================
Module Name: C:\Users\rodhh\Projects\OS\rivtlib-git\src\rivtlib\rvunits.py   | Total Lines: 141
================================================================================

IMPORTS:
  - import importlib.util
  - import sys
  - from pathlib import Path
  - from rivtlib.unum.core import Unum, new_unit

CLASSES & METHODS:

 TOP-LEVEL FUNCTIONS:
================================================================================

```

