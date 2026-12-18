from pathlib import Path
import pandas as pd, numpy as np, json, sqlite3, warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.base import clone
from math import radians,sin,cos,sqrt,atan2
P=Path(__file__).parent; A=P/'assets'; A.mkdir(exist_ok=True)
df=pd.read_csv(P/'dataset_part_2.csv')
X=pd.read_csv(P/'dataset_part_3.csv')
features=pd.get_dummies(df[['FlightNumber','PayloadMass','Orbit','LaunchSite','Flights','GridFins','Reused','Legs','LandingPad','Block','ReusedCount','Serial']],columns=['Orbit','LaunchSite','LandingPad','Serial']).astype(float)
dashdf=pd.read_csv(P/'spacex_launch_dash.csv')
geo=pd.read_csv(P/'spacex_launch_geo.csv')
sql=pd.read_csv(P/'Spacex.csv').dropna(subset=['Date'])
print('SITES',df.groupby('LaunchSite').Class.agg(['count','sum','mean']), 'SQL dates', sql.Date.head(), 'DASH', dashdf.groupby('Launch Site')['class'].agg(['count','sum','mean']), flush=True)
con=sqlite3.connect(':memory:');sql.to_sql('SPACEXTABLE',con,index=False)
q=[
'SELECT DISTINCT "Launch_Site" FROM SPACEXTABLE',
'SELECT "Date","Launch_Site","Booster_Version","Payload","PAYLOAD_MASS__KG_" FROM SPACEXTABLE WHERE "Launch_Site" LIKE \'CCA%\' LIMIT 5',
'SELECT SUM("PAYLOAD_MASS__KG_") AS Total_Payload_kg FROM SPACEXTABLE WHERE "Customer" = \'NASA (CRS)\'',
'SELECT AVG("PAYLOAD_MASS__KG_") AS Average_Payload_kg FROM SPACEXTABLE WHERE "Booster_Version" = \'F9 v1.1\'',
'SELECT MIN("Date") AS First_Ground_Landing FROM SPACEXTABLE WHERE "Landing_Outcome" = \'Success (ground pad)\'',
'SELECT DISTINCT "Booster_Version","PAYLOAD_MASS__KG_" FROM SPACEXTABLE WHERE "Landing_Outcome" = \'Success (drone ship)\' AND "PAYLOAD_MASS__KG_" > 4000 AND "PAYLOAD_MASS__KG_" < 6000',
'SELECT "Mission_Outcome",COUNT(*) AS Total FROM SPACEXTABLE GROUP BY "Mission_Outcome"',
'SELECT DISTINCT "Booster_Version","PAYLOAD_MASS__KG_" FROM SPACEXTABLE WHERE "PAYLOAD_MASS__KG_" = (SELECT MAX("PAYLOAD_MASS__KG_") FROM SPACEXTABLE)',
'SELECT SUBSTR("Date",6,2) AS Month,"Landing_Outcome","Booster_Version","Launch_Site" FROM SPACEXTABLE WHERE SUBSTR("Date",1,4)=\'2015\' AND "Landing_Outcome"=\'Failure (drone ship)\'',
'SELECT "Landing_Outcome",COUNT(*) AS Landing_Count FROM SPACEXTABLE WHERE "Date" BETWEEN \'2010-06-04\' AND \'2017-03-20\' GROUP BY "Landing_Outcome" ORDER BY Landing_Count DESC'
]
queries=[]
for n,s in enumerate(q,1):
 t=pd.read_sql_query(s,con); print(n,t.to_string(index=False),flush=True);queries.append({'query':s,'columns':list(t),'rows':t.fillna('').values.tolist()})
# Visuals, exact source data
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#26394d','axes.edgecolor':'#a6b6c5','xtick.color':'#26394d','ytick.color':'#26394d','axes.titlesize':15})
GREEN='#087f69'; RED='#d45243'; BLUE='#0f62a8'
def plot_scatter(col,cat,name,xlab):
 f,ax=plt.subplots(figsize=(10.1,5.3))
 cats=list(dict.fromkeys(df[cat])); cats=sorted(cats)
 for k,(val,c,lab) in enumerate([(0,RED,'Unsuccessful'),(1,GREEN,'Successful')]):
  d=df[df.Class==val]
  ax.scatter(d[col],d[cat].map({v:i for i,v in enumerate(cats)}),s=58,c=c,alpha=.79,label=lab,edgecolors='white',linewidth=.35)
 ax.set_yticks(range(len(cats)),cats);ax.set_xlabel(xlab);ax.set_ylabel('');ax.grid(axis='x',alpha=.2);ax.legend(loc='upper center',bbox_to_anchor=(.5,1.12),ncol=2,frameon=False);f.tight_layout();f.savefig(A/f'{name}.png',dpi=150,bbox_inches='tight');plt.close(f)
