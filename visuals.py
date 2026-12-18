from pathlib import Path
import pandas as pd, folium, math
from folium.plugins import MarkerCluster, MousePosition
from dash import Dash, dcc, html, Input, Output
import plotly.express as px
P=Path(__file__).parent
geo=pd.read_csv(P/'spacex_launch_geo.csv')
df=pd.read_csv(P/'spacex_launch_dash.csv')
sites=geo.groupby('Launch Site')[['Lat','Long']].first()
m=folium.Map(location=[33,-98],zoom_start=4,tiles='OpenStreetMap')
for site,row in sites.iterrows():
 folium.CircleMarker([row.Lat,row.Long],radius=8,color='#005db0',fill=True,fill_opacity=1,tooltip=site).add_to(m)
 folium.Marker([row.Lat,row.Long],icon=folium.DivIcon(html=f'<div style="font-size:13px;font-weight:bold;color:#003b71;white-space:nowrap;margin-top:{-28 if site=="KSC LC-39A" else 11}px">{site}</div>')).add_to(m)
m.save(P/'assets/map35.html')
m=folium.Map(location=[28.56,-80.58],zoom_start=10,tiles='OpenStreetMap')
c=MarkerCluster().add_to(m)
for _,r in geo.iterrows():
 folium.Marker([r.Lat,r.Long],popup=f'{r["Launch Site"]} | Flight {r["Flight Number"]} | {"Success" if r["class"] else "Failure"}',icon=folium.Icon(color='green' if r['class']==1 else 'red',icon='ok' if r['class']==1 else 'remove')).add_to(c)
m.save(P/'assets/map36.html')
# coastline example supplied by lab; straight-line estimate from dataset coordinate.
lat,lon=sites.loc['CCAFS LC-40']; coast=(28.56367,-80.57163)
def distance(a,b):
 x,y=map(math.radians,a);u,v=map(math.radians,b)
 h=math.sin((u-x)/2)**2+math.cos(x)*math.cos(u)*math.sin((v-y)/2)**2
 return 6371*2*math.asin(math.sqrt(h))
m=folium.Map(location=[lat,lon],zoom_start=14,tiles='OpenStreetMap')
MousePosition().add_to(m)
folium.Marker([lat,lon],tooltip='CCAFS LC-40',icon=folium.Icon(color='blue')).add_to(m)
folium.Marker(coast,tooltip='Coastline sample',icon=folium.Icon(color='green')).add_to(m)
folium.PolyLine([(lat,lon),coast],color='#e06423',weight=4,tooltip=f'{distance((lat,lon),coast):.2f} km').add_to(m)
folium.Marker([(lat+coast[0])/2,(lon+coast[1])/2],icon=folium.DivIcon(html=f'<b style="white-space:nowrap;background:white;padding:4px">{distance((lat,lon),coast):.2f} km</b>')).add_to(m)
m.save(P/'assets/map37.html')
print(sites, distance((lat,lon),coast), flush=True)
app=Dash(__name__)
app.layout=html.Div(style={'fontFamily':'Arial','maxWidth':'1050px','margin':'12px auto','color':'#16344b'},children=[
 html.H2('SpaceX Launch Success Dashboard',style={'textAlign':'center','margin':'6px'}),
 html.Label('Launch site'),dcc.Dropdown(id='site-dropdown',options=[{'label':'All sites','value':'ALL'}]+[{'label':s,'value':s} for s in df['Launch Site'].unique()],value='ALL',clearable=False),
 dcc.Graph(id='success-pie',style={'height':'430px'}),
 html.Label('Payload range (kg)'),dcc.RangeSlider(id='payload-slider',min=0,max=10000,step=1000,marks={i:str(i) for i in range(0,10001,1000)},value=[0,10000]),
 dcc.Graph(id='success-scatter',style={'height':'450px'})])
@app.callback(Output('success-pie','figure'),Input('site-dropdown','value'))
def pie(site):
 if site=='ALL':
  d=df[df['class']==1].groupby('Launch Site').size().rename('successes').reset_index()
  fig=px.pie(d,values='successes',names='Launch Site',title='Successful landings by launch site',color_discrete_sequence=px.colors.qualitative.Safe)
 else:
  d=df[df['Launch Site']==site].copy();d['Outcome']=d['class'].map({1:'Successful',0:'Unsuccessful'})
  fig=px.pie(d,names='Outcome',title=f'Landing outcomes: {site}',color='Outcome',color_discrete_map={'Successful':'#0c8872','Unsuccessful':'#d45243'})
 fig.update_traces(textinfo='label+percent+value');fig.update_layout(font_size=16,margin=dict(t=55,b=15,l=30,r=30),showlegend=False)
 return fig
@app.callback(Output('success-scatter','figure'),[Input('site-dropdown','value'),Input('payload-slider','value')])
def scatter(site,ran):
 d=df[df['Payload Mass (kg)'].between(*ran)]
 if site!='ALL':d=d[d['Launch Site']==site]
 fig=px.scatter(d,x='Payload Mass (kg)',y='class',color='Booster Version Category',hover_data=['Launch Site'],title='Payload mass vs. landing outcome')
 fig.update_layout(font_size=16,margin=dict(t=55,b=35,l=45,r=25),yaxis=dict(tickvals=[0,1],ticktext=['Failure (0)','Success (1)'],range=[-.2,1.2]),legend_title='Booster category')
 fig.update_traces(marker=dict(size=11,opacity=.8))
 return fig
if __name__=='__main__':
 app.run(host='127.0.0.1',port=8050,debug=False)
