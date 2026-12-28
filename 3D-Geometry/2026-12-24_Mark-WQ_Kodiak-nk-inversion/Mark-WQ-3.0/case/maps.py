"""Plot four colour panels from an input grid and measurements. Use --refs for per-colour defaults."""
from invert import *
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm,LinearSegmentedColormap
def contours(ax,Z,extent=None,cap=10,zoom=False):
    s,R,_,E,B,x,y,mask=Z
    def q(v):return np.maximum(v,.01)
    ax.grid(False);bg=LinearSegmentedColormap.from_list('temp',['#086f76','#8bc9bd','#e8f3ef','#f1f2f7','#faf9f5'])
    heat=ax.pcolormesh(x,y,q(E.T),shading='nearest',cmap=bg,norm=LogNorm(.01,cap),rasterized=True)
    return heat
def panel(ax,z,yobs,title,limit=None,tag=False):
    h=contours(ax,z)
    s,R,_,E,B,x,y,mask=z
    ds=ratios(B)-ratios(yobs)
    for d,color,ls in [(0,'#2b409b','-'),(1,'#bd5007','--')]:
        if np.min(ds[:,:,d])<0<np.max(ds[:,:,d]):ax.contour(x,y,ds[:,:,d].T,[0],colors=[color],linestyles=[ls],linewidths=1.7)
    if mask.any() and not mask.all():ax.contour(x,y,E.T,[s['screen']],colors=['#418973'],linewidths=.86)
    if R:
        for j,r in enumerate(R):
            ax.plot(r['n'],r['k'],'o',ms=6,mec='#152c42',mfc='white',mew=1.6,zorder=9)
            if tag:ax.annotate('ABC'[j],(r['n'],r['k']),xytext=(-2,11),textcoords='offset points',weight='bold')
    else:ax.scatter(s['n'],s['k'],s=48,marker='x',color='#982a26',zorder=10)
    ax.set(xlabel='n',ylabel='k',xlim=(x[0],x[-1]),ylim=(y[0],y[-1]));ax.set_title(title,loc='left',fontsize=11)
    if limit:ax.set(xlim=limit[0],ylim=limit[1])
    return h
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('grid');p.add_argument('obs');p.add_argument('out');p.add_argument('--refs');p.add_argument('--screen',type=float,default=.5);p.add_argument('--n0',type=float,default=1.8);p.add_argument('--k0',type=float,default=1.2)
    o=p.parse_args();root=Path(o.out);require(not root.exists(),'Use a new folder')
    grid=read(o.grid);obs=read(o.obs)
    C,n,k,X,Y=parse(grid,obs)
    data=run(grid,obs,root,o.screen,361,o.n0,o.k0,read(o.refs) if o.refs else None)
    fig,axes=plt.subplots(2,2,figsize=(9.6,7.6),constrained_layout=True)
    for c,ax,z,v in zip(C,axes.flat,data,Y):
        heat=panel(ax,z,v,str(int(c))+' nm   |   isolated roots '+str(len(z[1])))
    fig.colorbar(heat,ax=axes.ravel().tolist(),label='100 x RMS log residual after gain removal')
    fig.suptitle('Solid blue: P/S     Dashed amber: D/S     Ring: root     Cross: closest sample\nGreen contour: screening threshold    (display floor 0.01, ceiling 10)',fontsize=11)
    plt.savefig(root/'contours.png',dpi=185)
