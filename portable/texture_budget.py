"""Choose atlas footprints in screen space. Recompress PNG data without changing filters or pixels."""
import json, math, struct, zlib


def sizes(spans, islands=0, text=False):
    if len(spans)!=3 or not spans[0]>spans[1]>spans[2]>0:
        raise ValueError('Three decreasing positive target spans required')
    floor=512 if islands>=34 or text else 256
    return [min(4096,max(floor,2**math.ceil(math.log2(px*1.6)))) for px in spans]


def compress_png(data):
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        return data
    chunks=[]
    stream=[]
    cursor=8
    while cursor<len(data):
        n=struct.unpack_from('>I',data,cursor)[0]
        packet=data[cursor:cursor+12+n]
        if len(packet)!=12+n or zlib.crc32(packet[4:-4])!=struct.unpack('>I',packet[-4:])[0]:
            raise ValueError('Invalid PNG')
        if packet[4:8]==b'IDAT':
            if not stream:chunks.append(None)
            stream.append(packet[8:-4])
        else:chunks.append(packet)
        cursor+=len(packet)
    raw=zlib.decompress(b''.join(stream))
    small=zlib.compress(raw,9)
    if zlib.decompress(small)!=raw:
        raise ValueError('Lossless compression failed')
    block=b'IDAT'+small
    packet=struct.pack('>I',len(small))+block+struct.pack('>I',zlib.crc32(block))
    result=data[:8]+b''.join(packet if v is None else v for v in chunks)
    return min((result,data),key=len)


def pack_glb(data):
    length=struct.unpack_from('<I',data,12)[0]
    meta=json.loads(data[20:20+length])
    blob=data[28+length:]
    image_ids={i['bufferView'] for i in meta.get('images',())}
    if len(meta['buffers'])!=1 or len(blob)!=struct.unpack_from('<I',data,20+length)[0]:
        raise ValueError('Expected a single embedded GLB buffer')
    output=bytearray()
    for i,view in enumerate(meta['bufferViews']):
        start=view.get('byteOffset',0)
        original=blob[start:start+view['byteLength']]
        piece=compress_png(original) if i in image_ids else original
        output.extend(bytes(-len(output)%4))
        view.update(byteOffset=len(output),byteLength=len(piece))
        output.extend(piece)
    meta['buffers'][0]['byteLength']=len(output)
    output.extend(bytes(-len(output)%4))
    encoded=json.dumps(meta,separators=(',',':')).encode()
    encoded+=b' '*(-len(encoded)%4)
    candidate=(struct.pack('<4sIIII',b'glTF',2,28+len(encoded)+len(output),len(encoded),0x4E4F534A)
               +encoded+struct.pack('<II',len(output),0x004E4942)+output)
    return min((candidate,data),key=len)
