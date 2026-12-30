"""Small manufacturing palette and geometry-derived panel depths for Luna jobs."""
import bpy
import craft


# Linear base, metal fraction, roughness, grain, variation, relief in mm
DATA={
    'steel': ((.37,.395,.41),1,.32,'brushed',.041,.002),
    'nickel': ((.57,.538,.477),1,.235,'turned',.034,.0017),
    'brass': ((.61,.368,.135),1,.282,'turned',.038,.0027),
    'dark': ((.041,.05,.059),.89,.337,'brushed',.045,.002),
    'anodised': ((.084,.10,.112),.68,.327,'turned',.038,.002),
    'ink': ((.765,.733,.64),0,.51,'plain',0,0),
    'seal': ((.009,.011,.014),0,.648,'rubber',.042,.004),
    'rubber': ((.023,.026,.028),0,.556,'rubber',.056,.006),
    'plastic': ((.055,.062,.067),0,.373,'fine',.043,.003),
    'enamel': ((.158,.223,.247),0,.333,'fine',.049,.004),
    'coated': ((.118,.142,.163),0,.433,'cast',.058,.009),
    'optic': ((.009,.027,.033),.625,.115,'plain',0,0)
}


def material(process, color=None, name=None):
    base,metal,rough,grain,variation,relief=DATA[process]
    return craft.finish(name or process.capitalize(),base if color is None else color,
                        metal,rough,grain,variation,relief)


def plane(obj,face='-Y'):
    """Return a real world-axis extremum in mm, including transforms."""
    if isinstance(obj,str):
        obj=bpy.context.scene.objects[obj]
    bpy.context.view_layer.update()
    index='XYZ'.index(face[1])
    extreme=min if face[0]=='-' else max
    return extreme((obj.matrix_world@v.co)[index] for v in obj.data.vertices)/craft.MM


def ring(name, center, outer, bore, depth, material, lod=2, segments=48, face='-Y'):
    """Returned rim on a known surface centre with an open through-bore."""
    from make_target import form
    if not (outer>bore>0 and depth>0):
        raise ValueError('Use outer radius > bore radius > 0 and positive depth')
    direction=1 if face[0]=='+' else -1
    r=min((outer-bore)*.24,depth*.21)
    path=[(-.04,outer-r),(r,outer),(depth-r,outer),(depth,outer-r),
          (depth,bore+r),(depth-r,bore),(-.04,bore)]
    return form(name,material,lod,'tube',face[1],center,
                [(s*direction,t) for s,t in path],segments)


def marked(name, text, host, u, v, height, ink, face='-Y', essential=False):
    """Project text to a flat extremum of host, orient for the selected side."""
    axes='XYZ'.index(face[1])
    loc=[u,v]
    loc.insert(axes,plane(host,face))
    obj=craft.label(name,text,loc,height,ink,face,2 if essential else 0)
    obj['game_ink_host']=host if isinstance(host,str) else host.name
    if essential:
        obj['keep_readout']=True
    return obj
