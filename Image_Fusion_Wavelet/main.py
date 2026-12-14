import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np
import math, os

def forward1(x):
    return (x[0::2] + x[1::2]) / math.sqrt(2), (x[0::2] - x[1::2]) / math.sqrt(2)

def inverse1(a, d):
    out = np.empty(a.size * 2, dtype=float)
    out[0::2] = (a + d) / math.sqrt(2)
    out[1::2] = (a - d) / math.sqrt(2)
    return out

def dwt2(img, levels):
    cur = np.asarray(img, dtype=float)
    bands = []
    for _ in range(levels):
        h, w = cur.shape
        h, w = h // 2 * 2, w // 2 * 2
        cur = cur[:h, :w]
        ra = np.empty((h, w//2)); rd = np.empty((h, w//2))
        for r in range(h):
            ra[r], rd[r] = forward1(cur[r])
        ll = np.empty((h//2, w//2)); lh = ll.copy()
        hl = ll.copy(); hh = ll.copy()
        for c in range(w//2):
            ll[:,c], lh[:,c] = forward1(ra[:,c])
            hl[:,c], hh[:,c] = forward1(rd[:,c])
        bands.append((lh, hl, hh))
        cur = ll
    return cur, bands

def idwt2(approx, bands):
    cur = approx.copy()
    for lh, hl, hh in bands[::-1]:
        h, w = cur.shape
        low = np.empty((2*h,w)); high = np.empty((2*h,w))
        for c in range(w):
            low[:,c] = inverse1(cur[:,c], lh[:,c])
            high[:,c] = inverse1(hl[:,c], hh[:,c])
        out = np.empty((2*h,2*w))
        out[:,0::2] = (low+high)/math.sqrt(2)
        out[:,1::2] = (low-high)/math.sqrt(2)
        cur = out
    return cur

def fuse(a_img, b_img, levels=2, rule="Maximum", denoise=False):
    a = np.asarray(a_img.convert("L"), dtype=float)
    b = np.asarray(b_img.convert("L"), dtype=float)
    h, w = min(a.shape[0],b.shape[0]), min(a.shape[1],b.shape[1])
    m = 2**levels
    h, w = h//m*m, w//m*m
    if h < m or w < m:
        raise ValueError("الصورتان صغيرتان جدًا لمستوى التحويل المختار.")
    a,b = a[:h,:w], b[:h,:w]
    aa, da = dwt2(a,levels); ab, db = dwt2(b,levels)
    choose = lambda x,y: (x+y)/2 if rule=="Average" else np.where(np.abs(x)>=np.abs(y),x,y)
    approx = choose(aa,ab)
    details=[]
    for ba,bb in zip(da,db):
        bands=[]
        for x,y in zip(ba,bb):
            z=choose(x,y)
            if denoise:
                sigma=np.median(np.abs(z))/0.6745
                t=sigma*math.sqrt(2*math.log(max(z.size,2)))
                z=np.sign(z)*np.maximum(np.abs(z)-t,0)
            bands.append(z)
        details.append(tuple(bands))
    result=np.clip(np.rint(idwt2(approx,details)),0,255).astype("uint8")
    return Image.fromarray(result), a, b

def psnr(a,b):
    mse=np.mean((a.astype(float)-b.astype(float))**2)
    return float("inf") if mse==0 else 20*math.log10(255/math.sqrt(mse))

def ssim_estimate(a,b):
    x,y=a.astype(float).ravel(),b.astype(float).ravel()
    c1,c2=(.01*255)**2,(.03*255)**2
    mx,my=x.mean(),y.mean()
    vx,vy=x.var(),y.var()
    cov=np.mean((x-mx)*(y-my))
    return ((2*mx*my+c1)*(2*cov+c2))/((mx*mx+my*my+c1)*(vx+vy+c2))

class App:
    def __init__(self, root):
        self.root=root
        root.title("Image Fusion Using Wavelet Transform")
        root.geometry("1050x700")
        self.pa=self.pb=None
        self.result=None
        self.photos=[None,None,None]
        bar=ttk.Frame(root,padding=12); bar.pack(fill="x")
        ttk.Label(bar,text="Image Fusion Using Haar Wavelet Transform",font=("Arial",16,"bold")).grid(row=0,column=0,columnspan=6,sticky="w")
        self.la=ttk.Label(bar,text="Image A: not selected"); self.la.grid(row=1,column=0,sticky="w",pady=8)
        ttk.Button(bar,text="Choose Image A",command=self.pick_a).grid(row=1,column=1,padx=5)
        self.lb=ttk.Label(bar,text="Image B: not selected"); self.lb.grid(row=2,column=0,sticky="w",pady=5)
        ttk.Button(bar,text="Choose Image B",command=self.pick_b).grid(row=2,column=1,padx=5)
        ttk.Label(bar,text="Levels").grid(row=1,column=2,padx=8)
        self.levels=tk.IntVar(master=root,value=2)
        ttk.Spinbox(bar,from_=1,to=4,width=5,textvariable=self.levels).grid(row=1,column=3)
        ttk.Label(bar,text="Rule").grid(row=2,column=2,padx=8)
        self.rule=tk.StringVar(master=root,value="Maximum")
        ttk.Combobox(bar,textvariable=self.rule,values=["Maximum","Average"],state="readonly",width=10).grid(row=2,column=3)
        self.denoise=tk.BooleanVar(master=root,value=False)
        ttk.Checkbutton(bar,text="Denoise",variable=self.denoise).grid(row=1,column=4,rowspan=2,padx=8)
        ttk.Button(bar,text="Fuse Images",command=self.run).grid(row=1,column=5,rowspan=2,padx=8)
        area=ttk.Frame(root,padding=10); area.pack(fill="both",expand=True)
        self.labels=[]
        for i,title in enumerate(["Image A","Image B","Fused Result"]):
            area.columnconfigure(i,weight=1); area.rowconfigure(1,weight=1)
            ttk.Label(area,text=title,font=("Arial",11,"bold")).grid(row=0,column=i)
            frame=ttk.LabelFrame(area); frame.grid(row=1,column=i,sticky="nsew",padx=5,pady=5)
            label=ttk.Label(frame,text="No image",anchor="center"); label.pack(fill="both",expand=True)
            self.labels.append(label)
        bottom=ttk.Frame(root,padding=10); bottom.pack(fill="x")
        self.status=tk.StringVar(master=root,value="Choose two images to start.")
        ttk.Label(bottom,textvariable=self.status,wraplength=800).pack(side="left",fill="x",expand=True)
        ttk.Button(bottom,text="Save Result",command=self.save).pack(side="right")

    def pick(self):
        return filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg *.bmp *.tif *.tiff")])
    def show(self,i,img):
        p=img.copy(); p.thumbnail((310,430))
        self.photos[i]=ImageTk.PhotoImage(p)
        self.labels[i].configure(image=self.photos[i],text="")
    def pick_a(self):
        self.pa=self.pick()
        if self.pa:
            self.la.config(text="Image A: "+os.path.basename(self.pa))
            self.show(0,Image.open(self.pa).convert("L"))
    def pick_b(self):
        self.pb=self.pick()
        if self.pb:
            self.lb.config(text="Image B: "+os.path.basename(self.pb))
            self.show(1,Image.open(self.pb).convert("L"))
    def run(self):
        if not self.pa or not self.pb:
            messagebox.showwarning("Missing images","Choose Image A and Image B first."); return
        try:
            self.result,a,b=fuse(Image.open(self.pa),Image.open(self.pb),int(self.levels.get()),self.rule.get(),self.denoise.get())
            self.show(2,self.result)
            r=np.asarray(self.result,dtype=float)
            self.status.set(f"Completed | PSNR A: {psnr(a,r):.2f} dB | PSNR B: {psnr(b,r):.2f} dB | SSIM estimate A: {ssim_estimate(a,r):.4f} | B: {ssim_estimate(b,r):.4f}")
        except Exception as e:
            messagebox.showerror("Fusion error",str(e))
    def save(self):
        if self.result is None:
            messagebox.showinfo("No result","Run fusion first."); return
        path=filedialog.asksaveasfilename(defaultextension=".png",filetypes=[("PNG","*.png")],initialfile="fused_result.png")
        if path:
            self.result.save(path); messagebox.showinfo("Saved","Result saved successfully.")

if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
