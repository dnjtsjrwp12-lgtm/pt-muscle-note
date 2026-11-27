"""Z-Anatomy FBX -> grouped, decimated GLB for PT 근육노트.
Run: python3 -I build.py
Mapped muscles are merged per (app id, side) into meshes named  m:<id>:<l|r>
Other muscles stay separate, named                               o:<English name>:<l|r>
Skeleton is merged into one mesh named                           bone
"""
import bpy, re, os, json

HERE = os.path.dirname(os.path.abspath(__file__))

MAP = {
 'scm': ['Sternocleidomastoid muscle'],
 'levator': ['Levator scapulae'],
 'uptrap': ['Descending part of trapezius muscle'],
 'midtrap': ['Transverse part of trapezius muscle', 'Ascending part of trapezius muscle'],
 'adelt': ['Clavicular part of deltoid muscle'],
 'mdelt': ['Acromial part of deltoid muscle'],
 'pdelt': ['Scapular spinal part of deltoid muscle'],
 'supra': ['Supraspinatus muscle'],
 'infra': ['Infraspinatus muscle', 'Teres minor muscle'],
 'subscap': ['Subscapularis muscle'],
 'teresmaj': ['Teres major muscle'],
 'pec': ['Clavicular head of pectoralis major muscle', 'Sternocostal head of pectoralis major muscle', '(Abdominal part of pectoralis major muscle)'],
 'pecminor': ['Pectoralis minor muscle'],
 'serratus': ['Serratus anterior muscle'],
 'biceps': ['Long head of biceps brachii', 'Short head of biceps brachii'],
 'brachialis': ['Brachialis muscle', 'Coracobrachialis muscle'],
 'triceps': ['Lateral head of triceps brachii', 'Long head of triceps brachii', 'Medial head of triceps brachii', 'Anconeus muscle'],
 'brachiorad': ['Brachioradialis muscle'],
 'forearmF': ['Flexor carpi radialis', 'Palmaris longus muscle', 'Humeral head of flexor carpi ulnaris', 'Ulnar head of flexor carpi ulnaris',
              'Humero-ulnar head of flexor digitorum superficialis', 'Radial head of flexor digitorum superficialis', 'Flexor digitorum profundus',
              'Flexor pollicis longus', 'Superficial head of pronator teres', 'Deep head of pronator teres', 'Pronator quadratus'],
 'forearmE': ['Extensor carpi radialis brevis', 'Extensor carpi radialis longus', 'Extensor digitorum', 'Extensor digiti minimi',
              'Humeral head of extensor carpi ulnaris', 'Ulnar head of extensor carpi ulnaris', 'Supinator', 'Abductor pollicis longus',
              'Extensor pollicis brevis', 'Extensor pollicis longus', 'Extensor indicis'],
 'rectus': ['Rectus abdominis muscle', 'Pyramidalis muscle'],
 'oblique': ['External abdominal oblique muscle', 'Internal abdominal oblique muscle'],
 'tva': ['Transversus abdominis muscle'],
 'diaphragm': ['Diaphragm'],
 'iliopsoas': ['Psoas major', 'Iliacus muscle'],
 'tfl': ['Tensor fasciae latae'],
 'itband': ['Iliotibial tract'],
 'rectfem': ['Rectus femoris muscle'],
 'quads': ['Vastus lateralis muscle', 'Vastus medialis muscle', 'Vastus intermedius muscle'],
 'adductor': ['Adductor longus', 'Adductor brevis', 'Adductor magnus', '(Adductor minimus)', 'Pectineus muscle', 'Gracilis muscle'],
 'sartorius': ['Sartorius muscle'],
 'hams': ['Long head of biceps femoris', 'Short head of biceps femoris', 'Semitendinosus muscle', 'Semimembranosus muscle'],
 'glutemax': ['Gluteus maximus muscle'],
 'glutemed': ['Gluteus medius muscle'],
 'glutemin': ['Gluteus minimus muscle'],
 'deeprot': ['Piriformis muscle', 'Superior gemellus muscle', 'Inferior gemellus muscle', 'Obturator internus', 'Obturator externus', 'Quadratus femoris muscle'],
 'gastroc': ['Lateral head of gastrocnemius', 'Medial head of gastrocnemius', 'Plantaris muscle'],
 'soleus': ['Soleus muscle'],
 'tibialis': ['Tibialis anterior muscle'],
 'tibpost': ['Tibialis posterior muscle'],
 'fibularis': ['Fibularis longus muscle', 'Fibularis brevis muscle', 'Fibularis tertius muscle'],
 'popliteus': ['Popliteus muscle'],
 'erector': ['Iliocostalis colli muscle', 'Iliocostalis lumborum muscle', 'Iliocostalis thoracis muscle', 'Longissimus colli muscle',
             'Longissimus thoracis muscle', 'Spinalis capitis muscle', 'Spinalis colli muscle', 'Spinalis thoracis muscle'],
 'multifidus': ['Multifidus colli muscle', 'Multifidus lumborum muscle', 'Multifidus thoracis muscle', 'Rotatores', 'Semispinalis thoracis muscle'],
 'ql': ['Quadratus lumborum muscle'],
 'lats': ['Latissimus dorsi muscle'],
 'rhomboid': ['Rhomboid major muscle', 'Rhomboid minor muscle'],
 'dnf': ['Longus colli muscle', 'Longus capitis muscle', 'Rectus anterior capitis muscle'],
 'scalene': ['Scalenus anterior muscle', 'Scalenus medius muscle', 'Scalenus posterior muscle'],
 'suboccip': ['Rectus posterior major capitis muscle', 'Rectus posterior minor capitis muscle', 'Obliquus inferior capitis muscle', 'Obliquus superior capitis muscle'],
 'splenius': ['Splenius capitis muscle', 'Splenius colli muscle', 'Semispinalis colli muscle', 'Longissimus capitis muscle'],
}
NAME2ID = {n: k for k, v in MAP.items() for n in v}

