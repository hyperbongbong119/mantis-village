import json,base64,os,sys
# embed.py <gltf_dir> <out_models_dir> names...
src,om=sys.argv[1:3]
for n in sys.argv[3:]:
    d=json.load(open(os.path.join(src,n+'.gltf')))
    for b in d['buffers']:
        if not b['uri'].startswith('data:'):
            b['uri']='data:application/octet-stream;base64,'+base64.b64encode(open(os.path.join(src,b['uri']),'rb').read()).decode()
    json.dump(d,open(os.path.join(om,n+'.json'),'w'),separators=(',',':'))
    print(n,os.path.getsize(os.path.join(om,n+'.json'))//1024,'KB')
