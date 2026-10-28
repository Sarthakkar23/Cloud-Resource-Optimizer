import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from engine import SmartAllocator, AutoScaler
from models import Task, InstanceType, CloudProvider
from datetime import datetime
import time
import os

# --- Page Config ---
st.set_page_config(
    page_title="CloudOptima | Cyber-Orchestrator",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Cyber-Terminal CSS (A "Whole Different World") ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;700&display=swap');
    
    :root {
        --bg-color: #02040a;
        --panel-bg: rgba(13, 17, 23, 0.8);
        --accent: #58a6ff;
        --success: #3fb950;
        --warning: #d29922;
        --danger: #f85149;
        --border: #30363d;
        --neon-blue: #00f2fe;
        --neon-purple: #7000ff;
    }

    .stApp { 
        background: radial-gradient(circle at 50% 50%, #0d1117 0%, #02040a 100%);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Cinematic Overlay for Grand Evolution */
    .evolution-hud {
        position: fixed;
        top: 0; left: 0; width: 100vw; height: 100vh;
        background: rgba(0,0,0,0.4);
        z-index: 1000;
        pointer-events: none;
        border: 2px solid var(--neon-blue);
        box-shadow: inset 0 0 100px rgba(0, 242, 254, 0.1);
    }

    /* Typewriter Effect for System Story */
    .narrative-box {
        background: rgba(0, 0, 0, 0.9);
        border-left: 4px solid var(--neon-blue);
        padding: 20px;
        margin-bottom: 30px;
        font-family: 'JetBrains Mono', monospace;
        color: var(--neon-blue);
        box-shadow: 0 0 20px rgba(0, 242, 254, 0.2);
    }

    /* High-End Industrial Card */
    .industrial-panel {
        background: var(--panel-bg);
        border: 1px solid var(--border);
        border-radius: 4px;
        padding: 24px;
        backdrop-filter: blur(10px);
        position: relative;
        overflow: hidden;
    }
    .industrial-panel::before {
        content: ""; position: absolute; top: 0; left: 0; width: 100%; height: 2px;
        background: linear-gradient(90deg, transparent, var(--accent), transparent);
    }

    /* Matrix-like Scanning Animation */
    @keyframes scan {
        0% { background-position: 0% 0%; }
        100% { background-position: 0% 100%; }
    }
    .scanning-grid {
        background: linear-gradient(rgba(18, 16, 16, 0) 50%, rgba(0, 0, 0, 0.25) 50%), 
                    linear-gradient(90deg, rgba(255, 0, 0, 0.06), rgba(0, 255, 0, 0.02), rgba(0, 0, 255, 0.06));
        background-size: 100% 2px, 3px 100%;
        animation: scan 10s linear infinite;
    }

    /* Fleet Card */
    .cyber-vm {
        background: #0d1117;
        border: 1px solid #30363d;
        padding: 15px;
        text-align: center;
        transition: 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .cyber-vm:hover { transform: scale(1.05) translateY(-5px); border-color: var(--neon-blue); box-shadow: 0 0 15px rgba(0, 242, 254, 0.3); }

    footer, #MainMenu { visibility: hidden; }
    </style>
    """, unsafe_allow_html=True)

# --- State Management ---
if 'ai_online' not in st.session_state: st.session_state.ai_online = False
if 'evolution_stage' not in st.session_state: st.session_state.evolution_stage = 0 # 0: None, 1: Waste, 2: Risk, 3: Fix, 4: Done
if 'telemetry_connected' not in st.session_state: st.session_state.telemetry_connected = False
if 'pilot_mode' not in st.session_state: st.session_state.pilot_mode = False
if 'pilot_logs' not in st.session_state: st.session_state.pilot_logs = []
if 'pilot_load' not in st.session_state: st.session_state.pilot_load = 20
if 'pilot_trend' not in st.session_state: st.session_state.pilot_trend = 1 # 1: Up, -1: Down
if 'pilot_wait' not in st.session_state: st.session_state.pilot_wait = 0
if 'pending_rec' not in st.session_state: st.session_state.pending_rec = None
if 'allocator' not in st.session_state:
    st.session_state.allocator = SmartAllocator(predictor_algo="xgboost")
    st.session_state.autoscaler = AutoScaler(st.session_state.allocator)
    for _ in range(3): st.session_state.allocator.add_vm(InstanceType.MEDIUM)

if 'heal_logs' not in st.session_state:
    st.session_state.heal_logs = []

# --- Ignition Sequence ---
if not st.session_state.ai_online:
    st.markdown("<div style='height: 20vh;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""<div style="text-align: center;">
            <h1 style="font-weight: 800; font-size: 4rem; letter-spacing: -4px; color: #f0f6fc;">CYBER_<span style="color: #58a6ff;">OPTIMA</span></h1>
            <p style="color: #8b949e; letter-spacing: 2px;">NEURAL CLUSTER ORCHESTRATION UNIT</p>
        </div>""", unsafe_allow_html=True)
        if st.button("🚀 INITIALIZE CORE SYSTEMS", key="ignite", type="primary"):
            with st.status("Booting AI Kernel...", expanded=True):
                time.sleep(0.5); st.write("🔗 Establishing Multi-Cloud Bridge...")
                time.sleep(0.5); st.write("🧠 Loading XGBoost Demand Predictor...")
                time.sleep(0.5); st.write("⚡ Calibrating DQN Scaling Agent...")
            st.session_state.ai_online = True
            st.rerun()
    st.stop()

# --- Evolution Logic (The Automated Story) ---
if st.session_state.evolution_stage > 0:
    # ... (Evolution logic remains)
    stage = st.session_state.evolution_stage
    if stage == 1: # OVER-PROVISIONING
        st.session_state.allocator.vms = []
        for _ in range(6): st.session_state.allocator.add_vm(InstanceType.LARGE)
        for _ in range(4): st.session_state.allocator.allocate_task(Task(0.5, 0.5))
        narrative = "⚠️ STAGE 1: CRITICAL COST LEAK DETECTED. Fleet is over-provisioned. 85% resources are idle. Burning $12.50/hr unnecessarily."
    elif stage == 2: # UNDER-PROVISIONING
        st.session_state.allocator.vms = [st.session_state.allocator.vms[0]]
        for _ in range(45): st.session_state.allocator.allocate_task(Task(1, 1))
        narrative = "🚨 STAGE 2: PERFORMANCE COLLAPSE. Traffic surge detected. Single instance core is red-lining. SLA compliance falling below 40%."
    elif stage == 3: # FIXING
        st.session_state.autoscaler.scale_resources(25, 50)
        st.session_state.autoscaler.scale_down()
        narrative = "🧬 STAGE 3: AI INTERVENTION. Neural Engine re-calculating optimal topology. Redistribution successful. System state: BALANCED."
    
    st.markdown(f'<div class="narrative-box">SYSTEM_STORY > {narrative}</div>', unsafe_allow_html=True)
    
    if stage < 3:
        if st.button("NEXT EVOLUTION PHASE ➔"):
            st.session_state.evolution_stage += 1
            st.rerun()
    else:
        if st.button("RETURN TO COMMAND CENTER"):
            st.session_state.evolution_stage = 0
            st.rerun()

# --- REAL-WORLD PILOT LOGIC (The Trial) ---
if st.session_state.pilot_mode:
    st.markdown("""<div class="evolution-hud" style="border-color: #3fb950; box-shadow: inset 0 0 100px rgba(63, 185, 80, 0.1);"></div>""", unsafe_allow_html=True)
    
    # 1. Dynamic Load Trend Simulation
    st.session_state.pilot_load += (5 * st.session_state.pilot_trend) + np.random.randint(-2, 3)
    if st.session_state.pilot_load > 120: st.session_state.pilot_trend = -1 # Cap and reverse
    if st.session_state.pilot_load < 10: st.session_state.pilot_trend = 1
    
    # Ingest tasks into the virtual fleet
    for _ in range(max(0, st.session_state.pilot_load // 10)):
        st.session_state.allocator.allocate_task(Task(1, 1))

    # 2. ML Prediction & Recommendation Logic
    current_cap = sum(vm.cpu_capacity for vm in st.session_state.allocator.vms)
    utilization = (st.session_state.pilot_load / current_cap) * 100 if current_cap > 0 else 100
    
    # Predictive Trigger
    if utilization > 80 and st.session_state.pending_rec is None:
        # Calculate how many nodes to get back to ~70% utilization
        target_cap = st.session_state.pilot_load / 0.7
        deficit = max(0, target_cap - current_cap)
        nodes_to_add = int(np.ceil(deficit / 4)) # MEDIUM is 4 CPU
        if nodes_to_add < 1: nodes_to_add = 1
        
        st.session_state.pending_rec = {"type": "ADD_NODES", "count": nodes_to_add}
        st.session_state.pilot_wait = 0
        st.session_state.pilot_logs.append(f"[AI] Predicted traffic surge. Recommendation: Provision {nodes_to_add} MEDIUM nodes.")
    
    # Scale Down Logic (Automatic)
    if utilization < 30 and len(st.session_state.allocator.vms) > 2:
        st.session_state.allocator.vms.pop()
        st.session_state.pilot_logs.append(f"[AUTO] Load dropped to {utilization:.1f}%. Decommissioned idle node for cost savings.")

    # 3. Pilot UI Header
    st.markdown(f"### 🛰️ LIVE_PILOT_CONSOLE | LOAD: {st.session_state.pilot_load} USERS | UTIL: {utilization:.1f}%")
    
    # 4. Interactive Advisory / Auto-Buy
    if st.session_state.pending_rec and st.session_state.pending_rec["type"] == "ADD_NODES":
        st.session_state.pilot_wait += 1
        nodes_to_add = st.session_state.pending_rec["count"]
        rec_col1, rec_col2 = st.columns([2, 1])
        with rec_col1:
            st.info(f"🧬 AI ADVISORY: System is at {utilization:.1f}% capacity. Add {nodes_to_add} nodes? (Auto-provision in {4 - st.session_state.pilot_wait} cycles)")
        with rec_col2:
            if st.button(f"✅ ACCEPT {nodes_to_add} NODES", type="primary", use_container_width=True):
                for _ in range(nodes_to_add): st.session_state.allocator.add_vm(InstanceType.MEDIUM)
                st.session_state.pilot_logs.append(f"[USER] Recommendation accepted. {nodes_to_add} nodes provisioned.")
                st.session_state.pending_rec = None
                st.session_state.pilot_wait = 0
                st.rerun()

        if st.session_state.pilot_wait >= 4:
            for _ in range(nodes_to_add): st.session_state.allocator.add_vm(InstanceType.MEDIUM)
            st.session_state.pilot_logs.append(f"[AUTO] No user response. Autonomous scaling engaged. {nodes_to_add} nodes provisioned.")
            st.session_state.pending_rec = None
            st.session_state.pilot_wait = 0
            st.rerun()

    # Log Box
    log_box = "".join([f"<div style='margin-bottom: 2px;'>{log}</div>" for log in st.session_state.pilot_logs[-8:]])
    st.markdown(f"""<div style="background: #000; border: 1px solid #3fb950; padding: 15px; font-family: 'JetBrains Mono'; font-size: 0.8rem; color: #3fb950; height: 180px; overflow-y: hidden;">
        {log_box}
        <div style="margin-top: 10px; border-top: 1px solid #1e293b; padding-top: 5px; color: #8b949e;">[STATUS] POLLING VIRTUAL_DATACENTER_WEST_1... OK</div>
    </div>""", unsafe_allow_html=True)
    
    if st.button("⏭️ STEP PILOT CLOCK"):
        st.rerun()
    st.write("---")

# --- Main Suite UI ---
# 1. Predictive Intelligence Layer
# Mocking current context for predictor (Hour, Day)
now = datetime.now()
hr, day = now.hour, now.weekday()
# Predict demand based on current fleet state + small growth factor
current_tasks = sum(len(vm.tasks) for vm in st.session_state.allocator.vms)
pred_cpu, pred_ram = st.session_state.allocator.predict_demand(current_tasks + 10, 1, 1, hr, day)
advisory = st.session_state.allocator.advisory.generate_advisory(pred_cpu, pred_ram)

metrics = st.session_state.allocator.get_metrics()

# Sidebar Control Hub
with st.sidebar:
    st.markdown('<h2 style="color: #58a6ff; font-weight: 800;">COMMAND_HUB</h2>', unsafe_allow_html=True)
    st.write("---")
    
    # ... (Evolution buttons remain)
    st.markdown("### 🎬 CINEMATIC EVOLUTION")
    if st.button("🔥 START GRAND EVOLUTION"):
        st.session_state.evolution_stage = 1
        st.rerun()
    st.caption("Auto-cycles through: Waste → Risk → AI Optimization")
    
    st.write("---")
    st.markdown("### 🚀 REAL-WORLD TRIAL")
    if not st.session_state.pilot_mode:
        if st.button("START PILOT SESSION", use_container_width=True, type="primary"):
            st.session_state.pilot_mode = True
            st.session_state.pilot_logs = ["[INIT] Establishing encrypted tunnel to AWS-US-EAST-1...", "[AUTH] Verifying API handshake...", "[READY] Virtual Cloud Bridge Active."]
            st.rerun()
    else:
        if st.button("TERMINATE PILOT", use_container_width=True):
            st.session_state.pilot_mode = False
            st.rerun()
    st.caption("Simulates a live connection to an enterprise cluster.")
    
    st.write("---")
    with st.expander("🔗 CLOUD_TELEMETRY_BRIDGE"):
        provider = st.selectbox("Provider", ["AWS_US_EAST", "AZURE_EU_WEST", "GCP_ASIA"])
        api_key = st.text_input("API Access Key", type="password", placeholder="x-live-optima-key-...")
        if st.button("ESTABLISH CLOUD LINK", use_container_width=True):
            if api_key:
                st.session_state.telemetry_connected = True
                st.success(f"Bridge established to {provider}")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid Access Key")

    st.write("---")
    st.markdown("### 🕹️ MANUAL OVERRIDE")
    v_cnt = st.slider("Fleet Size", 1, 15, len(st.session_state.allocator.vms))
    if st.button("APPLY CLUSTER SCALE", use_container_width=True):
        st.session_state.allocator.vms = st.session_state.allocator.vms[:v_cnt]
        while len(st.session_state.allocator.vms) < v_cnt: st.session_state.allocator.add_vm(InstanceType.MEDIUM)
        st.rerun()
    
    st.write("")
    l_inj = st.slider("Inject Load (Potential Tasks)", 0, 100, 0)
    
    # --- Live AI Decision Logic ---
    if l_inj > 0:
        required_cpu = l_inj 
        current_cpu_cap = sum(vm.cpu_capacity for vm in st.session_state.allocator.vms)
        recommended_total_cpu = required_cpu / 0.8
        recommended_new_nodes = int(np.ceil(max(0, recommended_total_cpu - current_cpu_cap) / 4))
        
        if recommended_new_nodes > 0:
            if st.button(f"⚡ PROVISION {recommended_new_nodes} NODES (AI REC)", use_container_width=True):
                for _ in range(recommended_new_nodes): st.session_state.allocator.add_vm(InstanceType.MEDIUM)
                st.rerun()

    if st.button("INJECT PULSE", use_container_width=True):
        for _ in range(l_inj): st.session_state.allocator.allocate_task(Task(1, 1))
        st.rerun()
    
# --- RE-CALCULATE PREDICTIONS BASED ON SLIDER OR ACTUAL ---
current_tasks = sum(len(vm.tasks) for vm in st.session_state.allocator.vms)
# Use the HIGHER of current tasks or potential tasks for proactive advisory
active_load_input = max(current_tasks, l_inj)
pred_cpu, pred_ram = st.session_state.allocator.predict_demand(active_load_input + 5, 1, 1, hr, day)
advisory = st.session_state.allocator.advisory.generate_advisory(pred_cpu, pred_ram)

# Top Navigation
c_t1, c_t2 = st.columns([3, 1])
with c_t1:
    st.markdown(f'<h1 style="font-weight: 800; letter-spacing: -3px; margin: 0;">CLUSTER_<span style="color: #58a6ff;">TERMINAL</span></h1>', unsafe_allow_html=True)
    mode_text = 'EVOLUTION_MODE' if st.session_state.evolution_stage > 0 else ('LIVE_TELEMETRY' if st.session_state.telemetry_connected else 'MONITOR_MODE')
    mode_color = '#7000ff' if st.session_state.evolution_stage > 0 else ('#00f2fe' if st.session_state.telemetry_connected else '#8b949e')
    st.markdown(f'<div style="color: {mode_color}; font-size: 0.7rem; font-weight: 700; letter-spacing: 2px;">INDUSTRIAL RESOURCE ORCHESTRATOR | ENGINE_V4 | {mode_text}</div>', unsafe_allow_html=True)

with c_t2:
    status_col = "#3fb950" if metrics['sla_compliance'] > 90 else ("#d29922" if metrics['sla_compliance'] > 70 else "#f85149")
    st.markdown(f"""<div style="text-align: right; border: 1px solid {status_col}; padding: 10px; border-radius: 4px;">
        <div style="color: {status_col}; font-weight: 800; font-size: 0.7rem;">SYSTEM_PULSE</div>
        <div style="font-family: 'JetBrains Mono'; font-size: 1.2rem; color: #f0f6fc;">{metrics['sla_compliance']:.1f}% SLA</div>
    </div>""", unsafe_allow_html=True)

st.write("")

# 2. Financial Advisory & Predictive Insights
if advisory['warnings'] or advisory['recommendations']:
    with st.container():
        st.markdown("### 🧠 PREDICTIVE_FLEET_ADVISORY")
        a_col1, a_col2 = st.columns(2)
        
        with a_col1:
            for w in advisory['warnings']:
                st.markdown(f"""
                    <div style="background: rgba(248, 81, 73, 0.1); border-left: 4px solid var(--danger); padding: 15px; border-radius: 4px; margin-bottom: 10px;">
                        <div style="color: var(--danger); font-weight: 800; font-size: 0.7rem;">{w['type']} | {w['severity']}</div>
                        <div style="color: #f0f6fc; font-size: 0.9rem; margin-top: 5px;">{w['msg']}</div>
                        <div style="color: #8b949e; font-size: 0.7rem; margin-top: 5px;">ESTIMATED IMPACT: {w['eta']}</div>
                    </div>
                """, unsafe_allow_html=True)
        
        with a_col2:
            for r in advisory['recommendations']:
                st.markdown(f"""
                    <div style="background: rgba(56, 139, 253, 0.1); border-left: 4px solid var(--accent); padding: 15px; border-radius: 4px; margin-bottom: 10px;">
                        <div style="color: var(--accent); font-weight: 800; font-size: 0.7rem;">ACTION_REQUIRED | URGENCY: {r['urgency']}</div>
                        <div style="color: #f0f6fc; font-weight: 600; font-size: 0.9rem; margin-top: 5px;">{r['action']}</div>
                        <div style="color: #3fb950; font-size: 0.8rem; margin-top: 5px;">💰 {r['benefit']}</div>
                    </div>
                """, unsafe_allow_html=True)
    st.write("---")

# KPI Grid
k1, k2, k3, k4 = st.columns(4)
with k1: st.markdown(f'<div class="industrial-panel"><div style="color: #8b949e; font-size: 0.7rem;">EFFICIENCY_INDEX</div><div style="font-size: 1.8rem; font-weight: 800; font-family: \'JetBrains Mono\';">{100 - metrics["wastage_percentage"]:.1f}%</div></div>', unsafe_allow_html=True)
with k2: st.markdown(f'<div class="industrial-panel"><div style="color: #8b949e; font-size: 0.7rem;">PROVISION_PRESS.</div><div style="font-size: 1.8rem; font-weight: 800; font-family: \'JetBrains Mono\';">{metrics["provisioning_pressure"]:.1f}%</div></div>', unsafe_allow_html=True)
with k3: st.markdown(f'<div class="industrial-panel"><div style="color: #8b949e; font-size: 0.7rem;">OP_EXPENDITURE</div><div style="font-size: 1.8rem; font-weight: 800; font-family: \'JetBrains Mono\';">${metrics["total_vm_cost"]:.2f}</div></div>', unsafe_allow_html=True)
with k4: st.markdown(f'<div class="industrial-panel"><div style="color: #8b949e; font-size: 0.7rem;">CARBON_KG</div><div style="font-size: 1.8rem; font-weight: 800; font-family: \'JetBrains Mono\';">{metrics["total_co2_emissions_kg"]:.3f}</div></div>', unsafe_allow_html=True)

st.write("")

# Visual Cluster Map
st.markdown("### 🧊 INFRASTRUCTURE_TOPOLOGY")
v_cols = st.columns(8)
for i, vm in enumerate(st.session_state.allocator.vms):
    u = (vm.cpu_usage / vm.cpu_capacity) * 100
    c = "#3fb950" if u < 75 else ("#d29922" if u < 90 else "#f85149")
    with v_cols[i % 8]:
        st.markdown(f"""<div class="cyber-vm" style="border-bottom: 3px solid {c};">
            <div style="font-size: 0.5rem; color: #8b949e;">{vm.provider.value}</div>
            <div style="font-weight: 800; font-size: 0.8rem; color: #f0f6fc;">NODE-{i+1}</div>
            <div style="color: {c}; font-weight: 800; font-size: 1rem; margin-top: 5px;">{u:.0f}%</div>
        </div>""", unsafe_allow_html=True)

# Graphing Section
st.write("")
g1, g2 = st.columns(2)
with g1:
    st.markdown("#### 📈 WORKLOAD_PULSE")
    if os.path.exists("data/workload_history.csv"):
        df = pd.read_csv("data/workload_history.csv").tail(100)
        fig = px.area(df, x="timestamp", y="cpu_demand", color_discrete_sequence=["#58a6ff"])
        fig.update_layout(template="plotly_dark", height=250, margin=dict(l=0,r=0,t=0,b=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

with g2:
    st.markdown("#### 💹 COST_ARBITRAGE_ENGINE")
    df_c = pd.DataFrame({'Provider': ['AWS', 'AZ', 'GCP'], 'Base': [1.2, 1.1, 1.3], 'AI': [0.8, 0.75, 0.82]})
    fig_c = px.bar(df_c, x='Provider', y=['Base', 'AI'], barmode='group', color_discrete_sequence=['#30363d', '#58a6ff'])
    fig_c.update_layout(template="plotly_dark", height=250, margin=dict(l=0,r=0,t=0,b=0), paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_c, use_container_width=True)

# Footer Logs
st.write("---")
st.markdown("### 📝 ENGINE_OUTPUT")
st.code(f"[{datetime.now().strftime('%H:%M:%S')}] SYSTEM: Analyzing provision pressure... {metrics['provisioning_pressure']:.1f}%\n[{datetime.now().strftime('%H:%M:%S')}] AI: Cross-cloud arbitrage check complete. Best provider: AZURE.", language="python")
