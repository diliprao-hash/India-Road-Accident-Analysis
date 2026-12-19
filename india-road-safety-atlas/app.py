from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='India Road Safety Atlas', page_icon='🚦', layout='wide')

# Approximate representative locations, not accident locations or boundaries.
LOCATIONS = {
    'Andhra Pradesh': (16.51, 80.52), 'Arunachal Pradesh': (27.08, 93.61),
    'Assam': (26.14, 91.79), 'Bihar': (25.61, 85.14),
    'Chhattisgarh': (21.25, 81.63), 'Goa': (15.49, 73.83),
    'Gujarat': (23.22, 72.65), 'Haryana': (29.15, 76.33),
    'Himachal Pradesh': (31.10, 77.17), 'Jammu and Kashmir': (33.73, 75.15),
    'Jharkhand': (23.34, 85.31), 'Karnataka': (12.97, 77.59),
    'Kerala': (10.53, 76.21), 'Madhya Pradesh': (23.26, 77.41),
    'Maharashtra': (19.75, 75.71), 'Manipur': (24.82, 93.95),
    'Meghalaya': (25.57, 91.88), 'Mizoram': (23.73, 92.72),
    'Nagaland': (25.67, 94.11), 'Odisha': (20.30, 85.82),
    'Punjab': (30.90, 75.85), 'Rajasthan': (26.91, 75.79),
    'Sikkim': (27.33, 88.61), 'Tamil Nadu': (11.13, 78.66),
    'Telangana': (17.39, 78.49), 'Tripura': (23.83, 91.28),
    'Uttarakhand': (30.32, 78.03), 'Uttar Pradesh': (26.85, 80.95),
    'West Bengal': (23.23, 87.86), 'Andaman and Nicobar Islands': (11.62, 92.73),
    'Chandigarh': (30.73, 76.78), 'Dadra and Nagar Haveli': (20.27, 73.01),
    'Daman and Diu': (20.40, 72.83), 'Delhi': (28.61, 77.21),
    'Lakshadweep': (10.57, 72.64), 'Puducherry': (11.94, 79.81)
}
YEARS = [2016, 2017, 2018, 2019]
METRICS = {
    'Accident count': 'Acc', 'National accident share (%)': 'Share',
    'Accidents per lakh population': 'Per_Lakh_Population',
    'Accidents per 10,000 vehicles': 'Per_10000_Vehicles',
    'Accidents per 10,000 km of roads': 'Per_10000_Km'
}

@st.cache_data
def load_data():
    df = pd.read_csv(Path(__file__).parent / 'cleaned_road_accidents.csv')
    df['Latitude'] = df.State.map(lambda name: LOCATIONS[name][0])
    df['Longitude'] = df.State.map(lambda name: LOCATIONS[name][1])
    return df


def make_map(view, column, label, year, style='carto-positron'):
    available = view.dropna(subset=[column]).copy()
    missing = view[view[column].isna()]
    # A small minimum size keeps zero/small values visible; colour encodes the raw value.
    if not available.empty:
        available['Marker_size'] = available[column].clip(lower=0) ** 0.5 + 1
        fig = px.scatter_map(available, lat='Latitude', lon='Longitude',
            color=column, size='Marker_size', size_max=33, color_continuous_scale='YlOrRd',
            hover_name='State', custom_data=['State'],
            hover_data={'Latitude': False, 'Longitude': False, 'Marker_size': False,
                        column: ':,.2f' if column.startswith(('Per_', 'Share')) else ':,.0f'},
            labels={column: label}, center={'lat': 22.2, 'lon': 80.4}, zoom=3.45,
            map_style=style)
    else:
        fig = go.Figure()
        fig.update_layout(map=dict(style=style, center=dict(lat=22.2, lon=80.4), zoom=3.45))
    if not missing.empty:
        fig.add_trace(go.Scattermap(lat=missing.Latitude, lon=missing.Longitude,
            mode='markers', marker=dict(size=10, color='#8795a1'), name='Unavailable',
            text=missing.State, customdata=missing[['State']].values,
            hovertemplate='%{text}<br>Value unavailable<extra></extra>'))
    fig.update_layout(height=600, margin=dict(l=0,r=0,t=12,b=0),
                      coloraxis_colorbar=dict(title=label, thickness=13),
                      clickmode='event+select', uirevision='india-map')
    return fig


