# SPDX-License-Identifier: GPL-3.0-or-later
"""Continuous deformation of bronze and fillets together, before serialization."""
import numpy as np
import bpy
def refine():
    for o in (bpy.data.objects['烧古铜狮  西'],bpy.data.objects['烧古铜狮  东']):
        m=o.data
        if m.get('Rechased'):continue
        p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
        x,y,z=p.T.copy();z-=.80
        def g(d,w):return np.exp(-(d/w)**2)
        u=np.abs(x);s=np.sign(x)
        cheek=g(z-1.74,.308)*g(y+1,.317)*g(x,.49)
        p[:,0]-=x*.225*cheek
        p[:,1]-=cheek*(.071-.162*u)
        p[:,2]+=cheek*(.063*g(u-.313,.13)-.033*g(x,.142))
        carpus=g(u-.53,.27)*g(y+.59,.44)*g(z-.69,.47)
        wrist=.185*g(z-.43,.21)-.106*g(z-.867,.232)
        p[:,0]+=carpus*(s*(.038*np.sin((z-.34)*4.83))-(x-.528*s)*wrist)
        p[:,1]+=carpus*((y+.54)*(-wrist)+.043*g(z-.42,.21)-.024*g(z-.91,.22))
        # Extensor tendons fan out across the four digits of each paw.
        for a in (-1.5,-.5,.5,1.5):
            tendon=g(u-.535-a*(.104-.07*np.clip(z-.16,0,.68)),.028)
            p[:,1]-=.016*carpus*tendon
            p[:,2]+=.023*tendon*g(y+.83,.151)*g(z-.241,.097)
        m.vertices.foreach_set('co',p.ravel())
        rgba=np.empty((len(p),4),'f');attr=m.color_attributes['Pigment'].data
        attr.foreach_get('color',rgba.ravel())
        mask=z>=-.0001
        old=rgba[mask,:3].copy()
        rgba[mask,:3]=old*np.array([.521,.308,.289])+old[:,0:1]*np.array([.023,.028,.032])
        attr.foreach_set('color',rgba.ravel());m.update();m['Rechased']=True
