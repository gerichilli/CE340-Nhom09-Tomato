"""
CE340 - Nhom 09 - SV2 - Buoc 23: kiem tra loi nen den tren CHINH CAC FILE BAN GIAO (mo_hinh_v2/, mo_hinh/).
Khac buoc 16 (buoc 16 tu huan luyen mot ban rieng roi moi do). Do 5 viec:
 1. dem anh nen den / trang / khac theo lop (vien 8%: trung vi max(R,G,B) < 50 la den, trung vi min > 200 la trang)
 2. accuracy tren test v2 chia theo kieu nen
 3. du doan tren khung mot mau khong co qua
 4. thu nho qua tren anh test nen den that (them vien den)
 5. doi nen trang sang den / xam bang mat na cua buoc 16
Ket qua: ket_qua_v2/kiem_tra_nen_den/ket_qua.json
Chay:  ~/.venvs/ce340/bin/python 23_kiem_tra_nen_den.py
"""
import os, sys, json, numpy as np
from PIL import Image
os.environ["TF_CPP_MIN_LOG_LEVEL"]="3"
import tensorflow as tf
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(HERE,"..")
OUT=os.path.join(HERE,"ket_qua_v2","kiem_tra_nen_den"); os.makedirs(OUT,exist_ok=True)
CL=["Ripe","Rotten","Unripe"]; S=160
def load(ds,split):
    xs,ys,ns=[],[],[]
    for ci,cl in enumerate(CL):
        d=os.path.join(P,ds,split,cl)
        for f in sorted(os.listdir(d)):
            if f.startswith("."): continue
            im=Image.open(os.path.join(d,f)).convert("RGB"); w,h=im.size; c=min(w,h); l,t=(w-c)//2,(h-c)//2
            xs.append(np.asarray(im.crop((l,t,l+c,t+c)).resize((S,S),Image.BILINEAR))); ys.append(ci); ns.append(f)
    return np.stack(xs),np.array(ys),ns
def nen(x):
    """phan loai nen theo vien 8%: den / trang / khac"""
    v=int(S*0.08); m=np.ones((S,S),bool); m[v:-v,v:-v]=False
    px=x[:,m,:].astype(int); mx=np.median(px.max(-1),1); mn=np.median(px.min(-1),1)
    r=np.full(len(x),"khac",dtype=object); r[mx<50]="den"; r[mn>200]="trang"; return r
def chay(path,x):
    it=tf.lite.Interpreter(model_path=path,num_threads=4); it.allocate_tensors()
    i,o=it.get_input_details()[0],it.get_output_details()[0]; out=[]
    for k in range(len(x)):
        a=x[k:k+1].astype(np.float32)
        if i["dtype"]==np.int8: s,z=i["quantization"]; a=np.clip(np.round(a/s+z),-128,127).astype(np.int8)
        it.set_tensor(i["index"],a); it.invoke(); p=it.get_tensor(o["index"])[0]
        if o["dtype"]==np.int8: s,z=o["quantization"]; p=(p.astype(np.float32)-z)*s
        out.append(p)
    return np.array(out)
K={}
print("=== 1. So anh theo kieu nen va lop")
D={}
for ds in ("Dataset_clean","Dataset_v2"):
    for sp in ("train","val","test"):
        x,y,n=load(ds,sp); b=nen(x); D[ds,sp]=(x,y,b)
        t={k:[int(((b==k)&(y==c)).sum()) for c in range(3)] for k in ("den","trang","khac")}
        K[f"dem/{ds}/{sp}"]=t; print(ds,sp,t,flush=True)
M={"v2_int8":P+"/HaMi_SV2/mo_hinh_v2/tomato_mobilenetv2_int8.tflite","v2_f32":P+"/HaMi_SV2/mo_hinh_v2/tomato_mobilenetv2_float32.tflite",
   "v1_int8":P+"/HaMi_SV2/mo_hinh/tomato_mobilenetv2_int8.tflite"}
