#!/usr/bin/env python
# coding: utf-8

# ### Latest Enrollment Dashboard

# In[2]:


import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- Page Configuration ---
st.set_page_config(
    page_title="Enrollment Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Styling ---
st.markdown("""
<style>
    /* Main title button styling (enlarged) */
    div.stButton > button:first-child {
        background-color: transparent;
        color: #0c0c0d;
        border: none;
        text-align: left;
        padding: 0;
        font-size: 2.2rem; /* Increased size */
        font-weight: 700;
        line-height: 1.3;
    }
    div.stButton > button:first-child:hover {
        color: #1E88E5;
        border: none;
        background-color: transparent;
    }
    div.stButton > button:first-child:focus {
        box-shadow: none !important;
        color: #1E88E5;
    }

    /* KPI Card styling */
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    .kpi-value {
        font-size: 2.2rem;
        font-weight: bold;
        color: #1E88E5;
    }
    .kpi-label {
        font-size: 1rem;
        color: #555555;
        margin-top: -10px;
    }
    
    /* Tab titles */
    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        font-size: 1.2rem;
        font-weight: 700;
        padding-top: 10px;
        padding-bottom: 10px;
    }

    /* Multiselect tiles */
    .stMultiSelect [data-baseweb="tag"] {
        background-color: #1E88E5;
        color: white;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data
def load_data():
    try:
        df_enrollment = pd.read_csv('data/enrollment.csv')
        df_gender = pd.read_csv('data/gender.csv')
        df_race = pd.read_csv('data/race.csv')
        df_veteran = pd.read_csv('data/veteran_status.csv')
        df_international = pd.read_csv('data/international_status.csv')
        return df_enrollment, df_gender, df_race, df_veteran, df_international
    except FileNotFoundError:
        st.error("One or more required CSV files were not found. Please ensure they are in the 'data' sub-directory.")
        return None, None, None, None, None

df_enrollment, df_gender, df_race, df_veteran, df_international = load_data()

if df_enrollment is None:
    st.stop()

# --- Sidebar ---
with st.sidebar:
    st.header("🔍 Enrollment Trends")

    school_list = df_enrollment['School'].unique()
    try:
        default_index = school_list.tolist().index('Institutional')
    except ValueError:
        default_index = 0
    selected_school = st.radio(
        'Select a School:',
        school_list,
        key='school_selector',
        index=default_index
    )

    st.write("---")

    # KPI Section
    st.header("📈 Key Metrics")
    latest_year = df_enrollment['Academic Year'].max()
    st.markdown(f"**For {latest_year} academic year**")

    enrollment_latest = df_enrollment[(df_enrollment['School'] == selected_school) & (df_enrollment['Academic Year'] == latest_year)]
    gender_latest = df_gender[(df_gender['School'] == selected_school) & (df_gender['Academic Year'] == latest_year)]
    veteran_latest = df_veteran[(df_veteran['School'] == selected_school) & (df_veteran['Academic Year'] == latest_year)]
    international_latest = df_international[(df_international['School'] == selected_school) & (df_international['Academic Year'] == latest_year)]

    total_enrollment = enrollment_latest['Annual Enrollment'].sum()
    avg_female_pct = gender_latest['Female(%)'].mean() if not gender_latest.empty else 0
    avg_veteran_pct = veteran_latest['Veteran(%)'].mean() if not veteran_latest.empty else 0
    avg_international_pct = international_latest['International(%)'].mean() if not international_latest.empty else 0

    st.markdown(f'<div class="kpi-card"><div class="kpi-value">{total_enrollment:,}</div><div class="kpi-label">Total Students</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kpi-card"><div class="kpi-value">{avg_female_pct:.1f}%</div><div class="kpi-label">Female</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kpi-card"><div class="kpi-value">{avg_veteran_pct:.1f}%</div><div class="kpi-label">Veterans</div></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="kpi-card"><div class="kpi-value">{avg_international_pct:.1f}%</div><div class="kpi-label">International</div></div>', unsafe_allow_html=True)

# Main title as styled Markdown
st.markdown(f"""
<div style="font-size: 2.5rem; font-weight: 700; line-height: 1.3; color: #0c0c0d; padding-bottom: 0.5rem;">
    📊 {selected_school} Enrollment Analytics
</div>
""", unsafe_allow_html=True)

# Optional: Reset button below the title
if st.button("🔄 Reset Dashboard"):
    st.session_state.clear()
    st.rerun()


st.write("---")

# --- Tabs ---
tab_names = ["📈 Enrollment", "♀️♂️ Gender", "🧑‍🤝‍🧑 Race", "🎖️ Veteran", "🌍 Residency"]
tab1, tab2, tab3, tab4, tab5 = st.tabs(tab_names)

# --- Enrollment Tab ---
with tab1:
    schools_with_no_program_filter = ['Institutional', 'Law', 'Accounting', 'Taxation']
    selected_program = None

    if selected_school not in schools_with_no_program_filter:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown("### Headcount Trend: School vs. Program")

        with col2:
            all_school_names = df_enrollment['School'].unique().tolist()
            programs_to_hide = ["Ageno School of Business", "School of Undergraduate Studies"]
            programs_for_school = df_enrollment[df_enrollment['School'] == selected_school]['Program'].unique()
            program_list = [p for p in programs_for_school if p.strip() not in [s.strip() for s in all_school_names] and p.strip() not in programs_to_hide]
            
            if program_list:
                program_list.insert(0, "Compare a Program...")
                selected_program = st.selectbox('Optional Comparison', program_list, key='program_selector', index=0)
                if selected_program == "Compare a Program...":
                    selected_program = None
    else:
        st.markdown("### Headcount Trend")

    school_enrollment_data = df_enrollment[df_enrollment['School'] == selected_school].groupby('Academic Year')['Annual Enrollment'].sum().reset_index()

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=school_enrollment_data['Academic Year'], y=school_enrollment_data['Annual Enrollment'],
        mode='lines+markers+text', name=f'{selected_school} (Total)',
        text=school_enrollment_data['Annual Enrollment'], textposition='top center', texttemplate='%{text:,}',
        line=dict(width=4, color='#1E88E5')
    ))

    if selected_program:
        program_enrollment_data = df_enrollment[(df_enrollment['School'] == selected_school) & (df_enrollment['Program'] == selected_program)]
        fig.add_trace(go.Scatter(
            x=program_enrollment_data['Academic Year'], y=program_enrollment_data['Annual Enrollment'],
            mode='lines+markers+text', name=selected_program,
            text=program_enrollment_data['Annual Enrollment'], textposition='top center', texttemplate='%{text:,}',
            line=dict(dash='dot', color='#43A047')
        ))

    fig.update_layout(
        title=f'Enrollment Trend for {selected_school}' + (f' vs. {selected_program}' if selected_program else ''),
        yaxis_title='Annual Enrollment', xaxis_title='Academic Year', legend_title='Legend'
    )
    st.plotly_chart(fig, use_container_width=True)

# --- Demographic Chart Generator ---
def create_demographic_chart(df, category_cols, category_name, title):
    school_data = df[df['School'] == selected_school].groupby('Academic Year').mean(numeric_only=True).reset_index()
    school_long = school_data.melt(id_vars='Academic Year', value_vars=category_cols, var_name=category_name, value_name='Percentage')
    fig = px.line(school_long, x='Academic Year', y='Percentage', color=category_name, title=title, markers=True, text='Percentage')
    fig.update_traces(textposition='top center', texttemplate='%{text:.1f}%')
    fig.update_layout(yaxis_title='Percentage of Enrollment', yaxis_ticksuffix='%')
    return fig

# --- Gender Tab ---
with tab2:
    st.markdown(f"### Gender Distribution Trend")
    st.plotly_chart(create_demographic_chart(df_gender, ['Female(%)', 'Male(%)'], 'Gender', f'Gender Distribution Trend for {selected_school}'), use_container_width=True)

# --- Race Tab ---
with tab3:
    # Create a two-column layout: 3/4 for the chart, 1/4 for the filter
    chart_col, filter_col = st.columns([3, 1])

    with filter_col:
        # The multiselect widget is now in the right-side column
        st.markdown("##### Filter by Race")
        all_race_cols = ['American/Alaska Native(%)', 'Asian(%)', 'Black or African American(%)', 'Hispanic(%)', 'Native Hawaiian or Other Pacific Islander(%)', 'Two or more races(%)','White(%)', 'Unknown(%)']
        default_race_cols = ['Asian(%)', 'White(%)', 'Black or African American(%)', 'Hispanic(%)']
        selected_races = st.multiselect(
            'Select races:', 
            options=all_race_cols, 
            default=default_race_cols, 
            key='race_selector'
        )

    with chart_col:
        # The title and chart are now in the left-side column
        st.markdown(f"### Race/Ethnicity Distribution Trend")
        if selected_races:
            st.plotly_chart(
                create_demographic_chart(
                    df_race, 
                    selected_races, 
                    'Race', 
                    f'Race/Ethnicity Distribution for {selected_school}'
                ), 
                use_container_width=True
            )
        else:
            st.warning("Please select at least one race to display the chart.")
            
# --- Veteran Tab ---
with tab4:
    st.markdown(f"### Veteran Status Trend")
    st.plotly_chart(create_demographic_chart(df_veteran, ['Veteran(%)', 'Non-veteran(%)'], 'Veteran Status', f'Veteran Status Distribution for {selected_school}'), use_container_width=True)

# --- Residency Tab ---
with tab5:
    st.markdown(f"### Residency Status Trend")
    st.plotly_chart(create_demographic_chart(df_international, ['International(%)', 'Domestic(%)'], 'Residency', f'Residency Status Distribution for {selected_school}'), use_container_width=True)


# In[ ]:




