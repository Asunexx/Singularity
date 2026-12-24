import json,numpy as np
from scipy.io import wavfile
EK={"a3":.9,"d5":.8,"g6":.7}
z=json.load(open("zaman0.json",encoding="utf8"));sr,x=wavfile.read("ses/anlatim0.wav");o=0;p=[];son=0
for l in z["l"]:
    l["t0"]+=o;l["t1"]+=o;l["w"]=[[a,b+o,c+o] for a,b,c in l["w"]]
    if l["id"] in EK:
        k=int((l["t1"]-o+.12)*sr);p+=[x[son:k],np.zeros(int(EK[l["id"]]*sr),x.dtype)];son=k;o+=EK[l["id"]]
p.append(x[son:]);z["sure"]+=o;json.dump(z,open("zaman.json","w",encoding="utf8"),ensure_ascii=False);wavfile.write("ses/anlatim_ham.wav",sr,np.concatenate(p));print(z["sure"],len(np.concatenate(p))/sr)
