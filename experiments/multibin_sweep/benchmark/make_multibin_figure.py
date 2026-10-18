#!/usr/bin/env python3
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
here=Path(__file__).resolve().parent
x=pd.read_csv(here/'multibin_sweep.csv')
mat=x.pivot(index='groups',columns='bins',values='speedup').sort_index()
fig,ax=plt.subplots(figsize=(3.35,2.55))
im=ax.imshow(mat.values,aspect='auto')
ax.set_xticks(range(len(mat.columns)),[str(v) for v in mat.columns],fontsize=7)
ax.set_yticks(range(len(mat.index)),[str(v) for v in mat.index],fontsize=7)
ax.set_xlabel('Lag bins',fontsize=8); ax.set_ylabel('Groups',fontsize=8)
for i in range(mat.shape[0]):
  for j in range(mat.shape[1]):
    ax.text(j,i,f'{mat.iloc[i,j]:.2f}x',ha='center',va='center',fontsize=6.3)
fig.colorbar(im,ax=ax,label='Pair-enumeration / fused latency')
fig.tight_layout()
fig.savefig(here/'multibin_sensitivity.pdf',bbox_inches='tight')
