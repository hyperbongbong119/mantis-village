import json,base64,os,sys,glob
from PIL import Image
# conv.py <src_gltf_dir> <out_models_dir> <out_tex_dir> <prefix> <texmax> names...
src,om,ot,pre,mx=sys.argv[1:6];names=sys.argv[6:]
os.makedirs(om,exist_ok=True);os.makedirs(ot,exist_ok=True)
done=set()
for n in names:
    p=os.path.join(src,n+'.gltf');d=json.load(open(p))
    for b in d['buffers']:
        if not b['uri'].startswith('data:'):
            b['uri']='data:application/octet-stream;base64,'+base64.b64encode(open(os.path.join(src,b['uri']),'rb').read()).decode()
    for m in d.get('materials',[]):
        m.pop('normalTexture',None);m.pop('occlusionTexture',None)
        pb=m.get('pbrMetallicRoughness',{});pb.pop('metallicRoughnessTexture',None)
    used=set()
    for m in d.get('materials',[]):
        t=m.get('pbrMetallicRoughness',{}).get('baseColorTexture')
        if t is not None: used.add(d['textures'][t['index']]['source'])
    for i,im in enumerate(d.get('images',[])):
        u=im['uri'];base=os.path.splitext(os.path.basename(u))[0]
        if i not in used:
            im['uri']='../tex/'+pre+'_blank.png';continue
        out=pre+'_'+base+'.png'
        if out not in done:
            sp=os.path.join(src,u)
            if not os.path.exists(sp): sp=os.path.join(src,'..','Textures',os.path.basename(u))
            if not os.path.exists(sp): sp=os.path.join(src,'..','..','Textures',os.path.basename(u))
            img=Image.open(sp);
            if max(img.size)>int(mx): img.thumbnail((int(mx),int(mx)),Image.LANCZOS)
            img.save(os.path.join(ot,out),optimize=True);done.add(out)
        im['uri']='../tex/'+out
    json.dump(d,open(os.path.join(om,pre+'_'+n+'.json'),'w'),separators=(',',':'))
Image.new('RGBA',(4,4),(255,255,255,255)).save(os.path.join(ot,pre+'_blank.png'))
print('ok',len(names),sorted(done))
