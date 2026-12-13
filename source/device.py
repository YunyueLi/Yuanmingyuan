# SPDX-License-Identifier: GPL-3.0-or-later
"""Use an available local Metal device without changing preferences on disk."""
import bpy,sys
def choose(scene):
    if bpy.app.build_options.cycles:
        try:
            p=bpy.context.preferences.addons['cycles'].preferences
            if sys.platform=='darwin':
                p.compute_device_type='METAL'
                p.refresh_devices()
                if any(d.type=='METAL' for d in p.devices):
                    for d in p.devices:d.use=d.type=='METAL'
                    scene.cycles.device='GPU'
                    print('Metal ready',flush=True)
                    return
        except Exception as exc:print('Using local Cycles device',str(exc),flush=True)
    scene.cycles.device='CPU'

