# SPDX-License-Identifier: GPL-3.0-or-later
"""Run at the project root in a Blender file freshly built from this source."""
from pathlib import Path
import bpy, sys
root=Path.cwd().resolve()
source=root/'.work/rebuild.blend'
target=root/'.work/m1.blend'
if Path(bpy.data.filepath).resolve()!=source or target.exists():
    raise RuntimeError("Expected .work/rebuild.blend and a vacant .work/m1.blend")
sys.path.insert(0,str(root/'source'))
import gate_lions
gate_lions.build(.018)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
