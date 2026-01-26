"""
Executive HUD - Phase 3: THE HUD
Streamlit-based Command Center with Dubai Gold & Black Aesthetics
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import pydeck as pdk
from datetime import datetime
from typing import Optional

from sovereign_neural_fabric.core.config import settings
from sovereign_neural_fabric.core.constants import (
    DUBAI_GOLD,
    DUBAI_BLACK,
    DUBAI_ACCENT_BLUE,
    DUBAI_WHITE,
    DUBAI_LANDMARKS
)
from sovereign_neural_fabric.core.logging import get_logger, audit_log
from sovereign_neural_fabric.orchestration.board_of_directors import BoardOfDirectors
from sovereign_neural_fabric.ui.kill_switch import SovereignKillSwitch

logger = get_logger(__name__)


class ExecutiveHUD:
    """
    Executive Heads-Up Display (HUD) for Dubai Royal Holding
    
    Features:
    - Gold & Black Dubai aesthetics
    - 3D Real Estate Map (Deck.gl)
    - Legal Compliance Dashboard
    - Sovereign Kill Switch
    - Real-time AI decision monitoring
    """
    
    def __init__(self):
        self.board = BoardOfDirectors()
        self.kill_switch = SovereignKillSwitch()
        
        # Configure Streamlit page
        st.set_page_config(
            page_title="Sovereign Neural Fabric | Dubai Command Center",
            page_icon="👑",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Apply custom Dubai theme
        self._apply_dubai_theme()
        
        logger.info("Executive HUD initialized")
    
    def _apply_dubai_theme(self):
        """Apply Gold & Black Dubai aesthetic theme"""
        st.markdown(f"""
        <style>
        /* Dubai Royal Theme */
        :root {{
            --dubai-gold: {DUBAI_GOLD};
            --dubai-black: {DUBAI_BLACK};
            --dubai-blue: {DUBAI_ACCENT_BLUE};
            --dubai-white: {DUBAI_WHITE};
        }}
        
        /* Main background */
        .stApp {{
            background: linear-gradient(135deg, {DUBAI_BLACK} 0%, #1a1a1a 100%);
        }}
        
        /* Headers */
        h1, h2, h3 {{
            color: {DUBAI_GOLD} !important;
            font-family: 'Montserrat', sans-serif;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 2px;
        }}
        
        /* Cards and containers */
        .stMarkdown, .stMetric {{
            background: rgba(26, 26, 26, 0.8);
            border: 2px solid {DUBAI_GOLD};
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 0 20px rgba(212, 175, 55, 0.3);
        }}
        
        /* Metrics */
        .stMetric .metric-value {{
            color: {DUBAI_GOLD} !important;
            font-size: 2.5rem !important;
        }}
        
        /* Buttons */
        .stButton button {{
            background: linear-gradient(135deg, {DUBAI_GOLD} 0%, #b8960f 100%);
            color: {DUBAI_BLACK};
            font-weight: bold;
            border: none;
            border-radius: 5px;
            padding: 10px 30px;
            text-transform: uppercase;
            letter-spacing: 1px;
            transition: all 0.3s;
        }}
        
        .stButton button:hover {{
            box-shadow: 0 0 30px {DUBAI_GOLD};
            transform: scale(1.05);
        }}
        
        /* Sidebar */
        .css-1d391kg {{
            background: {DUBAI_BLACK};
            border-right: 2px solid {DUBAI_GOLD};
        }}
        
        /* Text */
        p, label, .stMarkdown {{
            color: {DUBAI_WHITE} !important;
        }}
        
        /* Success/Error alerts */
        .stAlert {{
            border: 2px solid {DUBAI_GOLD};
            background: rgba(212, 175, 55, 0.1);
        }}
        </style>
        """, unsafe_allow_html=True)
    
    def render_header(self):
        """Render command center header"""
        col1, col2, col3 = st.columns([2, 3, 2])
        
        with col1:
            st.markdown("### 👑 DUBAI ROYAL HOLDING")
        
        with col2:
            st.markdown("<h1 style='text-align: center;'>⚡ SOVEREIGN NEURAL FABRIC ⚡</h1>", 
                       unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"### 🕐 {datetime.now().strftime('%H:%M:%S')}")
        
        st.markdown("---")
    
    def render_metrics_dashboard(self):
        """Render key performance metrics"""
        st.markdown("## 📊 COMMAND DASHBOARD")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Legal Queries Today",
                value="247",
                delta="+12%"
            )
        
        with col2:
            st.metric(
                label="Compliance Rate",
                value="97.8%",
                delta="+2.1%"
            )
        
        with col3:
            st.metric(
                label="Confidence Score",
                value="0.96",
                delta="+0.03"
            )
        
        with col4:
            st.metric(
                label="Human Reviews",
                value="12",
                delta="-5"
            )
    
    def render_dubai_map(self):
        """Render 3D Dubai Real Estate Map using Deck.gl"""
        st.markdown("## 🏙️ DUBAI REAL ESTATE COMMAND MAP")
        
        # Prepare landmark data
        landmarks_data = []
        for name, coords in DUBAI_LANDMARKS.items():
            landmarks_data.append({
                "name": name.replace("_", " ").title(),
                "lat": coords["lat"],
                "lon": coords["lon"],
                "value": 1000000 + (hash(name) % 9000000),  # Mock property value
                "elevation": 100 + (hash(name) % 500)
            })
        
        df = pd.DataFrame(landmarks_data)
        
        # Create 3D map layer
        layer = pdk.Layer(
            "ColumnLayer",
            data=df,
            get_position=["lon", "lat"],
            get_elevation="elevation",
            elevation_scale=50,
            radius=200,
            get_fill_color=[212, 175, 55, 180],  # Dubai Gold
            pickable=True,
            auto_highlight=True,
        )
        
        # Set view
        view_state = pdk.ViewState(
            latitude=25.2048,
            longitude=55.2708,
            zoom=11,
            pitch=50,
            bearing=0
        )
        
        # Create deck
        deck = pdk.Deck(
            layers=[layer],
            initial_view_state=view_state,
            tooltip={"text": "{name}\nValue: ${value}M"},
            map_style="mapbox://styles/mapbox/dark-v10"
        )
        
        st.pydeck_chart(deck)
    
    def render_legal_query_interface(self):
        """Render legal compliance query interface"""
        st.markdown("## ⚖️ LEGAL COMPLIANCE ANALYZER")
        
        with st.form("legal_query_form"):
            query = st.text_area(
                "Enter Legal Compliance Question:",
                placeholder="e.g., Does Contract X violate 2026 AI Decree Article 4?",
                height=100
            )
            
            col1, col2 = st.columns(2)
            with col1:
                contract_id = st.text_input("Contract ID (optional)", "")
            with col2:
                laws = st.multiselect(
                    "Relevant Laws",
                    ["uae-2026-ai-decree-47", "UAE Federal Law No. 2 of 2015", "Dubai Law No. 5 of 2020"]
                )
            
            submitted = st.form_submit_button("🔍 ANALYZE COMPLIANCE")
            
            if submitted and query:
                self._execute_compliance_query(query, contract_id, laws)
    
    def _execute_compliance_query(
        self,
        query: str,
        contract_id: Optional[str],
        relevant_laws: list
    ):
        """Execute compliance query through Board of Directors"""
        with st.spinner("⚡ Analyzing legal compliance..."):
            try:
                # Build context
                context = {
                    "relevant_laws": relevant_laws
                }
                if contract_id:
                    context["contract_id"] = contract_id
                
                # Execute query (using asyncio.run for async function)
                import asyncio
                result = asyncio.run(self.board.execute_query(query, context))
                
                # Display results
                self._display_compliance_result(result)
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {str(e)}")
                logger.error(f"Query execution failed: {e}")
    
    def _display_compliance_result(self, result):
        """Display compliance analysis result"""
        st.markdown("### 📋 ANALYSIS RESULT")
        
        # Status with color coding
        status_color = {
            "compliant": "🟢",
            "non_compliant": "🔴",
            "requires_review": "🟡"
        }
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"**Status:** {status_color.get(result.status.value, '⚪')} **{result.status.value.upper()}**")
            st.markdown(f"**Confidence:** {result.confidence_score:.1%}")
            st.markdown(f"**Confidence Level:** {result.confidence_level.value.upper()}")
        
        with col2:
            st.markdown(f"**Human Review Required:** {'✅ YES' if result.requires_human_review else '❌ NO'}")
            st.markdown(f"**Analysis Time:** {result.analyzed_at.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Reasoning
        st.markdown("**Legal Reasoning:**")
        st.info(result.reasoning)
        
        # Evidence
        if result.evidence:
            st.markdown("**Evidence Sources:**")
            for i, evidence in enumerate(result.evidence, 1):
                st.markdown(f"{i}. {evidence}")
        
        # Cypher Query (for audit trail)
        if result.cypher_query:
            with st.expander("🔍 View Audit Trail (Cypher Query)"):
                st.code(result.cypher_query, language="cypher")
        
        # Escalation warning
        if result.requires_human_review:
            st.warning("⚠️ **HUMAN ESCALATION REQUIRED** - Confidence below threshold")
    
    def render_kill_switch(self):
        """Render sovereign kill switch controls"""
        st.sidebar.markdown("---")
        st.sidebar.markdown("## 🚨 SOVEREIGN KILL SWITCH")
        
        status = self.kill_switch.get_status()
        
        if status.is_active:
            st.sidebar.error("🔴 **SYSTEM LOCKED**")
            st.sidebar.markdown(f"Activated: {status.activated_at}")
            st.sidebar.markdown(f"By: {status.activated_by}")
            st.sidebar.markdown(f"Reason: {status.reason}")
            
            # Deactivation
            password = st.sidebar.text_input("Admin Password", type="password")
            if st.sidebar.button("🔓 DEACTIVATE"):
                if self.kill_switch.deactivate(password):
                    st.sidebar.success("✅ System reactivated")
                    st.rerun()
                else:
                    st.sidebar.error("❌ Invalid password")
        else:
            st.sidebar.success("🟢 **SYSTEM ACTIVE**")
            
            # Activation
            if st.sidebar.button("🚨 ACTIVATE KILL SWITCH"):
                password = st.sidebar.text_input("Confirm Admin Password", type="password", key="activate_pwd")
                reason = st.sidebar.text_input("Reason for activation")
                if password and reason:
                    if self.kill_switch.activate(password, reason, "Admin"):
                        st.sidebar.error("🔴 Kill switch activated!")
                        st.rerun()
    
    def run(self):
        """Run the Executive HUD application"""
        try:
            # Check kill switch
            if self.kill_switch.is_active():
                st.error("🚨 **SOVEREIGN KILL SWITCH ACTIVATED** 🚨")
                st.markdown("### System is currently locked.")
                st.stop()
            
            # Render header
            self.render_header()
            
            # Sidebar
            with st.sidebar:
                st.markdown("## 🎛️ CONTROL PANEL")
                st.markdown(f"**Environment:** {settings.app_env.upper()}")
                st.markdown(f"**Region:** Azure UAE North")
                st.markdown(f"**Database:** {settings.neo4j_database}")
                
                self.render_kill_switch()
            
            # Main content
            self.render_metrics_dashboard()
            st.markdown("---")
            
            # Create tabs
            tab1, tab2, tab3 = st.tabs(["🗺️ DUBAI MAP", "⚖️ LEGAL ANALYZER", "📊 ANALYTICS"])
            
            with tab1:
                self.render_dubai_map()
            
            with tab2:
                self.render_legal_query_interface()
            
            with tab3:
                st.markdown("### 📈 System Analytics")
                st.info("Analytics dashboard - Coming soon")
            
        except Exception as e:
            logger.error(f"HUD error: {e}")
            st.error(f"System error: {str(e)}")


# Main entry point
def main():
    """Main entry point for Streamlit app"""
    hud = ExecutiveHUD()
    hud.run()


if __name__ == "__main__":
    main()
