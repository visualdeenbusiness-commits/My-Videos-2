from scenes import *
HERE = os.path.dirname(os.path.abspath(__file__))
_lib = {}
def person(M, clip='walk', loc=(0, 0, 0), h=1.0, heading=0., cap=None, coat=False, phase=0., speed=1., dur=6., path=None, fem=False, lamp=None, hold=None, vox=.02, child=False):
    """dark clothed figure: one fused, smoothed body (no doll joints) driven by a recorded clip. heading 0 = walks towards +y"""
    import bmesh
    before = set(bpy.data.objects); acts0 = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'Xbot.glb')); new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE'); me = [o for o in new if o.type == 'MESH' and o.parent == arm]
    for o in new:
        if o.type == 'MESH' and o not in me: bpy.data.objects.remove(o)
    acts = [a for a in bpy.data.actions if a not in acts0]; act = next(a for a in acts if clip in a.name)
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    arm.animation_data.action = None; a0, a1 = act.frame_range; L = (a1 - a0)/speed; tr = arm.animation_data.nla_tracks.new(); st = tr.strips.new('c', 1, act); st.scale = 1/speed; st.repeat = max(1., (dur*FPS + 60)/max(L, 1) + 3); st.frame_start_ui = 1 - phase*L - L if clip in ('walk', 'run', 'idle') else 1
    bpy.context.view_layer.update(); B = {b.name.split(':')[-1]: b for b in arm.data.bones}
    # join body parts in armature space, then add clothes as extra shapes bound to bones
    with bpy.context.temp_override(active_object=me[0], object=me[0], selected_editable_objects=me, selected_objects=me): bpy.ops.object.join()
    m = me[0]; X = m.matrix_parent_inverse @ m.matrix_basis; Xi = X.inverted(); hp = lambda n: B[n].head_local.copy()
    up = (hp('Head') - hp('Hips')).normalized(); side = (hp('LeftUpLeg') - hp('RightUpLeg')).normalized(); fr = side.cross(up).normalized(); H = (hp('Head') - hp('Hips')).length/.64; top = hp('Head') + up*.21*H   # armature units per metre
    toe = (hp('LeftToeBase') - hp('LeftFoot')); fr = fr if fr.dot(toe) > 0 else -fr
    def add(bone, rings):   # rings: (point, rx, ry) lofted, all vertices bound to the bone
        n0 = len(m.data.vertices); bm = bmesh.new(); bm.from_mesh(m.data); dl = bm.verts.layers.deform.verify(); g = m.vertex_groups.get(B[bone].name) or m.vertex_groups.new(name=B[bone].name); R_ = []
        for p, rx, ry in rings:
            r = []
            for k in range(20):
                q = 2*math.pi*k/20; v = bm.verts.new(Xi @ (p + side*(rx*H*math.cos(q)) + fr*(ry*H*math.sin(q)))); v[dl][g.index] = 1.; r.append(v)
            R_.append(r)
        for u, w in zip(R_, R_[1:]):
            for k in range(20): bm.faces.new((u[k], u[(k+1) % 20], w[(k+1) % 20], w[k]))
        bm.faces.new(R_[0]); bm.faces.new(R_[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m.data); bm.free()
    if not fem:   # flat male chest
        s0, n0_ = hp('Spine'), hp('Neck')
        for v in m.data.vertices:
            p = X @ v.co; k = (p - s0).dot(up)/((n0_ - s0).dot(up)); f_ = (p - s0).dot(fr) - k*(n0_ - s0).dot(fr)
            if 0 < k < .98 and f_ > .095*H: v.co = Xi @ (p - fr*(f_ - .095*H))
    hd, hips, sp, nk = hp('Head'), hp('Hips'), hp('Spine'), hp('Neck'); ctr = hd + (top - hd)*.55
    w_ = .92 if fem else 1.
    sw = w_ if fem else 1.12; add('Spine', [(sp - up*.06*H, .165*sw, .125), (sp + up*.06*H, .163*sw, .13)]); add('Spine1', [(hp('Spine1') - up*.05*H, .166*sw, .13), (hp('Spine1') + up*.09*H, .19*w_, .14)]); add('Spine2', [(hp('Spine2') - up*.03*H, .19*w_, .14), (hp('Spine2') + up*.13*H, .205*w_*(1 if fem else 1.07), .13), (nk + up*.01*H, .08, .085)])
    add('Hips', [(hips + up*.09*H, (.158 if fem else .176)*w_, .13), (hips - up*.1*H, (.165 if fem else .172)*w_, .14)] + ([(hips - up*.42*H, .172, .165)] if coat else [(hips - up*.17*H, .18*w_, .15)]))
    for s_ in ('Left', 'Right'):
        for bn, r0, r1 in ((s_ + 'UpLeg', .095, .078), (s_ + 'Leg', .078, .072), (s_ + 'Arm', .066, .058), (s_ + 'ForeArm', .058, .05)):
            b_ = B[bn]; p0, p1 = b_.head_local.copy(), hp({'UpLeg': s_ + 'Leg', 'Leg': s_ + 'Foot', 'Arm': s_ + 'ForeArm', 'ForeArm': s_ + 'Hand'}[bn[len(s_):]]); ax = (p1 - p0).normalized(); u_ = ax.orthogonal().normalized(); v_ = ax.cross(u_); bm = bmesh.new(); bm.from_mesh(m.data); dl = bm.verts.layers.deform.verify(); g = m.vertex_groups.get(b_.name) or m.vertex_groups.new(name=b_.name); rr = []
            for f_, r_ in ((0., r0), (.5, (r0 + r1)/2*1.02), (1., r1)):
                rr.append([]); 
                for k in range(16): q = 2*math.pi*k/16; vv = bm.verts.new(Xi @ (p0 + (p1 - p0)*f_ + (u_*math.cos(q) + v_*math.sin(q))*(r_*H*(.88 if fem else 1.08)))); vv[dl][g.index] = 1.; rr[-1].append(vv)
            for u, w in zip(rr, rr[1:]):
                for k in range(16): bm.faces.new((u[k], u[(k+1) % 16], w[(k+1) % 16], w[k]))
            bm.faces.new(rr[0]); bm.faces.new(rr[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m.data); bm.free()
    if fem: add('Head', [(ctr + up*.125*H, .05, .06), (ctr + up*.1*H, .1, .11), (ctr, .125, .125), (ctr - up*.12*H, .12, .1), (ctr - up*.15*H, .09, .07)])
    else: add('Head', [(ctr + up*.12*H, .045, .055), (ctr + up*.09*H, .085, .1), (ctr + up*.01*H, .096, .115)])
    add('Head', [(ctr + up*.004*H + fr*.105*H, .014, .02), (ctr - up*.04*H + fr*.118*H, .021, .03), (ctr - up*.052*H + fr*.108*H, .02, .02)]); add('Neck', [(nk + up*.0*H, .068, .068), (hd + up*.03*H, .062, .066)])
    if cap: add('Head', [(ctr + up*.03*H, .1, .118), (ctr + up*.06*H, .108, .125), (ctr + up*.085*H, .142, .155), (ctr + up*.1*H, .12, .13)]); add('Head', [(ctr + up*.02*H + fr*.1*H, .085, .085), (ctr + up*.045*H + fr*.09*H, .085, .08)])
    ag = {g.index for g in m.vertex_groups if any(q in g.name for q in ('Arm', 'Hand'))}   # hanging arms stand clear of the coat
    if clip in ('idle', 'agree', 'headShake', 'walk'):
        for v in m.data.vertices:
            w = sum(g.weight for g in v.groups if g.group in ag)
            if w > 0: v.co = Xi @ (X @ v.co + up*(.052 if coat else .03)*H*min(1, w))
    for md in list(m.modifiers):
        if md.type != 'ARMATURE': m.modifiers.remove(md)
    bpy.context.view_layer.update(); ws = m.matrix_world.to_scale()[0]; print('WS', ws, 'dimZ', max((m.matrix_world @ v.co).z for v in m.data.vertices)); rm = m.modifiers.new('rm', 'REMESH'); rm.voxel_size = vox/ws; rm.mode = 'VOXEL'; sm = m.modifiers.new('sm', 'SMOOTH'); sm.factor = .6; sm.iterations = 7
    m.data.materials.clear(); m.data.materials.append(M['sil']); [setattr(p, 'use_smooth', True) for p in m.data.polygons]; rm.use_smooth_shade = True
    E = link(bpy.data.objects.new('P', None)); arm.parent = E; E.scale = (h*(1.12 if child else 1),)*2 + (h,); E.location = loc; E.rotation_euler = (0, 0, heading + math.pi);
    if path:
        for t, p in path: E.location = p; E.keyframe_insert('location', frame=1 + t*FPS)
        lin(E)
    if lamp:   # lamp hangs from the right hand and stays upright
        Lp = lampobj(M, (0, 0, 0), amp=0, energy=lamp); c = Lp.constraints.new('COPY_LOCATION'); c.target = arm; c.subtarget = B['RightHand'].name
    return E, arm, B
def am():
    M = allmats(); M['sil'] = mat('sil', (.0015, .0015, .002), .95); return M