def show(fig, key):
    fig.update_layout(margin=dict(l=12,r=15,t=55,b=15), font=dict(size=13),
                      legend_title_text='', hoverlabel=dict(namelength=-1))
    st.plotly_chart(fig, use_container_width=True, key=key)


df = load_data()
st.markdown('''<style>
[data-testid="stAppViewContainer"] {background: linear-gradient(180deg,#f4f8fc 0%,#ffffff 60%);}
[data-testid="stMetric"] {background:#fff;border:1px solid #dce5ee;border-radius:14px;padding:16px;}
[data-testid="stSidebar"] {border-right:1px solid #dce5ee;}
</style>''', unsafe_allow_html=True)
st.caption('SOCIAL IMPACT  /  EXPLORATORY DATA ANALYSIS  /  2016–2019')
st.title('🚦 India Road Safety Atlas')
st.write('Explore historical road accident counts, regional differences and exposure-adjusted indicators.')

with st.sidebar:
    st.header('Dashboard filters')
    metric = st.selectbox('Map & ranking indicator', list(METRICS))
    available_years = YEARS[:3] if METRICS[metric] == 'Per_10000_Km' else YEARS
    year = st.select_slider('Survey year', options=available_years, value=available_years[-1])
    selected = st.multiselect('States / UTs (empty = all)', sorted(df.State))
    top_n = st.slider('Ranking length', 3, 20, 10)
    ranking = st.radio('Ranking order', ['Highest', 'Lowest'], horizontal=True)
    map_style = st.selectbox('Map appearance', ['carto-positron','open-street-map','carto-darkmatter'],
                             format_func=lambda x: {'carto-positron':'Light','open-street-map':'Street map','carto-darkmatter':'Dark'}[x])
    st.caption('All filters apply to the selected regions. Map points are representative locations.')

view = df[df.State.isin(selected)].copy() if selected else df.copy()
column = f'{METRICS[metric]}_{year}'
acc = f'Acc_{year}'
total = view[acc].sum()
prev = view[f'Acc_{year-1}'].sum() if year > 2016 else None
change = (total/prev - 1)*100 if prev else None
highest = view.dropna(subset=[column]).nlargest(1,column)
a,b,c,d = st.columns(4)
a.metric(f'Accidents in {year}', f'{total:,}', delta=None if change is None else f'{change:+.2f}% vs {year-1}', delta_color='inverse')
b.metric('Regions selected', len(view))
c.metric('Four-year accident count', f'{view.Total_Accidents.sum():,}')
d.metric('Share of national count', f'{total/df[acc].sum()*100:.1f}%')

map_tab, trend_tab, compare_tab, table_tab = st.tabs(['🗺️ Map & rankings','📈 Trends','🔍 Compare states','📋 Data & quality'])
with map_tab:
    st.subheader(f'{metric} · {year}')
    left,right=st.columns([1.65,1])
    with left:
        st.caption('Zoom, pan and hover for state values. Grey markers indicate unavailable data.')
        st.plotly_chart(make_map(view,column,metric,year,map_style),use_container_width=True,key='india_map')
    with right:
        rank = view.dropna(subset=[column]).sort_values(column,ascending=ranking=='Lowest').head(top_n)
        fig=px.bar(rank.iloc[::-1],x=column,y='State',orientation='h',color=column,
                   color_continuous_scale='YlOrRd',title=f'{ranking} {len(rank)} regions',labels={column:metric},height=550)
        fig.update_layout(coloraxis_showscale=False)
        show(fig,'ranking')
        if not highest.empty:
            st.caption(f'Highest available value: {highest.iloc[0].State} ({highest.iloc[0][column]:,.2f}).')
    if view[column].isna().any():
        st.warning('Missing values excluded from numeric rankings: '+', '.join(view.loc[view[column].isna(),'State']))
    if column=='Per_10000_Km_2018': st.info('2018 road-length figures are provisional.')
    l,r=st.columns(2)
    top=view.nlargest(5,acc)[['State',acc]].copy()
    rest=total-top[acc].sum()
    if rest>0: top=pd.concat([top,pd.DataFrame({'State':['Other selected regions'],acc:[rest]})],ignore_index=True)
    with l: show(px.pie(top,names='State',values=acc,hole=.55,title=f'Accident distribution · {year}'),'share')
    with r:
        plot=view.sort_values('Percentage_Change').copy()
        plot['Direction']=plot.Percentage_Change.map(lambda v:'Increase' if v>0 else ('Decrease' if v<0 else 'No change'))
        show(px.bar(plot,x='Percentage_Change',y='State',orientation='h',color='Direction',
                    color_discrete_map={'Increase':'#c24b39','Decrease':'#16877b','No change':'#8795a1'},
                    title='Four-year percentage change (2016–2019)',height=max(380, len(plot)*21),
                    labels={'Percentage_Change':'Change (%)'}),'change')

