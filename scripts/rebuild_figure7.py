from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import fitz
from matplotlib import font_manager
R=Path(__file__).resolve().parents[1]
O=R/'figures'; O.mkdir(exist_ok=True)
font_manager.fontManager.addfont('/usr/share/fonts/opentype/linux-libertine/LinLibertine_R.otf')
plt.rcParams.update({'font.family':'Linux Libertine O','font.size':8,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'pdf.fonttype':42,'ps.fonttype':42})
adata=pd.read_csv(R/'data/deployment_results.csv')
assert len(adata)==24
# A7a: every archived configuration at its unjittered native coordinate.
f=plt.figure(figsize=(3.34,1.77));a=f.add_axes([.16,.24,.80,.58]);a.spines[['top','right']].set_visible(False);a.tick_params(length=2,pad=2)
for sk,m,lab in [(0,'o','Balanced'),(1,'s','Skewed')]:
 df=adata[adata['skew']==sk];a.plot(df.pair_proxy/1e6,df.speedup,linestyle='none',marker=m,fillstyle='none',markersize=3.6,label=lab)
a.axhline(1,ls='--',lw=.7);a.set_ylim(.45,3.7);a.set_xlim(0,8);a.set_xlabel('Candidate-pair capacity (millions)',labelpad=3);a.set_ylabel('Baseline/LagFuse latency',labelpad=2);a.legend(frameon=False,ncol=2,fontsize=7,loc='upper right',handletextpad=.2,columnspacing=.7)
f.text(.5,.975,'(a) Per-configuration ratios',ha='center',va='top',fontsize=8)
f.savefig(O/'A07a.pdf');plt.close(f)
# A7b uses the frozen printed five-number summary, not inferred samples.
f=plt.figure(figsize=(3.34,1.03));a=f.add_axes([.16,.39,.80,.42]);a.bxp([dict(med=1.228,q1=.934,q3=1.609,whislo=.653,whishi=3.359,fliers=[])],vert=False,showfliers=False,positions=[0],widths=.45)
a.axvline(1,ls='--',lw=.7);a.set_xlim(.45,3.55);a.set_xticks([.5,1,1.5,2,2.5,3,3.5]);a.set_yticks([]);a.set_xlabel('Baseline/LagFuse latency',labelpad=2);a.tick_params(length=2,pad=2);a.spines[['top','left','right']].set_visible(False);f.text(.02,.98,'(b) Five-number summary',va='top',fontsize=8);f.savefig(O/'A07b.pdf');plt.close(f)
d=fitz.open();p=d.new_page(width=240.48,height=201.6)
for n,rect in [('A07a.pdf',(0,0,240.48,127.44)),('A07b.pdf',(0,127.44,240.48,201.6))]:
 t=fitz.open(O/n);p.show_pdf_page(fitz.Rect(rect),t,0)
d.save(O/'A07.pdf');d.close()

print("Regenerated A Figure 7 from stored coordinates and frozen five-number summary")