plot_scatter('FlightNumber','LaunchSite','eda18','Flight number')
plot_scatter('PayloadMass','LaunchSite','eda19','Payload mass (kg)')
orbits=df.groupby('Orbit').Class.agg(['count','mean']).sort_values('mean',ascending=False)
f,ax=plt.subplots(figsize=(10,5.4)); x=np.arange(len(orbits)); bars=ax.bar(x,orbits['mean']*100,color=BLUE);ax.set_xticks(x,orbits.index,rotation=35,ha='right');ax.set_ylim(0,111);ax.set_ylabel('Landing success (%)');ax.grid(axis='y',alpha=.2)
for b,(name,r) in zip(bars,orbits.iterrows()): ax.text(b.get_x()+b.get_width()/2,b.get_height()+2,f'{r["mean"]:.0%}\nn={int(r["count"])}',ha='center',fontsize=9)
f.tight_layout();f.savefig(A/'eda20.png',dpi=150,bbox_inches='tight');plt.close(f)
plot_scatter('FlightNumber','Orbit','eda21','Flight number')
plot_scatter('PayloadMass','Orbit','eda22','Payload mass (kg)')
years=df.assign(Year=pd.to_datetime(df.Date).dt.year).groupby('Year').Class.agg(['count','mean'])
f,ax=plt.subplots(figsize=(10,5.4));ax.plot(years.index,years['mean']*100,'o-',color=GREEN,lw=2.8);ax.set_ylim(-5,105);ax.set_ylabel('Landing success (%)');ax.set_xlabel('Launch year');ax.set_xticks(years.index);ax.grid(alpha=.2);f.tight_layout();f.savefig(A/'eda23.png',dpi=150,bbox_inches='tight');plt.close(f)
# dashboard metrics
site=dashdf.groupby('Launch Site')['class'].agg(['count','sum','mean']).sort_values('mean',ascending=False)
boost=dashdf.groupby('Booster Version Category')['class'].agg(['count','sum','mean']).sort_values('mean',ascending=False)
payload=dashdf.groupby(pd.cut(dashdf['Payload Mass (kg)'],bins=range(0,11000,1000),include_lowest=True),observed=True)['class'].agg(['count','sum','mean'])
print('dashboard stats',site,boost,payload,flush=True)
def recs(d): return {str(k):{str(c):float(v) for c,v in r.items()} for k,r in d.iterrows()}
out={'sql':queries,'sites':recs(df.groupby('LaunchSite').Class.agg(['count','sum','mean'])),'orbits':recs(orbits),'years':recs(years),'dash_sites':recs(site),'boost':recs(boost),'payload':recs(payload),'feature_count':features.shape[1],'model_feature_count':X.shape[1],'df_rows':len(df),'sql_rows':len(sql),'geo_rows':len(geo),'dash_rows':len(dashdf),'payload_missing_raw':int(pd.read_csv(P/'dataset_part_1.csv').PayloadMass.isna().sum()),'landing_missing':int(df.LandingPad.isna().sum()),'class_count':int(df.Class.sum()),'static_year':str(json.load(open(P/'API_call_spacex_api.json'))[0]['static_fire_date_utc'])[:4]}
(P/'stats.json').write_text(json.dumps(out,indent=2))
# Course notebook sequence (scaler is fit across all rows, disclosed)
Xt=StandardScaler().fit_transform(X); y=df.Class.to_numpy()
Xtr,Xte,ytr,yte=train_test_split(Xt,y,test_size=.2,random_state=2)
estimators=[('Logistic regression',LogisticRegression(max_iter=2000),{'C':[.01,.1,1],'penalty':['l2'],'solver':['lbfgs']}),('SVM',SVC(),{'kernel':['linear','rbf','poly','sigmoid'],'C':np.logspace(-3,3,5),'gamma':np.logspace(-3,3,5)}),('Decision tree',DecisionTreeClassifier(random_state=2),{'criterion':['gini','entropy'],'splitter':['best','random'],'max_depth':[2*n for n in range(1,10)],'max_features':['sqrt'],'min_samples_leaf':[1,2,4],'min_samples_split':[2,5,10]}),('KNN',KNeighborsClassifier(),{'n_neighbors':list(range(1,11)),'algorithm':['auto','ball_tree','kd_tree','brute'],'p':[1,2]})]
results=[]
for name,est,params in estimators:
 cv=GridSearchCV(est,params,cv=10,n_jobs=2)
 cv.fit(Xtr,ytr);p=cv.predict(Xte)
 cm=confusion_matrix(yte,p,labels=[0,1])
 r={'name':name,'cv':float(cv.best_score_), 'test':float(cv.score(Xte,yte)),'params':cv.best_params_,'matrix':cm.tolist()};results.append(r); print('MODEL',r,flush=True)
out['models']=results;out['test_count']=len(yte)
# Prefer best validation accuracy among models with max test score for report, stable tie
best=sorted(results,key=lambda z:(z['test'],z['cv']),reverse=True)[0];out['best']=best
(P/'stats.json').write_text(json.dumps(out,indent=2,default=lambda x:float(x)))
print('DONE',flush=True)
