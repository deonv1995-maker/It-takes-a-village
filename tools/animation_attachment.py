"""Embed a canonical equipment mesh on the moving grip joint in a derived GLB."""
import numpy as np


def attach_equipment(doc, binary, equipment, rig, item):
    source, raw = equipment
    assert len(source['meshes']) == 1 and source['nodes'][0]['mesh'] == 0
    assert item['grip']['handleAxis'] == [1, 0, 0]
    assert item['grip']['palmNormal'] == [0, 1, 0]
    offsets = {k: len(doc[k]) for k in ('meshes', 'materials', 'textures',
                                        'samplers', 'images', 'accessors', 'bufferViews')}
    binary.extend(bytes(-len(binary) % 4))
    for view in source['bufferViews']:
        view['byteOffset'] = len(binary) + view.get('byteOffset', 0)
    binary.extend(raw)
    for accessor in source['accessors']:
        accessor['bufferView'] += offsets['bufferViews']
    for image in source['images']:
        image['bufferView'] += offsets['bufferViews']
    for texture in source['textures']:
        texture['source'] += offsets['images']
        texture['sampler'] += offsets['samplers']
    for material in source['materials']:
        material['pbrMetallicRoughness']['baseColorTexture']['index'] += offsets['textures']
    for primitive in source['meshes'][0]['primitives']:
        primitive['material'] += offsets['materials']
        primitive['indices'] += offsets['accessors']
        for key in primitive['attributes']:
            primitive['attributes'][key] += offsets['accessors']
    for key in offsets:
        doc[key].extend(source[key])
    socket = doc['nodes'][1 + rig.lookup['grip']]
    socket.setdefault('children', []).append(len(doc['nodes']))
    doc['nodes'].append({
        'name': source['nodes'][0]['name'], 'mesh': offsets['meshes'],
        'translation': (-np.array(item['grip']['position'])).tolist(),
        'extras': {'workingPoint': item['grip']['workingPoint']},
    })