# not worth shipping: invisible/internal or non-muscle soft tissue
DROP = re.compile(r'bursa|fascia(?!e)|septum|sheath|retinacul|cross section|aponeuro|ligament|arytenoid|crico|thyro|pharyn|glossus|'
                  r'rectus muscle|oblique muscle$|tarsus|palpebr|common tendinous ring|trochlea|coccyg|pubo|anal|tendinous arch|linea alba|'
                  r'intertransversarii|interspinales|levatores|intercostal|transversus thoracis|serratus posterior|subclavius|palatoph|stylo|'
                  r'geniohyoid|mylohyoid|digastric|lumbrical|interossei|iliopectineal', re.I)


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def base_side(name):
    m = re.match(r'^(.*?)\.([lr])(?:\.\d+)?$', name)
    return (m.group(1), m.group(2)) if m else (re.sub(r'\.\d+$', '', name), 'c')


def decimate(o, ratio):
    if ratio >= 1:
        return
    mod = o.modifiers.new('dec', 'DECIMATE')
    mod.ratio = ratio
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=mod.name)


def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    o.data.name = name
    return o


def prep(objs):
    """apply transforms, strip materials/uvs/custom data to keep file small"""
    for o in objs:
        if o.data.users > 1:
            o.data = o.data.copy()
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in objs:
        o.data.materials.clear()
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        while o.data.color_attributes:
            o.data.color_attributes.remove(o.data.color_attributes[0])


clear()
bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, 'dl/Muscular.fbx'))
# unparent everything keeping world transform
for o in bpy.data.objects:
    if o.parent:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in [o for o in bpy.data.objects if o.type != 'MESH']:
    bpy.data.objects.remove(o, do_unlink=True)

groups, others, dropped = {}, [], 0
for o in list(bpy.data.objects):
    b, s = base_side(o.name)
    if b in NAME2ID:
        groups.setdefault((NAME2ID[b], s), []).append(o)
    elif DROP.search(b) or len(o.data.vertices) < 60:
        bpy.data.objects.remove(o, do_unlink=True); dropped += 1
    else:
        others.append(o)
prep(list(bpy.data.objects))

missing = [n for n in NAME2ID if not any(base_side(o.name)[0] == n for v in groups.values() for o in v)]
print('missing names:', missing)

RATIO_M = float(os.environ.get('RM', '0.32'))
RATIO_O = float(os.environ.get('RO', '0.2'))
for (mid, s), objs in groups.items():
    o = join(objs, f'm:{mid}:{s}')
    decimate(o, RATIO_M * (0.25 if mid == 'itband' else 1))
for o in others:
    b, s = base_side(o.name)
    o.name = f'o:{b}:{s}'
    decimate(o, RATIO_O)
print('groups', len(groups), 'others', len(others), 'dropped', dropped)

# ---- skeleton ----
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, 'dl/Skeletal.fbx'))
new = [o for o in bpy.data.objects if o not in before]
for o in new:
    if o.parent:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in [o for o in new if o.type != 'MESH']:
    bpy.data.objects.remove(o, do_unlink=True)
bones = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
bones = [o for o in bones if not re.search(r'cross section|cartilage|ligament|disc|teeth|tooth', o.name, re.I) and len(o.data.vertices) >= 40]
for o in [o for o in bpy.data.objects if o not in before and o not in bones]:
    bpy.data.objects.remove(o, do_unlink=True)
prep(bones)
bone = join(bones, 'bone')
decimate(bone, float(os.environ.get('RB', '0.12')))

tot = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print('objects', len(bpy.data.objects), 'faces', tot)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, 'raw.glb'), export_format='GLB', export_materials='NONE',
                          export_texcoords=False, export_normals=True, export_apply=True, export_yup=True)
print('exported', os.path.getsize(os.path.join(HERE, 'raw.glb')))
