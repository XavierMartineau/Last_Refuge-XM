"""Réunit le lobby Gate 4 et le bunker Z-17 en un seul monde (z17_monde.glb).
python3 merge_world.py lobby_gate4.glb bunker_lien.glb z17_monde.glb
Le bunker (version BUNKER_LINK=1, sans mur de fond) est placé pour que son tunnel d'arrivée
prolonge exactement le tunnel du coffre du lobby, derrière la porte automatique 'Porte_Auto_Bunker'.
Textures et matériaux identiques ne sont stockés qu'une fois."""
import sys, json, struct, hashlib, math

def load(p):
    b = open(p, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]
    js = json.loads(b[20:20 + L]); o = 20 + L; BL = struct.unpack('<I', b[o:o + 4])[0]
    return js, bytearray(b[o + 8:o + 8 + BL])

A, binA = load(sys.argv[1]); B, binB = load(sys.argv[2]); out = sys.argv[3]
# placement : bunker (x=31 ; y=45 ; z=0) -> lobby (0 ; 0 ; -27,6), axe +X du bunker -> +Z du lobby
TZ0 = -27.5; XB, YB = 31.0, 45.0
q = [0.0, -math.sin(math.pi / 4), 0.0, math.cos(math.pi / 4)]
tr = [0.0, -YB, TZ0 - .1 - XB]

def bv_bytes(js, binb, i):
    v = js['bufferViews'][i]; o = v.get('byteOffset', 0); return bytes(binb[o:o + v['byteLength']])
def push(data, v_template):
    while len(binA) % 4: binA.append(0)
    o = len(binA); binA.extend(data); v = dict(v_template); v['buffer'] = 0; v['byteOffset'] = o; v['byteLength'] = len(data)
    A['bufferViews'].append(v); return len(A['bufferViews']) - 1

# images (dédoublonnées par contenu)
hA = {hashlib.sha1(bv_bytes(A, binA, im['bufferView'])).hexdigest(): i for i, im in enumerate(A.get('images', []))}
imap = {}
for i, im in enumerate(B.get('images', [])):
    d = bv_bytes(B, binB, im['bufferView']); h = hashlib.sha1(d).hexdigest()
    if h in hA: imap[i] = hA[h]; continue
    nim = dict(im); nim['bufferView'] = push(d, B['bufferViews'][im['bufferView']]); A['images'].append(nim)
    imap[i] = hA[h] = len(A['images']) - 1
smap = {}
for i, s in enumerate(B.get('samplers', [])):
    A.setdefault('samplers', [])
    if s in A['samplers']: smap[i] = A['samplers'].index(s)
    else: A['samplers'].append(s); smap[i] = len(A['samplers']) - 1
tmap = {}
for i, t in enumerate(B.get('textures', [])):
    nt = dict(t); nt['source'] = imap[t['source']]
    if 'sampler' in t: nt['sampler'] = smap[t['sampler']]
    if nt in A['textures']: tmap[i] = A['textures'].index(nt)
    else: A['textures'].append(nt); tmap[i] = len(A['textures']) - 1
def remap_tex(o):
    if isinstance(o, dict):
        return {k: (tmap[v] if k == 'index' and isinstance(v, int) else remap_tex(v)) for k, v in o.items()}
    if isinstance(o, list): return [remap_tex(x) for x in o]
    return o
mmap = {}
for i, m in enumerate(B.get('materials', [])):
    nm = remap_tex(m)
    if nm in A['materials']: mmap[i] = A['materials'].index(nm)
    else:
        if any(x.get('name') == nm.get('name') for x in A['materials']): nm['name'] = nm['name'] + '_B'
        A['materials'].append(nm); mmap[i] = len(A['materials']) - 1
# géométrie
vmap = {}
for i, acc in enumerate(B['accessors']):
    bvi = acc['bufferView']
    if bvi not in vmap: vmap[bvi] = push(bv_bytes(B, binB, bvi), B['bufferViews'][bvi])
amap = {}
for i, acc in enumerate(B['accessors']):
    na = dict(acc); na['bufferView'] = vmap[acc['bufferView']]; A['accessors'].append(na); amap[i] = len(A['accessors']) - 1
mesh0 = len(A['meshes'])
for m in B['meshes']:
    nm = dict(m); prims = []
    for p in m['primitives']:
        np_ = dict(p); np_['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        if 'indices' in p: np_['indices'] = amap[p['indices']]
        if 'material' in p: np_['material'] = mmap[p['material']]
        prims.append(np_)
    nm['primitives'] = prims; A['meshes'].append(nm)
LA = A.setdefault('extensions', {}).setdefault('KHR_lights_punctual', {}).setdefault('lights', [])
light0 = len(LA); LA.extend(B.get('extensions', {}).get('KHR_lights_punctual', {}).get('lights', []))
cam0 = len(A.setdefault('cameras', [])); A['cameras'].extend(B.get('cameras', []))
node0 = len(A['nodes'])
for n in B['nodes']:
    nn = dict(n)
    if 'mesh' in n: nn['mesh'] = n['mesh'] + mesh0
    if 'camera' in n: nn['camera'] = n['camera'] + cam0
    if 'children' in n: nn['children'] = [c + node0 for c in n['children']]
    if 'extensions' in n and 'KHR_lights_punctual' in n['extensions']:
        nn['extensions'] = {'KHR_lights_punctual': {'light': n['extensions']['KHR_lights_punctual']['light'] + light0}}
    A['nodes'].append(nn)
A['nodes'].append(dict(name='Bunker_Z17_Raccord', translation=tr, rotation=q, children=[c + node0 for c in B['scenes'][0]['nodes']],
                       extras=dict(note='bunker raccordé au tunnel du coffre du lobby (porte Porte_Auto_Bunker)', zone=30)))
A['scenes'][0]['nodes'].append(len(A['nodes']) - 1)
for k in ('extensionsUsed', 'extensionsRequired'):
    u = sorted(set(A.get(k, [])) | set(B.get(k, [])))
    if u: A[k] = u
A['buffers'] = [dict(byteLength=len(binA))]
while len(binA) % 4: binA.append(0)
A['buffers'][0]['byteLength'] = len(binA)
js = json.dumps(A, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
with open(out, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binA)))
    f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack('<II', len(binA), 0x004E4942)); f.write(binA)
print('monde :', out, round((12 + 16 + len(js) + len(binA)) / 1e6, 2), 'Mo,', len(A['nodes']), 'nœuds,', len(LA), 'lumières,',
      len(A['images']), 'images (dont', len(imap) - sum(1 for v in imap.values() if v >= len(A['images']) - (len(B.get('images', [])) )), 'réutilisées)')
