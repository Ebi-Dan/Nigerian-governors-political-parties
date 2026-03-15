import streamlit as st
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import requests
import json
from io import BytesIO
import plotly.express as px

# ============================================================
# PAGE CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Nigeria Governors Party Map",
    page_icon="🇳🇬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .update-info {
        background-color: #800080;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================
# DATA (Last Updated: March 11, 2026)
# ============================================================
DATA_DATE = "March 11, 2026"

@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_governors_data():
    """Load and cache the governors data"""
    governors_data = {
        'State': [
            'Abia', 'Adamawa', 'Akwa Ibom', 'Anambra', 'Bauchi', 'Bayelsa', 
            'Benue', 'Borno', 'Cross River', 'Delta', 'Ebonyi', 'Edo', 
            'Ekiti', 'Enugu', 'Gombe', 'Imo', 'Jigawa', 'Kaduna', 
            'Kano', 'Katsina', 'Kebbi', 'Kogi', 'Kwara', 'Lagos', 
            'Nasarawa', 'Niger', 'Ogun', 'Ondo', 'Osun', 'Oyo', 
            'Plateau', 'Rivers', 'Sokoto', 'Taraba', 'Yobe', 'Zamfara'
        ],
        'Governor': [
            'Alex Otti', 'Ahmadu Fintiri', 'Umo Eno', 'Charles Soludo', 'Bala Mohammed', 'Douye Diri',
            'Hyacinth Alia', 'Babagana Zulum', 'Bassey Otu', 'Sheriff Oborevwori', 'Francis Nwifuru', 'Monday Okpebholo',
            'Biodun Oyebanji', 'Peter Mbah', 'Muhammad Yahaya', 'Hope Uzodimma', 'Umar Namadi', 'Uba Sani',
            'Abba Yusuf', 'Dikko Radda', 'Nasir Idris', 'Usman Ododo', 'Abdulrahman Abdulrazaq', 'Babajide Sanwo-Olu',
            'Abdullahi Sule', 'Mohammed Bago', 'Dapo Abiodun', 'Lucky Aiyedatiwa', 'Ademola Adeleke', 'Seyi Makinde',
            'Caleb Mutfwang', 'Siminalayi Fubara', 'Ahmad Aliyu', 'Agbu Kefas', 'Mai Mala Buni', 'Dauda Lawal'
        ],
        'Party': [
            'LP', 'APC', 'APC', 'APGA', 'PDP', 'APC',
            'APC', 'APC', 'APC', 'APC', 'APC', 'APC',
            'APC', 'APC', 'APC', 'APC', 'APC', 'APC',
            'APC', 'APC', 'APC', 'APC', 'APC', 'APC',
            'APC', 'APC', 'APC', 'APC', 'Accord', 'PDP',
            'APC', 'APC', 'APC', 'APC', 'APC', 'APC'
        ],
        'Zone': [
            'South-East', 'North-East', 'South-South', 'South-East', 'North-East', 'South-South',
            'North-Central', 'North-East', 'South-South', 'South-South', 'South-East', 'South-South',
            'South-West', 'South-East', 'North-East', 'South-East', 'North-West', 'North-West',
            'North-West', 'North-West', 'North-West', 'North-Central', 'North-Central', 'South-West',
            'North-Central', 'North-Central', 'South-West', 'South-West', 'South-West', 'South-West',
            'North-Central', 'South-South', 'North-West', 'North-East', 'North-East', 'North-West'
        ]
    }
    return pd.DataFrame(governors_data)

@st.cache_resource  # Cache the map data
def load_nigeria_map():
    """Download and cache Nigeria map"""
    try:
        # Try geoBoundaries API
        api_url = "https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM1/"
        response = requests.get(api_url, timeout=30)
        api_data = response.json()
        geojson_url = api_data['gjDownloadURL']
        
        geo_response = requests.get(geojson_url, timeout=30)
        with open('nigeria_states.geojson', 'wb') as f:
            f.write(geo_response.content)
        
        nigeria = gpd.read_file('nigeria_states.geojson')
        return nigeria
    except Exception as e:
        st.error(f"Could not load map: {e}")
        return None

# ============================================================
# PARTY COLORS
# ============================================================
PARTY_COLORS = {
    'APC': '#64C5EB',      # Light Blue
    'PDP': '#FF0000',      # Red
    'LP': '#008000',       # Green
    'APGA': '#800080',     # Purple
    'NNPP': '#006400',     # Dark Green
    'Accord': '#FFA500',   # Orange
    'Unknown': '#808080'   # Gray
}

PARTY_FULL_NAMES = {
    'APC': 'All Progressives Congress',
    'PDP': "People's Democratic Party",
    'LP': 'Labour Party',
    'APGA': 'All Progressives Grand Alliance',
    'NNPP': "New Nigeria People's Party",
    'Accord': 'Accord Party'
}

# ============================================================
# MAIN APP
# ============================================================