x,y,b=D["Dataset_v2","test"]
print("=== 2. Mo hinh v2 tren test v2, theo kieu nen")
PR={}
for ten in ("v2_int8","v2_f32"):
    p=chay(M[ten],x); PR[ten]=p; pr=p.argmax(1)
    for k in ("den","trang","khac"):
        m=b==k
        cm=[[int(((y==c)&(pr==d)&m).sum()) for d in range(3)] for c in range(3)]
        K[f"test/{ten}/{k}"]=dict(n=int(m.sum()),acc=float((pr[m]==y[m]).mean()),cm=cm); print(ten,k,K[f"test/{ten}/{k}"],flush=True)
    sai=pr!=y; print(ten,"do tin cay TB khi dung/sai:",round(float(p.max(1)[~sai].mean()),3),round(float(p.max(1)[sai].mean()),3),"| sai co tin cay>=0.8:",int((sai&(p.max(1)>=0.8)).sum()),"/",int(sai.sum()))
print("=== 3. Anh mot mau, khong co qua")
for ten,mau in (("den",(0,0,0)),("xam toi",(40,40,40)),("xam",(128,128,128)),("trang",(255,255,255)),("do",(170,40,35)),("xanh la",(90,140,80)),("go nau",(181,140,99))):
    a=np.zeros((1,S,S,3),np.uint8); a[:]=mau
    r={t:[round(float(v),3) for v in chay(M[t],a)[0]] for t in M}; K[f"mau/{ten}"]=r; print(ten,r,flush=True)
rng=np.random.default_rng(0); a=np.clip(rng.normal(12,6,(20,S,S,3)),0,255).astype(np.uint8)
print("den co nhieu (20 anh):",{t:np.bincount(chay(M[t],a).argmax(1),minlength=3).tolist() for t in M})
print("=== 4. Thu nho qua tren nen den (anh test nen den that)")
def thu_nho(xs,ti,mau=None):
    out=[]
    for im in xs:
        s=max(8,int(S*ti)); nh=np.asarray(Image.fromarray(im).resize((s,s),Image.BILINEAR))
        v=int(S*0.08); mm=np.ones((S,S),bool); mm[v:-v,v:-v]=False
        c=np.median(im[mm],0).astype(np.uint8) if mau is None else np.array(mau,np.uint8)
        a=np.zeros((S,S,3),np.uint8); a[:]=c; o=(S-s)//2; a[o:o+s,o:o+s]=nh; out.append(a)
    return np.stack(out)
md=b=="den"
for ti in (1.0,0.8,0.6,0.45,0.3):
    a=thu_nho(x[md],ti,(0,0,0)) if ti<1 else x[md]
    for ten in ("v2_int8","v2_f32"):
        pr=chay(M[ten],a).argmax(1); yy=y[md]
        r=dict(acc=round(float((pr==yy).mean()),3),recall=[round(float((pr[yy==c]==c).mean()),3) if (yy==c).any() else None for c in range(3)],du_doan=np.bincount(pr,minlength=3).tolist(),n_lop=np.bincount(yy,minlength=3).tolist())
        K[f"thu_nho_den/{ten}/{ti}"]=r; print("ti le qua",ti,ten,r,flush=True)
print("=== 5. Anh nen trang: doi sang den, roi thu nho")
from scipy import ndimage
def mat_na(im):
    sang=(im.min(-1)>200)&((im.max(-1).astype(int)-im.min(-1))<30)
    nh,_=ndimage.label(sang); cham=set(np.unique(np.concatenate([nh[0],nh[-1],nh[:,0],nh[:,-1]])))-{0}
    return np.isin(nh,list(cham))
ms=np.stack([mat_na(im) for im in x]); ti_=ms.mean((1,2)); ch=(ti_>0.25)&(ti_<0.9)
xs,ys,mm=x[ch].copy(),y[ch],ms[ch]
for ten_nen,mau in (("trang goc",None),("den",(0,0,0)),("xam toi 40",(40,40,40)),("xam 128",(128,128,128))):
    a=xs.copy()
    if mau is not None: a[mm]=mau
    for ten in ("v2_int8","v2_f32","v1_int8"):
        p=chay(M[ten],a); pr=p.argmax(1)
        r=dict(n=int(len(ys)),acc=round(float((pr==ys).mean()),3),recall=[round(float((pr[ys==c]==c).mean()),3) for c in range(3)],du_doan=np.bincount(pr,minlength=3).tolist(),tin_cay_khi_sai=round(float(p.max(1)[pr!=ys].mean()),3) if (pr!=ys).any() else None)
        K[f"doi_nen/{ten}/{ten_nen}"]=r; print(ten_nen,ten,r,flush=True)
json.dump(K,open(os.path.join(OUT,"ket_qua.json"),"w"),indent=1,ensure_ascii=False)
print("XONG")
