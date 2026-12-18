from pathlib import Path
import pandas as pd, matplotlib.pyplot as plt, numpy as np, math
P=Path(__file__).parent;A=P/'assets'
d=pd.read_csv(P/'spacex_launch_dash.csv');g=pd.read_csv(P/'spacex_launch_geo.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
sites=g.groupby('Launch Site')[['Lat','Long']].first()
def base(bounds, figsize=(10,5.3)):
 f,ax=plt.subplots(figsize=figsize)
 try:
  from mpl_toolkits.basemap import Basemap
  m=Basemap(projection='cyl',llcrnrlon=bounds[0],llcrnrlat=bounds[1],urcrnrlon=bounds[2],urcrnrlat=bounds[3],resolution='i',ax=ax)
  m.drawmapboundary(fill_color='#e5f2fb');m.fillcontinents(color='#eef1e7',lake_color='#e5f2fb');m.drawcoastlines(color='#7c999f');m.drawcountries(color='#aab5bb');m.drawstates(color='#aab5bb',linewidth=.4)
 except Exception:
  ax.set_facecolor('#eef5fa');ax.set_xlim(bounds[0],bounds[2]);ax.set_ylim(bounds[1],bounds[3]);ax.grid(alpha=.2);ax.set_xlabel('Longitude');ax.set_ylabel('Latitude')
 return f,ax
f,ax=base((-125,22,-75,46))
for name,r in sites.iterrows():
 ax.scatter(r.Long,r.Lat,c='#0f62a8',s=65,zorder=3,edgecolor='white')
 if name=='CCAFS LC-40': off=(-112,-18)
 elif name=='CCAFS SLC-40':off=(-112,3)
 elif name=='KSC LC-39A':off=(-112,22)
 else:off=(7,7)
 ax.annotate(name,(r.Long,r.Lat),xytext=off,textcoords='offset points',fontsize=10,weight='bold',arrowprops=dict(arrowstyle='-',color='#637e92'))
ax.set_title('Launch site locations from the course geographic dataset',fontweight='bold',pad=15)
f.tight_layout();f.savefig(A/'map35.png',dpi=160,bbox_inches='tight');plt.close(f)
# Separate outcome markers per launch for each site; deterministic visual offsets do not represent geography
f,ax=plt.subplots(figsize=(10,5.3)); colors={0:'#cc4a45',1:'#087f69'}
for i,(site,grp) in enumerate(g.groupby('Launch Site')):
 for k,(_,r) in enumerate(grp.iterrows()):
  ax.scatter(k%9,i+(k//9-1)*.16,s=120,c=colors[r['class']],edgecolor='white',linewidth=.6)
 ax.text(9.1,i,f"{grp['class'].sum()}/{len(grp)} landed",va='center',fontsize=11)
ax.set_yticks(range(4),sorted(g['Launch Site'].unique()));ax.set_xticks([]);ax.set_xlim(-.9,11.3);ax.set_ylim(-.55,3.5)
ax.scatter([],[],s=90,c=colors[1],label='Successful');ax.scatter([],[],s=90,c=colors[0],label='Unsuccessful');ax.legend(loc='upper center',bbox_to_anchor=(.5,1.09),ncol=2,frameon=False)
ax.set_title('One marker per launch, grouped by site',pad=28,fontweight='bold');f.tight_layout();f.savefig(A/'map36.png',dpi=160,bbox_inches='tight');plt.close(f)
# proximity schematic exact coordinate pair
la,lo=sites.loc['CCAFS LC-40'];ca,co=28.56367,-80.57163
f,ax=base((-80.583,28.556,-80.565,28.570))
ax.scatter([lo,co],[la,ca],c=['#0f62a8','#087f69'],s=110,edgecolor='white',zorder=5)
ax.plot([lo,co],[la,ca],color='#e06423',lw=3,zorder=4)
ax.annotate('CCAFS LC-40',(lo,la),xytext=(-70,-25),textcoords='offset points',fontweight='bold')
ax.annotate('Coastline sample',(co,ca),xytext=(2,18),textcoords='offset points',fontweight='bold')
ax.annotate('0.58 km',(lo+(co-lo)/2,la+(ca-la)/2),xytext=(-20,15),textcoords='offset points',color='#a84717',weight='bold',bbox=dict(facecolor='white',alpha=.9,edgecolor='none'))
ax.set_title('Straight-line distance to example coastline coordinate',pad=13,fontweight='bold')
f.tight_layout();f.savefig(A/'map37.png',dpi=160,bbox_inches='tight');plt.close(f)
# chart views match real Dash chart computations, static render
def pi(data,labels,colors,name,title):
 f,ax=plt.subplots(figsize=(9.9,5.5));ax.pie(data,labels=labels,colors=colors,autopct=lambda p:f'{p:.1f}%\n({round(p/100*sum(data))})',startangle=90,pctdistance=.65,textprops={'fontsize':12},wedgeprops={'edgecolor':'white','linewidth':2});ax.set_title(title,fontweight='bold',pad=16);f.tight_layout();f.savefig(A/f'{name}.png',dpi=150,bbox_inches='tight');plt.close(f)
s=d[d['class']==1].groupby('Launch Site')['class'].sum().sort_values(ascending=False)
pi(s.tolist(),s.index.tolist(),['#0f62a8','#16a28b','#d17b41','#647cb1'],'dash39','All sites • share of 24 successful landings')
pi([10,3],['Successful','Unsuccessful'],['#087f69','#d45243'],'dash40','KSC LC-39A • 13 launches')
f,axs=plt.subplots(2,1,figsize=(10.1,5.4),sharey=True)
for ax,(lo,hi) in zip(axs,[(0,10000),(3000,4000)]):
 q=d[d['Payload Mass (kg)'].between(lo,hi)]
 for j,(k,t) in enumerate(q.groupby('Booster Version Category')):
  ax.scatter(t['Payload Mass (kg)'],t['class'],s=45,label=k,alpha=.85)
 ax.set_xlim(lo-0.02*(hi-lo),hi+0.02*(hi-lo));ax.set_yticks([0,1],['Failure','Success']);ax.set_ylim(-.3,1.3);ax.set_title(f'Payload range: {lo:,} to {hi:,} kg | n={len(q)}');ax.grid(alpha=.2);ax.legend(ncol=5,fontsize=9,loc='center right')
axs[-1].set_xlabel('Payload mass (kg)');f.tight_layout();f.savefig(A/'dash41.png',dpi=150,bbox_inches='tight');plt.close(f)
