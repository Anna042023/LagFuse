#!/usr/bin/env python3
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

p=argparse.ArgumentParser()
p.add_argument('--input',default='../data/alibaba_server_usage_normalized.csv')
p.add_argument('--csv',default='structural_census.csv')
p.add_argument('--figure',default='structural_census.pdf')
a=p.parse_args()
df=pd.read_csv(a.input).sort_values(['machine_id','timestamp'])
limits=[32,64,128,256,512,1024,2000]
strides=[2,4,8,16,32,64]
rows=[]
for gl in limits:
    m=df[df.machine_id<=gl].copy()
    counts=m.groupby('machine_id').size()
    # DuckDB row_number() is one-based; original gate kept rn % stride == 1.
    m['rn']=m.groupby('machine_id').cumcount()+1
    for stride in strides:
        base=m[m.rn.mod(stride).eq(1)]
        for skew in (0,1):
            ev=base.groupby('machine_id').size().astype(float)
            if skew:
                w=pd.Series(np.where(ev.index<=8,12,np.where(ev.index<=32,4,1)),index=ev.index)
                ev=ev*w
            pair=float((ev*counts.reindex(ev.index)).sum())
            mr=int(len(m)); er=int(ev.sum()); probes=8.0*mr
            rows.append((gl,stride,skew,er,mr,pair,probes,pair/probes))
out=pd.DataFrame(rows,columns=['group_limit','stride','skew','event_rows','measurement_rows','pair_proxy','boundary_probe_proxy','pair_to_probe'])
out.to_csv(a.csv,index=False)
# compact grayscale heat maps
fig,axs=plt.subplots(1,2,figsize=(7.0,2.75),constrained_layout=True)
for ax,sk,title in zip(axs,[0,1],['Balanced events','Hot-key skew']):
    sub=out[out['skew'].eq(sk)].pivot(index='group_limit',columns='stride',values='pair_to_probe').reindex(limits[::-1])
    im=ax.imshow(np.log10(sub.values),aspect='auto',cmap='Greys')
    ax.set_xticks(range(len(strides)),strides); ax.set_xlabel('Event stride')
    ax.set_yticks(range(len(limits)),['all' if x==2000 else str(x) for x in limits[::-1]])
    if sk==0: ax.set_ylabel('Machine-set limit')
    else: ax.set_yticklabels([])
    ax.set_title(title)
    for i in range(sub.shape[0]):
        for j in range(sub.shape[1]):
            v=sub.values[i,j]
            ax.text(j,i,f'{v:.1f}',ha='center',va='center',fontsize=6.5,
                    color='white' if np.log10(v)>0.85 else 'black')
cb=fig.colorbar(im,ax=axs,shrink=.85); cb.set_label(r'$\log_{10}$(pair/probe work proxy)')
fig.savefig(a.figure,bbox_inches='tight')
print(out.groupby('skew').pair_to_probe.median())
print('range',out.pair_to_probe.min(),out.pair_to_probe.max())
