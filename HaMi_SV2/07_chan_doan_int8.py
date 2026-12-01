"""CE340 - Nhom 09 - SV2 - Buoc 7: chan doan vi sao ban int8 tut do chinh xac.
Huan luyen lai 1 cau hinh (seed 42) roi thu 4 cach luong tu hoa: int8 voi 300 / 1500 anh hieu chinh,
kich hoat 16 bit + trong so 8 bit, va chi luong tu hoa trong so (dynamic range).
Chay:  ~/.venvs/ce340/bin/python 07_chan_doan_int8.py V3Smin_160 V2a035_96"""
import os, sys, importlib.util, tempfile, shutil, numpy as np
os.environ["TF_CPP_MIN_LOG_LEVEL"]="3"
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location("k6",os.path.join(H,"06_khao_sat_thiet_bi_bien.py")); k6=importlib.util.module_from_spec(spec); spec.loader.exec_module(k6)
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight
b2=k6.b2
def conv(model,x_rep,mode):
    sm=tempfile.mkdtemp(); model.export(sm,verbose=False)
    c=tf.lite.TFLiteConverter.from_saved_model(sm)
    def rep():
        for i in range(len(x_rep)): yield [x_rep[i:i+1].astype(np.float32)]
    c.optimizations=[tf.lite.Optimize.DEFAULT]; c.representative_dataset=rep
    if mode=="int8":
        c.target_spec.supported_ops=[tf.lite.OpsSet.TFLITE_BUILTINS_INT8]; c.inference_input_type=tf.int8; c.inference_output_type=tf.int8
    elif mode=="16x8":
        c.target_spec.supported_ops=[tf.lite.OpsSet.EXPERIMENTAL_TFLITE_BUILTINS_ACTIVATIONS_INT16_WEIGHTS_INT8]
    elif mode=="dyn":
        c.representative_dataset=None
    d=c.convert(); shutil.rmtree(sm,ignore_errors=True); return d
for name in sys.argv[1:]:
    cfg=k6.CONFIGS[name]; size=cfg["size"]; seed=42
    tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(seed); b2.SEED=seed
    xtr,ytr,_=b2.load_split("train",size); xva,yva,_=b2.load_split("valid",size)
    cw={i:float(v) for i,v in enumerate(compute_class_weight("balanced",classes=np.arange(3),y=ytr))}
    model,base=k6.make_model(cfg["arch"],size)
    model.compile(tf.keras.optimizers.Adam(k6.LR),loss="sparse_categorical_crossentropy",metrics=["accuracy"])
    model.fit(b2.dataset(xtr,ytr,True,cw),validation_data=b2.dataset(xva,yva,False),epochs=k6.EPOCHS,verbose=0)
    # thong ke dau ra GAP
    feat=tf.keras.Model(model.input, model.layers[-4].output)(xva[:300]).numpy()
    print(name,"GAP feat: max",feat.max(),"p99",np.percentile(feat,99),"mean",feat.mean(),flush=True)
    rng=np.random.default_rng(seed)
    for mode,n in [("int8",300),("int8",1500),("16x8",300),("dyn",0)]:
        xr=xtr[rng.choice(len(xtr),n,replace=False)] if n else xtr[:1]
        p=os.path.join(tempfile.gettempdir(),"cd.tflite"); open(p,"wb").write(conv(model,xr,mode))
        pv,_=b2.run_tflite(p,xva); print(name,mode,n,"val acc",round(b2.metrics(yva,pv)["accuracy"],4),os.path.getsize(p)//1024,"KB",flush=True)
