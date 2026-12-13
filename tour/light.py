# SPDX-License-Identifier: GPL-3.0-or-later
"""One stationary Cycles view from the visitor's eye. All changes are session-local."""
import bpy

DAY = '万方安和  三园'
DUSK = '万方安和  上灯'

class Proof:
    def __init__(self,window,space):
        self.window=window
        self.space=space
        self.base=window.scene
        self.active=None
        self.saved=[]
        self.borrowed=None
        self.hidden=None

    def set(self,owner,name,value):
        previous=getattr(owner,name)
        if previous!=value:
            self.saved.append((owner,name,previous))
            setattr(owner,name,value)

    def device(self,scene):
        # Never write a preference file. Prefer the Mac's unified-memory GPU.
        opts=bpy.context.preferences.addons.get('cycles')
        if opts:
            p=opts.preferences
            p.refresh_devices()
            gpu=[d for d in p.devices if d.type==p.compute_device_type and d.type!='CPU']
            if gpu:
                for d in gpu:self.set(d,'use',True)
                self.set(scene.cycles,'device','GPU')
                return
        self.set(scene.cycles,'device','CPU')

    def show(self,mode,eye,boat,ev=None):
        self.close()
        scene=bpy.data.scenes.get(mode)
        if not scene or scene.render.engine!='CYCLES':return False
        self.active=mode
        try:
            if self.window.scene!=scene:self.window.scene=scene
            if boat and scene!=self.base:
                # Reuse the temporary hull. Hide the stationary evening skiff while afloat.
                scene.collection.objects.link(boat)
                self.borrowed=(scene,boat)
                anchor=scene.objects.get('南池  暮舟')
                layer=self.window.view_layer
                if anchor and not anchor.hide_get(view_layer=layer):
                    self.hidden=(anchor,layer)
                    anchor.hide_set(True,view_layer=layer)
            controls=scene.cycles
            self.device(scene)
            self.set(controls,'preview_samples',16)
            self.set(controls,'preview_pause',False)
            self.set(controls,'preview_adaptive_threshold',.06)
            self.set(controls,'use_preview_denoising',True)
            self.set(controls,'preview_denoising_start_sample',2)
            self.set(scene.render,'preview_pixel_size','2')
            x,y,z=eye
            inside=(max(abs(x),abs(y))<=20.1 or 32<=x<=47 and 15<=y<=28) and z<4.7
            if mode==DUSK:ev=.8 if inside else 0.
            elif ev is None:ev=1.88 if inside or abs(x-8.96)<2 and abs(y+20.82)<1.3 else .54
            self.saved.append((scene.view_settings,'exposure',scene.view_settings.exposure))
            scene.view_settings.exposure=ev
            self.set(self.space.shading,'use_scene_world_render',True)
            self.set(self.space.shading,'use_scene_lights_render',True)
            self.set(self.space.shading,'type','RENDERED')
            return True
        except Exception:
            self.close()
            raise

    def adjust(self,amount):
        if self.active:
            view=self.window.scene.view_settings
            view.exposure=min(16.,max(-8.,view.exposure+amount))

    def close(self):
        if not self.active:return
        self.active=None
        for owner,name,value in reversed(self.saved):
            try:setattr(owner,name,value)
            except (ReferenceError,RuntimeError):pass
        self.saved.clear()
        if self.hidden:
            obj,layer=self.hidden
            obj.hide_set(False,view_layer=layer)
            self.hidden=None
        if self.borrowed:
            scene,boat=self.borrowed
            scene.collection.objects.unlink(boat)
            self.borrowed=None
        if self.window.scene!=self.base:self.window.scene=self.base