def main():
    # Header
    st.markdown('<h1 class="main-header">Nigerian Governors Political Party Map</h1>', unsafe_allow_html=True)
    st.markdown(f'<p class="sub-header">Interactive visualization of current state governors by political party<br>Data as of: <b>{DATA_DATE}</b></p>', unsafe_allow_html=True)
    
    # Load data
    df = load_governors_data()
    nigeria = load_nigeria_map()
    
    # Sidebar controls
    st.sidebar.header("🔍 Filter Options")
    
    selected_zone = st.sidebar.multiselect(
        "Select Geo-Political Zone",
        options=df['Zone'].unique(),
        default=df['Zone'].unique()
    )
    
    selected_party = st.sidebar.multiselect(
        "Select Political Party",
        options=df['Party'].unique(),
        default=df['Party'].unique()
    )
    
    # Filter data
    filtered_df = df[
        (df['Zone'].isin(selected_zone)) & 
        (df['Party'].isin(selected_party))
    ]
    
    # Metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total States", len(filtered_df))
    with col2:
        apc_count = len(filtered_df[filtered_df['Party'] == 'APC'])
        st.metric("APC", apc_count, f"{apc_count/36*100:.1f}%")
    with col3:
        pdp_count = len(filtered_df[filtered_df['Party'] == 'PDP'])
        st.metric("PDP", pdp_count, f"{pdp_count/36*100:.1f}%")
    with col4:
        other_count = len(filtered_df[~filtered_df['Party'].isin(['APC', 'PDP'])])
        st.metric("Others", other_count, f"{other_count/36*100:.1f}%")
    with col5:
        st.metric("Last Updated", DATA_DATE)
    
    # Update warning
    st.markdown(f"""
    <div class="update-info">
        <b>⚠️ Data Freshness:</b> This map shows party affiliations as of <b>{DATA_DATE}</b>. 
        Nigerian governors frequently change parties. Check 
        <a href="https://en.wikipedia.org/wiki/List_of_current_state_governors_in_Nigeria" target="_blank">Wikipedia</a> 
        for latest updates.
    </div>
    """, unsafe_allow_html=True)
    
    # Create tabs
    tab1, tab2, tab3 = st.tabs(["🗺️ Map View", "📊 Statistics", "📋 Data Table"])
    
    with tab1:
        if nigeria is not None:
            # Prepare map data
            state_col = None
            for col in ['shapeName', 'ADM1_EN', 'name', 'NAME_1']:
                if col in nigeria.columns:
                    state_col = col
                    break
            
            if state_col:
                nigeria['State_Clean'] = nigeria[state_col]
                nigeria_merged = nigeria.merge(
                    filtered_df, 
                    left_on='State_Clean', 
                    right_on='State', 
                    how='left'
                )
                
                # Create map
                fig, ax = plt.subplots(figsize=(14, 12))
                
                # Plot all states in light gray first
                nigeria.plot(ax=ax, color='#f0f0f0', edgecolor='black', linewidth=0.5)
                
                # Plot filtered states with party colors
                for party in filtered_df['Party'].unique():
                    party_states = nigeria_merged[nigeria_merged['Party'] == party]
                    if not party_states.empty:
                        party_states.plot(
                            ax=ax, 
                            color=PARTY_COLORS.get(party, '#808080'),
                            edgecolor='black',
                            linewidth=0.8,
                            alpha=0.9,
                            label=party
                        )
                
                # Add legend
                legend_patches = [
                    mpatches.Patch(color=PARTY_COLORS[p], label=f"{p} ({PARTY_FULL_NAMES.get(p, p)})")
                    for p in filtered_df['Party'].unique() if p in PARTY_COLORS
                ]
                ax.legend(handles=legend_patches, loc='lower left', title='Political Parties')
                
                ax.set_title(f'Nigerian Governors by Party - {DATA_DATE}', fontsize=16, pad=20)
                ax.set_axis_off()
                
                st.pyplot(fig)
                
                # Download button for map
                buf = BytesIO()
                fig.savefig(buf, format="png", dpi=300, bbox_inches='tight')
                buf.seek(0)
                st.download_button(
                    label="📥 Download Map (PNG)",
                    data=buf,
                    file_name=f"nigeria_governors_map_{DATA_DATE.replace(' ', '_')}.png",
                    mime="image/png"
                )
        else:
            st.error("Could not load map data. Please refresh.")
    
    with tab2:
        # Party distribution chart
        party_counts = filtered_df['Party'].value_counts().reset_index()
        party_counts.columns = ['Party', 'Count']
        
        fig2 = px.bar(
            party_counts, 
            x='Party', 
            y='Count',
            color='Party',
            color_discrete_map=PARTY_COLORS,
            title=f'Party Distribution ({DATA_DATE})',
            text='Count'
        )
        fig2.update_layout(showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)
        
        # Zone breakdown
        zone_party = filtered_df.groupby(['Zone', 'Party']).size().unstack(fill_value=0)
        st.subheader("Breakdown by Geo-Political Zone")
        st.bar_chart(zone_party, color=[PARTY_COLORS.get(p, '#808080') for p in zone_party.columns])
    
    with tab3:
        # Display data table
        st.subheader("Complete List of Governors")
        display_df = filtered_df.sort_values(['Zone', 'State']).reset_index(drop=True)
        display_df.index = display_df.index + 1
        
        # Add color indicator
        display_df['Party Color'] = display_df['Party'].map(lambda x: f"🔵 {x}" if x == 'APC' else f"🔴 {x}" if x == 'PDP' else f"🟢 {x}" if x == 'LP' else f"🟣 {x}" if x == 'APGA' else f"🟠 {x}")
        
        st.dataframe(
            display_df[['State', 'Governor', 'Party Color', 'Zone']],
            use_container_width=True,
            hide_index=False
        )
        
        # CSV download
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Data (CSV)",
            data=csv,
            file_name=f"nigeria_governors_{DATA_DATE.replace(' ', '_')}.csv",
            mime="text/csv"
        )

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.9rem;">
        <p>Built with Streamlit | Data sources: Wikipedia, INEC Nigeria, geoBoundaries</p>
       
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()