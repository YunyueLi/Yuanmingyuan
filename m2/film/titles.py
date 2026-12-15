# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate two transparent typographic elements for the title shot."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'source'))
import lettering
lettering.work.mkdir(exist_ok=True,parents=True)
lettering.headline().save(lettering.work/'title.png')
lettering.words('三园数字复原计划',64,34,1120).save(lettering.work/'sub.png')