with trend_tab:
    st.subheader('How did accidents change over time?')
    trend=pd.DataFrame({'Year':YEARS,'Accidents':[view[f'Acc_{y}'].sum() for y in YEARS]})
    trend['Year-on-year change (%)']=trend.Accidents.pct_change()*100
    l,r=st.columns(2)
    with l: show(px.line(trend,x='Year',y='Accidents',markers=True,title='Accident trend · selected regions').update_xaxes(dtick=1),'trend')
    with r: show(px.bar(trend.dropna(),x='Year',y='Year-on-year change (%)',title='Annual percentage change').update_xaxes(dtick=1),'yoy')
    heat=view.set_index('State')[[f'Acc_{y}' for y in YEARS]].copy()
    heat.columns=YEARS
    show(go.Figure(go.Heatmap(z=heat.values,x=[str(y) for y in YEARS],y=heat.index,colorscale='Blues',
           hovertemplate='%{y}<br>%{x}: %{z:,} accidents<extra></extra>')).update_layout(title='State-by-year accident heatmap',height=max(420,len(heat)*23)),'heatmap')

with compare_tab:
    st.subheader('Compare individual states / UTs')
    names=sorted(view.State)
    defaults=[n for n in ['Telangana','Tamil Nadu'] if n in names] or names[:2]
    regions=st.multiselect('Select regions to compare',names,default=defaults,key='compare_regions')
    if regions:
        records=[]
        for _, row in view[view.State.isin(regions)].iterrows():
            for y in available_years:
                records.append({'State':row.State,'Year':y,metric:row[f'{METRICS[metric]}_{y}']})
        long=pd.DataFrame(records)
        show(px.line(long,x='Year',y=metric,color='State',markers=True,title=f'{metric} by year').update_xaxes(dtick=1),'compare_line')
        show(px.bar(long,x='Year',y=metric,color='State',barmode='group',title='Year-by-year comparison').update_xaxes(dtick=1),'compare_bar')
        st.dataframe(long.pivot(index='State',columns='Year',values=metric),use_container_width=True)
    else: st.info('Choose at least one region.')
    st.subheader('Accident count vs population-adjusted rate')
    scatter=view.dropna(subset=[f'Per_Lakh_Population_{year}'])
    show(px.scatter(scatter,x=acc,y=f'Per_Lakh_Population_{year}',hover_name='State',
                    labels={acc:'Accident count',f'Per_Lakh_Population_{year}':'Accidents per lakh population'},
                    title=f'Absolute counts and normalized rates · {year}'),'scatter')
    st.caption('High absolute counts do not necessarily imply high population-adjusted rates. Missing rates are omitted.')

with table_tab:
    st.subheader('Explore and download the selected data')
    search=st.text_input('Search for a state or UT')
    table=view[view.State.str.contains(search,case=False,regex=False)].drop(columns=['Latitude','Longitude'])
    cols=list(dict.fromkeys(['State',acc,column,'Total_Accidents','Percentage_Change']))
    st.dataframe(table[cols].sort_values(acc,ascending=False),hide_index=True,use_container_width=True)
    st.download_button('Download filtered CSV',table.to_csv(index=False),'filtered_road_accidents.csv','text/csv')
    st.markdown('#### Missing values in the selected regions')
    missing=view.drop(columns=['Latitude','Longitude']).isna().sum()
    st.dataframe(missing[missing>0].rename('Missing values').to_frame(),use_container_width=True)
    st.info('Unverified missing rates are retained. The national total row was removed before aggregation. The file contains historical state/UT aggregates, not individual crashes.')

st.divider()
st.caption('Source: supplied RA2019_A2.csv (original publisher not independently verified). Historical reporting regions; modern basemap may differ. Map points are approximate representative locations, not crash sites. Accident counts do not measure deaths or injuries. AI-assisted analysis.')
