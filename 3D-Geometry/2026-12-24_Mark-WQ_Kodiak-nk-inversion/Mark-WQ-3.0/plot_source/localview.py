from plots_extra import *
a,b=new(2,3.15,.34)
for j,ax in enumerate([a,b]):
    name(ax,['(a)   P/S 的四角残差','(b)   D/S 的四角残差'][j])
    q=100*ratios(X[2]-logY[2])[5:7,2:4,j];t=np.linspace(0,1,111)
    v=q[0,0]*(1-t)+q[1,0]*t;u=q[0,1]*(1-t)+q[1,1]*t
    z=-v/(u-v);yes=(z>=0)&(z<=1)
    ax.fill_between([0,1],0,1,color='#ebf4f4');ax.plot(t[yes],z[yes],c=[blue,amber][j])
    for i0,j0 in itertools.product([0,1],repeat=2):
        ax.scatter(i0,j0,c=teal,s=32)
        ax.text(i0*.70+.15,j0*.505+.115,format(q[i0,j0],'+.4f'),ha='center',va='center',fontsize=10.3,color=ink)
    ax.set(xlim=(-.065,1.065),ylim=(-.10,1.12),xticks=[0,.5,1],xticklabels=['1.95','2.025','2.10'],yticks=[0,.5,1],yticklabels=['0.60','0.675','0.75'],xlabel='n',ylabel='k')
savepic('corner')
