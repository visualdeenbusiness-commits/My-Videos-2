import sys,math,urllib.request,concurrent.futures as cf,numpy as np,cv2,time
O=sys.argv[1];U='https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/%d/%d/%d'
def get(a):
    for k in range(5):
        try:
            d=urllib.request.urlopen(urllib.request.Request(U%a,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read();i=cv2.imdecode(np.frombuffer(d,np.uint8),1)
            if i is not None:return a,cv2.resize(i,(256,256))
        except Exception as e:er=e;time.sleep(1+k)
    print('miss',a,er);return a,np.zeros((256,256,3),np.uint8)
def tex(n,z,l0,t0,l1,t1,p):
    N=256*2**z;X=lambda lo:(lo+180)/360*N;Y=lambda la:(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*N
    x0,x1=int(X(l0)//256),int(X(l1)//256);y0,y1=int(Y(t0)//256),int(Y(t1)//256);m=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256,3),np.uint8)
    with cf.ThreadPoolExecutor(24) as e:
        for (zz,y,x),i in e.map(get,[(z,y,x) for y in range(y0,y1+1) for x in range(x0,x1+1)]):m[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=i
    w,h=int((l1-l0)*p),int((t0-t1)*p);mx=np.tile((X(l0+(np.arange(w)+.5)/p)-x0*256).astype(np.float32),(h,1));my=np.repeat((Y(t0-(np.arange(h)+.5)/p)-y0*256).astype(np.float32)[:,None],w,1)
    cv2.imwrite(f'{O}/{n}.jpg',cv2.remap(m,mx,my,cv2.INTER_LINEAR if n!='us' else cv2.INTER_AREA),[1,93]);print(n,m.shape,w,h)
U=U.replace('USGSImageryOnly','USGSShadedReliefOnly');tex('rel8',8,-125,45,-105,30,180);tex('rel10',10,-120,39,-111,34.5,480)
