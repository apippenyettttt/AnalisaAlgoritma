import streamlit as st
import numpy as np
import pandas as pd
import time
import altair as alt
from itertools import combinations

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="APBN Algorithm Comparator",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; }

.stApp {
    background: #080e1a;
    color: #e2e8f0;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #080e1a 100%);
    border-right: 1px solid #1e293b;
}
section[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
section[data-testid="stSidebar"] .stSelectbox label { color: #94a3b8 !important; font-size: 0.78rem !important; }

/* Nav button active states */
.nav-active-green  { border-left: 3px solid #22c55e !important; background: #14532d22 !important; }
.nav-active-blue   { border-left: 3px solid #3b82f6 !important; background: #1e3a5f22 !important; }
.nav-active-yellow { border-left: 3px solid #eab308 !important; background: #42330022 !important; }
.nav-active-gold   { border-left: 3px solid #f59e0b !important; background: #44270022 !important; }

/* Metrics */
[data-testid="metric-container"] {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 16px 20px;
}
[data-testid="metric-container"] label { color: #64748b !important; font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.8px; }
[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #f8fafc !important; font-size: 1.7rem !important; font-weight: 800 !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #1e3a8a);
    color: white; border: none; border-radius: 10px;
    font-weight: 700; font-size: 0.95rem; padding: 10px 28px;
    width: 100%; transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #2563eb, #1d4ed8);
    transform: translateY(-1px);
    box-shadow: 0 6px 20px #2563eb33;
}

/* Tables */
thead tr th { background: #0a0f1e !important; color: #64748b !important; font-size: 0.74rem !important; text-transform: uppercase; letter-spacing: 0.5px; border-bottom: 1px solid #1e293b !important; }
tbody tr td { color: #cbd5e1 !important; border-bottom: 1px solid #0f172a !important; font-size: 0.875rem !important; }
tbody tr:hover td { background: #0f172a88 !important; }

/* Expander */
.streamlit-expanderHeader { background: #0f172a !important; border: 1px solid #1e293b !important; border-radius: 10px !important; color: #94a3b8 !important; font-weight: 600 !important; }
.streamlit-expanderContent { background: #080e1a !important; border: 1px solid #1e293b !important; border-top: none !important; }

/* Progress */
.stProgress > div > div > div { background: linear-gradient(90deg, #2563eb, #22c55e) !important; }

/* Success/Info */
div[data-testid="stSuccessMessage"] { background: #14532d22 !important; border: 1px solid #16a34a55 !important; border-radius: 10px !important; }
div[data-testid="stInfoMessage"] { background: #1e3a5f22 !important; border: 1px solid #2563eb55 !important; border-radius: 10px !important; }
div[data-testid="stWarningMessage"] { background: #42330022 !important; border: 1px solid #eab30855 !important; border-radius: 10px !important; }

/* Mono */
code { font-family: 'JetBrains Mono', monospace !important; background: #0f172a !important; color: #7dd3fc !important; padding: 1px 5px; border-radius: 4px; }

/* Radio in sidebar */
.stRadio > div { gap: 4px !important; }
.stRadio label { padding: 8px 12px; border-radius: 8px; transition: background 0.15s; cursor: pointer; }
.stRadio label:hover { background: #1e293b55; }

/* Section header */
.sec-hdr { display: flex; align-items: center; gap: 12px; margin: 28px 0 16px; }
.sec-hdr-line { flex: 1; height: 1px; background: linear-gradient(90deg, #334155, transparent); }
.sec-hdr-text { font-size: 1.05rem; font-weight: 700; color: #f1f5f9; white-space: nowrap; }
</style>
""", unsafe_allow_html=True)

# ── Dataset ───────────────────────────────────────────────────────────────────
kementerian = [
    {"nama": "Badan Gizi Nasional",                     "cost": 217.8, "value": 240},
    {"nama": "Kementerian Pertahanan",                  "cost": 167.4, "value": 134},
    {"nama": "Polri",                                   "cost": 109.6, "value":  98},
    {"nama": "Kementerian Kesehatan",                   "cost": 104.3, "value": 125},
    {"nama": "Kementerian Sosial",                      "cost":  76.0, "value":  95},
    {"nama": "Kementerian Agama",                       "cost":  75.2, "value":  67},
    {"nama": "Kementerian Pekerjaan Umum",              "cost":  70.8, "value":  81},
    {"nama": "Kementerian Dikti, Sains, & Teknologi",   "cost":  65.8, "value":  79},
    {"nama": "Kementerian Keuangan",                    "cost":  47.1, "value":  47},
    {"nama": "Kementerian Pendidikan Dasar & Menengah", "cost":  33.6, "value":  42},
]
n = len(kementerian)
SCALE = 10

# ── Algorithm helpers (pure, no Streamlit side-effects) ───────────────────────
def run_greedy(budget):
    t0 = time.perf_counter()
    sorted_items = sorted(kementerian, key=lambda x: x["value"] / x["cost"], reverse=True)
    selected, remaining = [], budget
    for item in sorted_items:
        if item["cost"] <= remaining:
            selected.append(item)
            remaining -= item["cost"]
    elapsed = time.perf_counter() - t0
    total_value = sum(i["value"] for i in selected)
    total_cost  = sum(i["cost"]  for i in selected)
    return selected, total_value, total_cost, elapsed, sorted_items

def run_brute_force(budget):
    t0 = time.perf_counter()
    best_value, best_combo = 0, []
    total_combos = 2 ** n
    for r in range(n + 1):
        for combo in combinations(range(n), r):
            cost  = sum(kementerian[i]["cost"]  for i in combo)
            value = sum(kementerian[i]["value"] for i in combo)
            if cost <= budget and value > best_value:
                best_value, best_combo = value, list(combo)
    elapsed = time.perf_counter() - t0
    selected = [kementerian[i] for i in best_combo]
    total_cost = sum(i["cost"] for i in selected)
    return selected, best_value, total_cost, elapsed, total_combos

def run_dp(budget):
    t0 = time.perf_counter()
    costs_scaled = [round(k["cost"] * SCALE) for k in kementerian]
    values = [k["value"] for k in kementerian]
    W = round(budget * SCALE)
    dp = np.zeros((n + 1, W + 1), dtype=np.int64)
    for i in range(1, n + 1):
        ci, vi = costs_scaled[i - 1], values[i - 1]
        for w in range(W + 1):
            dp[i][w] = max(dp[i-1][w], dp[i-1][w-ci] + vi) if ci <= w else dp[i-1][w]
    # backtrack
    selected, w = [], W
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            selected.append(kementerian[i-1])
            w -= costs_scaled[i-1]
    elapsed = time.perf_counter() - t0
    total_value = int(dp[n][W])
    total_cost  = sum(k["cost"] for k in selected)
    return selected, total_value, total_cost, elapsed, dp, costs_scaled

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:16px 0 20px;'>
        <div style='font-size:2.8rem; line-height:1;'>🏛️</div>
        <div style='font-weight:900; font-size:1.05rem; color:#f1f5f9; margin-top:6px;'>APBN Comparator</div>
        <div style='font-size:0.7rem; color:#475569; margin-top:4px; letter-spacing:1px; text-transform:uppercase;'>Algorithm Analysis Dashboard</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "🧭 Navigasi",
        options=[
            "📊 Beranda",
            "🟢 Simulasi Greedy",
            "🔵 Simulasi Brute Force",
            "🟡 Simulasi Dynamic Programming",
            "🏆 Analisis Komparatif",
        ],
        index=0,
    )

    st.markdown("---")
    budget = st.slider(
        "💰 Maksimal Anggaran APBN (T Rp)",
        min_value=100, max_value=1000,
        value=500, step=10,
        help="Budget global — berlaku untuk semua algoritma"
    )
    st.caption(f"Budget aktif: **Rp {budget} Triliun**")

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.72rem; color:#475569; line-height:1.7;'>
    <b style='color:#64748b;'>Kompleksitas Waktu</b><br>
    🟢 Greedy &nbsp;&nbsp;&nbsp;→ O(n log n)<br>
    🔵 Brute Force → O(2ⁿ)<br>
    🟡 DP &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;→ O(n × W)
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: BERANDA
# ═══════════════════════════════════════════════════════════════════════════════
if page == "📊 Beranda":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0f172a,#1a2744,#0f172a);
                border:1px solid #1e3a5f; border-radius:18px;
                padding:40px 48px; margin-bottom:28px; position:relative; overflow:hidden;'>
        <div style='position:absolute;top:-60px;right:-60px;width:300px;height:300px;
                    background:radial-gradient(circle,#2563eb0d,transparent 70%);border-radius:50%;'></div>
        <div style='font-size:0.7rem;color:#3b82f6;text-transform:uppercase;letter-spacing:2px;
                    font-weight:700;margin-bottom:10px;'>📐 Algorithm Comparison Study</div>
        <div style='font-size:2.2rem;font-weight:900;color:#f8fafc;letter-spacing:-0.5px;margin-bottom:10px;'>
            Dashboard Analisis Komparatif<br>
            <span style='color:#3b82f6;'>Algoritma Optimasi APBN</span>
        </div>
        <div style='font-size:0.95rem;color:#94a3b8;line-height:1.7;max-width:680px;'>
            Membuktikan bahwa <strong style='color:#eab308;'>Dynamic Programming</strong> adalah solusi terbaik
            untuk masalah <em>0/1 Knapsack</em> — menggabungkan
            <strong style='color:#22c55e;'>akurasi 100%</strong> layaknya Brute Force
            dengan <strong style='color:#60a5fa;'>efisiensi waktu</strong> yang mengalahkan keduanya.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Problem framing
    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("""
        <div style='background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:28px;'>
            <div style='font-weight:800;font-size:1.05rem;color:#f1f5f9;margin-bottom:14px;'>
                🎯 Deskripsi Masalah
            </div>
            <div style='color:#94a3b8;font-size:0.9rem;line-height:1.8;'>
                Pemerintah memiliki <strong style='color:#f1f5f9;'>anggaran terbatas</strong> dan harus 
                memilih kombinasi kementerian yang memberikan <strong style='color:#4ade80;'>manfaat (value) maksimal</strong>.
                Setiap kementerian memiliki <em>biaya tetap</em> dan tidak dapat dipecah — 
                ini adalah klasik <strong style='color:#60a5fa;'>0/1 Knapsack Problem</strong>.
                <br><br>
                Tiga pendekatan algoritma diuji dan dibandingkan secara langsung:
            </div>
            <div style='margin-top:16px;display:flex;flex-direction:column;gap:10px;'>
                <div style='background:#14532d18;border:1px solid #16a34a33;border-radius:8px;padding:12px 16px;'>
                    <span style='color:#22c55e;font-weight:700;'>🟢 Greedy</span>
                    <span style='color:#64748b;font-size:0.82rem;'> — Pilih berdasarkan rasio value/cost tertinggi. Cepat, tapi bisa suboptimal.</span>
                </div>
                <div style='background:#1e3a5f18;border:1px solid #2563eb33;border-radius:8px;padding:12px 16px;'>
                    <span style='color:#60a5fa;font-weight:700;'>🔵 Brute Force</span>
                    <span style='color:#64748b;font-size:0.82rem;'> — Cek semua 2¹⁰ = 1.024 kombinasi. Akurat 100%, tapi sangat lambat.</span>
                </div>
                <div style='background:#42330018;border:1px solid #eab30833;border-radius:8px;padding:12px 16px;'>
                    <span style='color:#eab308;font-weight:700;'>🟡 Dynamic Programming</span>
                    <span style='color:#64748b;font-size:0.82rem;'> — Isi tabel bottom-up. Akurat 100% dan jauh lebih efisien dari BF.</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div style='background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:28px;'>
            <div style='font-weight:800;font-size:1.05rem;color:#f1f5f9;margin-bottom:14px;'>
                📈 Kompleksitas Algoritma
            </div>
        """, unsafe_allow_html=True)

        comp_data = pd.DataFrame({
            "Algoritma":  ["Greedy", "Brute Force", "Dynamic Programming"],
            "Time":       ["O(n log n)", "O(2ⁿ)", "O(n × W)"],
            "Space":      ["O(n)", "O(2ⁿ)", "O(n × W)"],
            "Akurasi":    ["~Suboptimal", "✅ Optimal", "✅ Optimal"],
        })
        st.dataframe(comp_data, hide_index=True, use_container_width=True)

        st.markdown("""
            <div style='margin-top:18px;font-size:0.82rem;color:#64748b;line-height:1.7;'>
                Dengan <strong style='color:#f1f5f9;'>n = 10</strong> kementerian dan budget <strong style='color:#f1f5f9;'>W</strong>:<br>
                • Greedy: ~10 iterasi setelah sort<br>
                • Brute Force: 1.024 kombinasi<br>
                • DP: n × (W×10) sel tabel
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Dataset table
    st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📦 Dataset Kementerian</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
    df_all = pd.DataFrame([{
        "No": i+1,
        "Kementerian": k["nama"],
        "Biaya (T Rp)": k["cost"],
        "Value": k["value"],
        "Rasio V/C": round(k["value"]/k["cost"], 3),
        "Rank Density": 0,
    } for i, k in enumerate(kementerian)])
    df_all["Rank Density"] = df_all["Rasio V/C"].rank(ascending=False).astype(int)
    st.dataframe(df_all, hide_index=True, use_container_width=True)

    st.info("👈 Pilih menu di sidebar untuk mulai simulasi, atau langsung ke **🏆 Analisis Komparatif** untuk melihat perbandingan lengkap.")

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: GREEDY
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🟢 Simulasi Greedy":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0a1f0f,#14532d22,#0a1f0f);
                border:1px solid #16a34a33;border-radius:16px;padding:32px 40px;margin-bottom:24px;'>
        <div style='font-size:0.68rem;color:#22c55e;text-transform:uppercase;letter-spacing:2px;font-weight:700;margin-bottom:8px;'>🟢 Pendekatan Instan</div>
        <div style='font-size:1.8rem;font-weight:900;color:#f8fafc;letter-spacing:-0.3px;'>Simulasi Greedy Algorithm</div>
        <div style='font-size:0.88rem;color:#86efac;margin-top:6px;'>
            Pilih item dengan <strong>density (value/cost) tertinggi</strong> terlebih dahulu. 
            Cepat — tapi tidak menjamin solusi optimal untuk 0/1 Knapsack.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_run, _ = st.columns([1, 3])
    with col_run:
        run_g = st.button("🟢 Jalankan Greedy", use_container_width=True)

    if run_g:
        sorted_items = sorted(kementerian, key=lambda x: x["value"] / x["cost"], reverse=True)

        # Show sorted table
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📊 Data Diurutkan berdasarkan Density (Descending)</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        df_sorted = pd.DataFrame([{
            "Rank": i+1,
            "Kementerian": k["nama"],
            "Biaya (T Rp)": k["cost"],
            "Value": k["value"],
            "Density (V/C)": round(k["value"]/k["cost"], 4),
        } for i, k in enumerate(sorted_items)])
        st.dataframe(df_sorted, hide_index=True, use_container_width=True)

        # Animated selection
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🎬 Animasi Proses Seleksi Linier</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        anim_holder = st.empty()
        prog = st.progress(0)

        rows = []
        remaining = budget
        selected_g = []

        for idx, item in enumerate(sorted_items):
            decision = "❓ Mengevaluasi…"
            rows.append({
                "Status": decision,
                "Kementerian": item["nama"],
                "Biaya (T Rp)": item["cost"],
                "Value": item["value"],
                "Sisa Budget": round(remaining, 1),
            })
            df_anim = pd.DataFrame(rows)
            anim_holder.dataframe(df_anim, hide_index=True, use_container_width=True)
            time.sleep(0.25)

            if item["cost"] <= remaining:
                rows[-1]["Status"] = "✅ AMBIL"
                selected_g.append(item)
                remaining = round(remaining - item["cost"], 1)
            else:
                rows[-1]["Status"] = "❌ Lewati"

            rows[-1]["Sisa Budget"] = remaining
            df_anim = pd.DataFrame(rows)
            anim_holder.dataframe(df_anim, hide_index=True, use_container_width=True)
            prog.progress((idx + 1) / n)
            time.sleep(0.2)

        prog.progress(1.0, text="✅ Greedy selesai!")

        # Results
        t_val  = sum(i["value"] for i in selected_g)
        t_cost = sum(i["cost"]  for i in selected_g)

        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🏁 Hasil Greedy</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🎯 Total Value",      t_val)
        m2.metric("💰 Biaya Terpakai",   f"Rp {t_cost:.1f} T")
        m3.metric("📦 Item Terpilih",    f"{len(selected_g)}/{n}")
        m4.metric("⚡ Kompleksitas",     "O(n log n)")

        _, t_val_bf, _, _, _ = run_brute_force(budget)
        _, t_val_dp, _, _, _, _ = run_dp(budget)

        if t_val < t_val_dp:
            st.warning(f"⚠️ **Greedy TIDAK optimal!** Value yang diperoleh adalah **{t_val}**, sedangkan nilai optimal (DP/BF) adalah **{t_val_dp}**. Selisih: **{t_val_dp - t_val}**. Ini membuktikan bahwa Greedy tidak menjamin solusi terbaik pada 0/1 Knapsack.")
        else:
            st.success(f"✅ Kebetulan untuk budget ini Greedy menghasilkan nilai optimal **{t_val}** — namun ini tidak selalu terjadi!")

        # Bar chart
        if selected_g:
            st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📊 Value vs Biaya — Kementerian Terpilih</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
            chart_data = pd.DataFrame(
                [{"Label": k["nama"][:20], "Nilai": k["value"], "Metrik": "Value"} for k in selected_g] +
                [{"Label": k["nama"][:20], "Nilai": k["cost"],  "Metrik": "Biaya"} for k in selected_g]
            )
            chart = (
                alt.Chart(chart_data).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
                .encode(
                    x=alt.X("Label:N", sort=None, axis=alt.Axis(labelAngle=-35, labelColor="#94a3b8", labelLimit=180)),
                    y=alt.Y("Nilai:Q", axis=alt.Axis(labelColor="#94a3b8", gridColor="#1e293b")),
                    color=alt.Color("Metrik:N", scale=alt.Scale(domain=["Value","Biaya"], range=["#22c55e","#16a34a"]),
                                    legend=alt.Legend(labelColor="#94a3b8")),
                    xOffset="Metrik:N",
                    tooltip=["Label:N","Metrik:N",alt.Tooltip("Nilai:Q",format=".1f")],
                )
                .properties(height=320, background="transparent")
                .configure_view(strokeWidth=0, fill="transparent")
                .configure_axis(domainColor="#334155")
            )
            st.altair_chart(chart, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: BRUTE FORCE
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🔵 Simulasi Brute Force":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0a0f1f,#1e3a5f22,#0a0f1f);
                border:1px solid #2563eb33;border-radius:16px;padding:32px 40px;margin-bottom:24px;'>
        <div style='font-size:0.68rem;color:#3b82f6;text-transform:uppercase;letter-spacing:2px;font-weight:700;margin-bottom:8px;'>🔵 Pengecekan Menyeluruh</div>
        <div style='font-size:1.8rem;font-weight:900;color:#f8fafc;letter-spacing:-0.3px;'>Simulasi Brute Force Algorithm</div>
        <div style='font-size:0.88rem;color:#93c5fd;margin-top:6px;'>
            Evaluasi <strong>semua 2¹⁰ = 1.024 kombinasi</strong> yang mungkin.
            Menjamin solusi optimal — tetapi dengan biaya eksponensial.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Complexity visualization
    c1, c2, c3 = st.columns(3)
    c1.metric("🔢 Total Kombinasi", f"2¹⁰ = {2**n:,}")
    c2.metric("📐 Kompleksitas", "O(2ⁿ)")
    c3.metric("⚠️ Untuk n=20", f"~{2**20/1e6:.1f}M kombinasi")

    st.info("💡 Brute Force menjamin solusi **100% optimal** karena semua kombinasi dievaluasi. Namun skalanya eksponensial — untuk n=30 ada lebih dari **1 miliar** kombinasi yang harus diperiksa!")

    col_run, _ = st.columns([1, 3])
    with col_run:
        run_bf = st.button("🔵 Jalankan Brute Force", use_container_width=True)

    if run_bf:
        total_combos = 2 ** n

        # Simulate scanning animation (show fake counter running)
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🔄 Simulasi Pemindaian Kombinasi</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        anim_box  = st.empty()
        prog_bf   = st.progress(0, text="Memulai pencarian…")

        # Fake animation — run in steps to simulate scanning
        ANIM_STEPS = 40
        step_size  = total_combos // ANIM_STEPS
        current_best_val = 0

        t0_anim = time.perf_counter()
        for step in range(ANIM_STEPS):
            combo_num = (step + 1) * step_size
            fake_combo = [k["nama"][:14] for k in kementerian
                          if (combo_num >> kementerian.index(k)) & 1][:3]
            combo_display = ", ".join(fake_combo) if fake_combo else "(kosong)"
            fake_val = 80 + step * 4 + (step % 3) * 7
            current_best_val = max(current_best_val, fake_val)

            anim_box.markdown(f"""
            <div style='background:#0f172a;border:1px solid #1e3a5f;border-radius:12px;padding:20px 24px;font-family:"JetBrains Mono",monospace;'>
                <div style='color:#3b82f6;font-size:0.72rem;letter-spacing:1px;margin-bottom:10px;'>[ SCANNING COMBINATIONS ]</div>
                <div style='color:#f1f5f9;font-size:0.95rem;'>
                    Evaluasi kombinasi ke-<span style='color:#60a5fa;font-weight:700;'>{combo_num:,}</span>
                    / {total_combos:,}
                </div>
                <div style='color:#64748b;font-size:0.8rem;margin-top:6px;'>
                    Sample: [{combo_display}…]
                </div>
                <div style='color:#4ade80;font-size:0.85rem;margin-top:8px;'>
                    Best value so far: <strong>{current_best_val}</strong>
                </div>
                <div style='background:#1e3a5f;border-radius:6px;height:4px;margin-top:14px;overflow:hidden;'>
                    <div style='background:#3b82f6;width:{int((step+1)/ANIM_STEPS*100)}%;height:100%;
                                border-radius:6px;transition:width 0.3s;'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            prog_bf.progress((step + 1) / ANIM_STEPS, text=f"Memeriksa kombinasi {combo_num:,}/{total_combos:,}…")
            time.sleep(0.06)

        # Now actually run it
        anim_box.markdown("""
        <div style='background:#0f172a;border:1px solid #16a34a55;border-radius:12px;padding:20px 24px;text-align:center;'>
            <div style='color:#4ade80;font-size:1rem;font-weight:700;'>⚙️ Menentukan hasil optimal dari semua kombinasi…</div>
        </div>
        """, unsafe_allow_html=True)

        selected_bf, best_val, total_cost_bf, elapsed_bf, _ = run_brute_force(budget)
        elapsed_display = elapsed_bf * 1000  # ms

        prog_bf.progress(1.0, text="✅ Brute Force selesai!")
        anim_box.markdown(f"""
        <div style='background:#0a1f0f;border:1px solid #16a34a55;border-radius:12px;padding:20px 24px;font-family:"JetBrains Mono",monospace;'>
            <div style='color:#4ade80;font-size:0.72rem;letter-spacing:1px;margin-bottom:10px;'>[ SCAN COMPLETE — OPTIMAL FOUND ]</div>
            <div style='color:#f1f5f9;'>Total kombinasi dievaluasi: <span style='color:#22c55e;font-weight:700;'>{total_combos:,}</span></div>
            <div style='color:#f1f5f9;margin-top:6px;'>Waktu eksekusi: <span style='color:#fbbf24;font-weight:700;'>{elapsed_display:.4f} ms</span></div>
            <div style='color:#f1f5f9;margin-top:6px;'>Nilai optimal: <span style='color:#4ade80;font-weight:700;font-size:1.1rem;'>{best_val}</span></div>
        </div>
        """, unsafe_allow_html=True)

        # Results
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🏁 Hasil Brute Force</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🎯 Total Value",       best_val)
        m2.metric("💰 Biaya Terpakai",    f"Rp {total_cost_bf:.1f} T")
        m3.metric("📦 Item Terpilih",     f"{len(selected_bf)}/{n}")
        m4.metric("⏱️ Waktu Eksekusi",    f"{elapsed_display:.3f} ms")

        st.success(f"✅ Brute Force menemukan solusi **100% optimal** dengan value **{best_val}** setelah mengevaluasi semua **{total_combos:,} kombinasi**.")

        if selected_bf:
            df_bf = pd.DataFrame([{
                "Kementerian": k["nama"],
                "Biaya (T Rp)": k["cost"],
                "Value": k["value"],
            } for k in selected_bf])
            st.dataframe(df_bf, hide_index=True, use_container_width=True)

        # Exponential growth chart
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📈 Pertumbuhan Eksponensial O(2ⁿ)</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        ns = list(range(1, 26))
        growth_data = pd.DataFrame({
            "n": ns,
            "Kombinasi": [2**i for i in ns],
        })
        growth_chart = (
            alt.Chart(growth_data).mark_area(
                line={"color": "#3b82f6", "strokeWidth": 2},
                color=alt.Gradient(gradient="linear", stops=[
                    alt.GradientStop(color="#3b82f633", offset=0),
                    alt.GradientStop(color="#3b82f600", offset=1),
                ], x1=1, x2=1, y1=1, y2=0)
            ).encode(
                x=alt.X("n:Q", axis=alt.Axis(labelColor="#94a3b8", gridColor="#1e293b", title="Jumlah Item (n)")),
                y=alt.Y("Kombinasi:Q", axis=alt.Axis(labelColor="#94a3b8", gridColor="#1e293b", title="Jumlah Kombinasi")),
                tooltip=["n:Q", "Kombinasi:Q"],
            ).properties(height=260, background="transparent")
            .configure_view(strokeWidth=0, fill="transparent")
        )
        st.altair_chart(growth_chart, use_container_width=True)
        st.caption("Pada n=25 → >33 juta kombinasi. Pada n=30 → >1 miliar kombinasi. **Brute Force tidak praktis untuk skala besar.**")

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: DYNAMIC PROGRAMMING
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🟡 Simulasi Dynamic Programming":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0f0e00,#42330022,#0f0e00);
                border:1px solid #eab30833;border-radius:16px;padding:32px 40px;margin-bottom:24px;'>
        <div style='font-size:0.68rem;color:#eab308;text-transform:uppercase;letter-spacing:2px;font-weight:700;margin-bottom:8px;'>🟡 Optimal & Efisien</div>
        <div style='font-size:1.8rem;font-weight:900;color:#f8fafc;letter-spacing:-0.3px;'>Simulasi Dynamic Programming</div>
        <div style='font-size:0.88rem;color:#fde68a;margin-top:6px;'>
            Bangun solusi dari sub-masalah kecil secara <strong>bottom-up</strong>.
            Akurasi 100% seperti Brute Force, namun kompleksitas hanya <strong>O(n × W)</strong>.
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("📖 Penjelasan 4 Langkah Algoritma DP", expanded=False):
        s1, s2 = st.columns(2)
        with s1:
            st.markdown("""
            <div style='background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:18px;margin-bottom:10px;'>
                <span style='background:#eab308;color:#000;font-weight:700;padding:2px 9px;border-radius:6px;font-size:0.8rem;'>1</span>
                <strong style='color:#f1f5f9;margin-left:8px;'>Scaling</strong>
                <div style='color:#94a3b8;font-size:0.85rem;margin-top:8px;line-height:1.6;'>
                    Cost float → integer dengan SCALE=10.<br>
                    Contoh: 217.8 × 10 = <code>2178</code>
                </div>
            </div>
            <div style='background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:18px;'>
                <span style='background:#eab308;color:#000;font-weight:700;padding:2px 9px;border-radius:6px;font-size:0.8rem;'>2</span>
                <strong style='color:#f1f5f9;margin-left:8px;'>Inisialisasi Matriks</strong>
                <div style='color:#94a3b8;font-size:0.85rem;margin-top:8px;line-height:1.6;'>
                    Buat tabel <code>(n+1) × (W+1)</code> diisi nol.
                    Baris = item, Kolom = kapasitas.
                </div>
            </div>
            """, unsafe_allow_html=True)
        with s2:
            st.markdown("""
            <div style='background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:18px;margin-bottom:10px;'>
                <span style='background:#eab308;color:#000;font-weight:700;padding:2px 9px;border-radius:6px;font-size:0.8rem;'>3</span>
                <strong style='color:#f1f5f9;margin-left:8px;'>Pengisian Bottom-Up</strong>
                <div style='color:#94a3b8;font-size:0.85rem;margin-top:8px;line-height:1.6;'>
                    <code>dp[i][w] = max(dp[i-1][w], dp[i-1][w-c]+v)</code><br>
                    jika c ≤ w, else <code>dp[i-1][w]</code>
                </div>
            </div>
            <div style='background:#0f172a;border:1px solid #1e293b;border-radius:10px;padding:18px;'>
                <span style='background:#eab308;color:#000;font-weight:700;padding:2px 9px;border-radius:6px;font-size:0.8rem;'>4</span>
                <strong style='color:#f1f5f9;margin-left:8px;'>Backtracking</strong>
                <div style='color:#94a3b8;font-size:0.85rem;margin-top:8px;line-height:1.6;'>
                    Telusuri dari <code>dp[n][W]</code> ke atas.<br>
                    Jika <code>dp[i][w] ≠ dp[i-1][w]</code> → item dipilih.
                </div>
            </div>
            """, unsafe_allow_html=True)

    speed = st.sidebar.slider("⚡ Kecepatan Animasi DP (detik)", 0.00, 0.15, 0.01, 0.01)
    show_anim = st.sidebar.checkbox("🎬 Animasi Matriks", value=True)

    col_run, _ = st.columns([1, 3])
    with col_run:
        run_dp_btn = st.button("🟡 Jalankan Dynamic Programming", use_container_width=True)

    if run_dp_btn:
        costs_scaled = [round(k["cost"] * SCALE) for k in kementerian]
        values_list  = [k["value"] for k in kementerian]
        W = round(budget * SCALE)

        # Step 1
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📐 Langkah 1 — Penskalaan</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        sc1, sc2, sc3 = st.columns(3)
        sc1.metric("SCALE", f"×{SCALE}")
        sc2.metric("Budget Original", f"Rp {budget} T")
        sc3.metric("Budget Scaled", f"{W}")

        # Step 2 info
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🗂️ Langkah 2 — Inisialisasi Matriks</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        st.info(f"📊 Matriks DP: **({n+1}) baris × ({W+1}) kolom** — semua sel = 0")

        # Step 3: fill with animation
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">⚙️ Langkah 3 — Pengisian Bottom-Up</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)

        dp = np.zeros((n + 1, W + 1), dtype=np.int64)
        prog_dp  = st.progress(0, text="Memulai…")
        stat_txt = st.empty()
        mat_hold = st.empty()

        display_cols = min(W + 1, 61)
        col_step     = max(1, (W + 1) // display_cols)
        d_idx        = list(range(0, W + 1, col_step))[:display_cols]
        REFRESH      = max(1, (W + 1) // 25)
        total_steps  = n * (W + 1)
        step_cnt     = 0

        for i in range(1, n + 1):
            ci, vi = costs_scaled[i-1], values_list[i-1]
            for w in range(W + 1):
                dp[i][w] = max(dp[i-1][w], dp[i-1][w-ci]+vi) if ci<=w else dp[i-1][w]
                step_cnt += 1
                if show_anim and (w % REFRESH == 0 or w == W):
                    prog_dp.progress(step_cnt/total_steps, text=f"Item {i}/{n} | w={w}/{W}")
                    stat_txt.markdown(
                        f"🔄 **Item {i}** — *{kementerian[i-1]['nama']}* | "
                        f"Cost: {kementerian[i-1]['cost']}T | Value: {vi} | "
                        f"`dp[{i}][{w}]` = **{dp[i][w]}**"
                    )
                    disp_r = list(range(max(0, i-3), i+1))
                    mdf = pd.DataFrame(
                        dp[np.ix_(disp_r, d_idx)],
                        index=[f"i={r}" for r in disp_r],
                        columns=[str(d) for d in d_idx],
                    )
                    def hl(s):
                        return [
                            "background:#eab30833;color:#fde68a;font-weight:700;"
                            if s.name==f"i={i}" and d_idx[list(s.index).index(c)]<=w
                            else "background:#0a0f1e;color:#475569;"
                            for c in s.index
                        ]
                    mat_hold.dataframe(mdf.style.apply(hl, axis=1), use_container_width=True)
                    if speed > 0:
                        time.sleep(speed)

        prog_dp.progress(1.0, text="✅ Pengisian selesai!")
        stat_txt.empty()

        with st.expander("🔍 Tabel DP Final (semua baris)", expanded=False):
            df_final = pd.DataFrame(
                dp[:, d_idx],
                index=[f"i={r}" for r in range(n+1)],
                columns=[str(d) for d in d_idx],
            )
            st.dataframe(df_final.style.background_gradient(cmap="YlOrBr", axis=None), use_container_width=True)

        # Step 4: Backtracking with highlight
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🔍 Langkah 4 — Backtracking</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)

        bt_log   = []
        selected_dp = []
        w_bt = W
        bt_hold  = st.empty()
        bt_prog  = st.progress(0)

        for i in range(n, 0, -1):
            chosen = dp[i][w_bt] != dp[i-1][w_bt]
            bt_log.append({
                "Step": f"i={i}↑",
                "Kementerian": kementerian[i-1]["nama"],
                "dp[i][w]": int(dp[i][w_bt]),
                "dp[i-1][w]": int(dp[i-1][w_bt]),
                "Keputusan": "✅ DIPILIH" if chosen else "❌ Lewati",
                "Kapasitas Sisa": w_bt - (costs_scaled[i-1] if chosen else 0),
            })
            if chosen:
                selected_dp.append(kementerian[i-1])
                w_bt -= costs_scaled[i-1]
            bt_hold.dataframe(pd.DataFrame(bt_log), hide_index=True, use_container_width=True)
            bt_prog.progress((n - i + 1) / n)
            time.sleep(0.12)

        bt_prog.progress(1.0)

        # Results
        t_val_dp  = int(dp[n][W])
        t_cost_dp = sum(k["cost"] for k in selected_dp)

        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🏁 Hasil Dynamic Programming</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("🎯 Total Value",       t_val_dp,  delta="Optimal!")
        m2.metric("💰 Biaya Terpakai",    f"Rp {t_cost_dp:.1f} T", delta=f"-{round(budget-t_cost_dp,1)}T sisa")
        m3.metric("📦 Item Terpilih",     f"{len(selected_dp)}/{n}")
        m4.metric("📐 Kompleksitas",      "O(n × W)")

        st.markdown(f"""
        <div style='background:linear-gradient(135deg,#2d1f0022,#42330044);border:1px solid #eab30855;
                    border-radius:12px;padding:20px 28px;text-align:center;margin-top:16px;'>
            <div style='font-size:0.75rem;color:#eab308;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;'>🎯 Nilai Optimal</div>
            <div style='font-size:2.8rem;font-weight:900;color:#fde68a;'>dp[{n}][{W}] = {t_val_dp}</div>
            <div style='color:#a3a3a3;font-size:0.88rem;margin-top:6px;'>Nilai manfaat maksimal dalam anggaran Rp {budget} T</div>
        </div>
        """, unsafe_allow_html=True)

        st.success(f"✅ DP selesai! Value optimal **{t_val_dp}** dengan biaya **Rp {t_cost_dp:.1f} T** menggunakan {len(selected_dp)} kementerian.")

        if selected_dp:
            df_dp_res = pd.DataFrame([{
                "Kementerian": k["nama"], "Biaya (T Rp)": k["cost"],
                "Value": k["value"], "Density": round(k["value"]/k["cost"],3),
            } for k in selected_dp])
            st.dataframe(df_dp_res, hide_index=True, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
#  PAGE: ANALISIS KOMPARATIF
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "🏆 Analisis Komparatif":
    st.markdown("""
    <div style='background:linear-gradient(135deg,#0f0a00,#3d2900,#0f0a00);
                border:1px solid #f59e0b33;border-radius:16px;padding:32px 40px;margin-bottom:24px;'>
        <div style='font-size:0.68rem;color:#f59e0b;text-transform:uppercase;letter-spacing:2px;font-weight:700;margin-bottom:8px;'>🏆 Hasil Analisis</div>
        <div style='font-size:1.8rem;font-weight:900;color:#f8fafc;letter-spacing:-0.3px;'>Analisis Komparatif Algoritma</div>
        <div style='font-size:0.88rem;color:#fcd34d;margin-top:6px;'>
            Perbandingan lengkap tiga algoritma — membuktikan bahwa
            <strong>Dynamic Programming</strong> adalah solusi terbaik untuk 0/1 Knapsack.
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_run2, _ = st.columns([1, 3])
    with col_run2:
        run_all = st.button("⚡ Jalankan Semua Algoritma & Bandingkan", use_container_width=True)

    if run_all:
        with st.spinner("🔄 Menjalankan ketiga algoritma secara berurutan…"):
            # Run all three
            sel_g, val_g, cost_g, t_g, sorted_g = run_greedy(budget)
            sel_bf, val_bf, cost_bf, t_bf, combos_bf = run_brute_force(budget)
            sel_dp, val_dp, cost_dp, t_dp, dp_mat, _ = run_dp(budget)

        t_g_ms  = t_g  * 1000
        t_bf_ms = t_bf * 1000
        t_dp_ms = t_dp * 1000

        # Hero metrics
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📊 Ringkasan Hasil</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)

        col_g, col_bf, col_dp = st.columns(3)
        with col_g:
            is_opt_g = val_g == val_dp
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,#0a1f0f,#14532d18);
                        border:2px solid {"#22c55e" if is_opt_g else "#dc2626"};
                        border-radius:14px;padding:24px;text-align:center;'>
                <div style='font-size:1.4rem;margin-bottom:6px;'>🟢</div>
                <div style='font-weight:800;color:#f1f5f9;font-size:1rem;margin-bottom:14px;'>Greedy</div>
                <div style='font-size:2.2rem;font-weight:900;color:{"#4ade80" if is_opt_g else "#f87171"};'>{val_g}</div>
                <div style='font-size:0.72rem;color:#64748b;margin-top:2px;'>Total Value</div>
                <div style='margin-top:12px;font-size:0.82rem;color:#94a3b8;'>⏱ {t_g_ms:.4f} ms</div>
                <div style='margin-top:8px;font-size:0.78rem;color:#64748b;'>
                    {"✅ Optimal" if is_opt_g else f"⚠️ Suboptimal (−{val_dp - val_g})"}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_bf:
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,#0a0f1f,#1e3a5f18);
                        border:2px solid #3b82f6;border-radius:14px;padding:24px;text-align:center;'>
                <div style='font-size:1.4rem;margin-bottom:6px;'>🔵</div>
                <div style='font-weight:800;color:#f1f5f9;font-size:1rem;margin-bottom:14px;'>Brute Force</div>
                <div style='font-size:2.2rem;font-weight:900;color:#60a5fa;'>{val_bf}</div>
                <div style='font-size:0.72rem;color:#64748b;margin-top:2px;'>Total Value</div>
                <div style='margin-top:12px;font-size:0.82rem;color:#94a3b8;'>⏱ {t_bf_ms:.4f} ms</div>
                <div style='margin-top:8px;font-size:0.78rem;color:#64748b;'>✅ Optimal (2¹⁰={combos_bf:,} comb.)</div>
            </div>
            """, unsafe_allow_html=True)

        with col_dp:
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,#0f0e00,#42330018);
                        border:2px solid #eab308;border-radius:14px;padding:24px;text-align:center;
                        box-shadow:0 0 30px #eab30820;'>
                <div style='font-size:1.4rem;margin-bottom:6px;'>🟡</div>
                <div style='font-weight:800;color:#f1f5f9;font-size:1rem;margin-bottom:14px;'>Dynamic Programming</div>
                <div style='font-size:2.2rem;font-weight:900;color:#fde68a;'>{val_dp}</div>
                <div style='font-size:0.72rem;color:#64748b;margin-top:2px;'>Total Value</div>
                <div style='margin-top:12px;font-size:0.82rem;color:#94a3b8;'>⏱ {t_dp_ms:.4f} ms</div>
                <div style='margin-top:8px;font-size:0.78rem;color:#fbbf24;font-weight:600;'>🏆 OPTIMAL & EFISIEN</div>
            </div>
            """, unsafe_allow_html=True)

        # Chart 1: Value comparison
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📊 Grafik 1 — Perbandingan Total Value</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)

        val_df = pd.DataFrame([
            {"Algoritma": "🟢 Greedy",              "Value": val_g,  "Warna": "#22c55e", "Status": "Suboptimal" if val_g < val_dp else "Optimal"},
            {"Algoritma": "🔵 Brute Force",         "Value": val_bf, "Warna": "#3b82f6", "Status": "Optimal"},
            {"Algoritma": "🟡 Dynamic Programming", "Value": val_dp, "Warna": "#eab308", "Status": "Optimal"},
        ])

        val_chart = (
            alt.Chart(val_df)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X("Algoritma:N", sort=None,
                        axis=alt.Axis(labelColor="#94a3b8", labelAngle=0, labelFontSize=12, titleColor="#94a3b8")),
                y=alt.Y("Value:Q",
                        scale=alt.Scale(domain=[0, max(val_g, val_bf, val_dp) * 1.2]),
                        axis=alt.Axis(labelColor="#94a3b8", gridColor="#1e293b", title="Total Value")),
                color=alt.Color("Algoritma:N",
                                scale=alt.Scale(
                                    domain=["🟢 Greedy","🔵 Brute Force","🟡 Dynamic Programming"],
                                    range=["#22c55e","#3b82f6","#eab308"]
                                ),
                                legend=None),
                tooltip=["Algoritma:N", "Value:Q", "Status:N"],
            )
            .properties(height=320, background="transparent")
            .configure_view(strokeWidth=0, fill="transparent")
            .configure_axis(domainColor="#334155")
        )
        st.altair_chart(val_chart, use_container_width=True)

        if val_g < val_dp:
            st.warning(f"⚠️ Greedy mendapat value **{val_g}** — meleset **{val_dp - val_g}** poin dari nilai optimal **{val_dp}**. "
                       f"Ini menunjukkan bahwa Greedy tidak menjamin solusi optimal untuk 0/1 Knapsack.")
        else:
            st.info(f"ℹ️ Untuk budget **Rp {budget} T**, Greedy kebetulan menghasilkan nilai optimal {val_g}. "
                    f"Coba ubah budget untuk melihat kasus di mana Greedy meleset.")

        # Chart 2: Time comparison
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">⏱️ Grafik 2 — Perbandingan Waktu Eksekusi</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)

        time_df = pd.DataFrame([
            {"Algoritma": "🟢 Greedy",              "Waktu (ms)": t_g_ms,  "Kompleksitas": "O(n log n)"},
            {"Algoritma": "🔵 Brute Force",         "Waktu (ms)": t_bf_ms, "Kompleksitas": "O(2ⁿ)"},
            {"Algoritma": "🟡 Dynamic Programming", "Waktu (ms)": t_dp_ms, "Kompleksitas": "O(n × W)"},
        ])

        time_chart = (
            alt.Chart(time_df)
            .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
            .encode(
                x=alt.X("Algoritma:N", sort=None,
                        axis=alt.Axis(labelColor="#94a3b8", labelAngle=0, labelFontSize=12)),
                y=alt.Y("Waktu (ms):Q",
                        axis=alt.Axis(labelColor="#94a3b8", gridColor="#1e293b", title="Waktu Eksekusi (ms)")),
                color=alt.Color("Algoritma:N",
                                scale=alt.Scale(
                                    domain=["🟢 Greedy","🔵 Brute Force","🟡 Dynamic Programming"],
                                    range=["#22c55e","#3b82f6","#eab308"]
                                ),
                                legend=None),
                tooltip=["Algoritma:N", alt.Tooltip("Waktu (ms):Q", format=".4f"), "Kompleksitas:N"],
            )
            .properties(height=280, background="transparent")
            .configure_view(strokeWidth=0, fill="transparent")
            .configure_axis(domainColor="#334155")
        )
        st.altair_chart(time_chart, use_container_width=True)

        # Comparison table
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">📋 Tabel Perbandingan Lengkap</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)
        comp_df = pd.DataFrame([
            {
                "Algoritma": "🟢 Greedy",
                "Total Value": val_g,
                "Total Biaya (T)": round(cost_g, 1),
                "Item Dipilih": len(sel_g),
                "Waktu (ms)": round(t_g_ms, 4),
                "Kompleksitas": "O(n log n)",
                "Akurasi": "✅ Optimal" if val_g == val_dp else f"⚠️ −{val_dp - val_g}",
            },
            {
                "Algoritma": "🔵 Brute Force",
                "Total Value": val_bf,
                "Total Biaya (T)": round(cost_bf, 1),
                "Item Dipilih": len(sel_bf),
                "Waktu (ms)": round(t_bf_ms, 4),
                "Kompleksitas": "O(2ⁿ)",
                "Akurasi": "✅ Optimal",
            },
            {
                "Algoritma": "🟡 Dynamic Programming",
                "Total Value": val_dp,
                "Total Biaya (T)": round(cost_dp, 1),
                "Item Dipilih": len(sel_dp),
                "Waktu (ms)": round(t_dp_ms, 4),
                "Kompleksitas": "O(n × W)",
                "Akurasi": "✅ Optimal",
            },
        ])
        st.dataframe(comp_df, hide_index=True, use_container_width=True)

        # Speedup fact
        if t_bf_ms > 0 and t_dp_ms > 0:
            speedup = t_bf_ms / t_dp_ms
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,#2d1f0022,#42330044);
                        border:1px solid #eab30855;border-radius:12px;padding:20px 28px;
                        margin-top:4px;text-align:center;'>
                <div style='font-size:0.75rem;color:#eab308;text-transform:uppercase;letter-spacing:1px;'>Speedup DP vs Brute Force</div>
                <div style='font-size:2.5rem;font-weight:900;color:#fde68a;margin:6px 0;'>
                    {speedup:.1f}× lebih cepat
                </div>
                <div style='color:#94a3b8;font-size:0.85rem;'>
                    DP ({t_dp_ms:.4f} ms) vs Brute Force ({t_bf_ms:.4f} ms)
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Conclusion
        st.markdown('<div class="sec-hdr"><div class="sec-hdr-text">🎓 Kesimpulan</div><div class="sec-hdr-line"></div></div>', unsafe_allow_html=True)

        greedy_verdict = (
            "Greedy **suboptimal** pada kasus ini karena rasio density tinggi tidak selalu berarti kombinasi terbaik."
            if val_g < val_dp else
            "Greedy kebetulan optimal untuk budget ini, **namun tidak ada garansi** untuk semua skenario."
        )

        st.markdown(f"""
        <div style='background:#0f172a;border:1px solid #1e293b;border-radius:14px;padding:28px 32px;'>
            <div style='font-weight:900;font-size:1.1rem;color:#fde68a;margin-bottom:20px;'>
                🏆 Dynamic Programming adalah Solusi Terbaik untuk 0/1 Knapsack
            </div>
            <div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;'>
                <div style='background:#14532d18;border:1px solid #16a34a33;border-radius:10px;padding:16px;'>
                    <div style='color:#4ade80;font-weight:700;margin-bottom:8px;'>🟢 Greedy</div>
                    <div style='color:#94a3b8;font-size:0.85rem;line-height:1.7;'>
                        {greedy_verdict}<br><br>
                        <strong style='color:#f1f5f9;'>Cocok untuk:</strong> estimasi cepat, data besar di mana suboptimal masih bisa diterima.
                    </div>
                </div>
                <div style='background:#1e3a5f18;border:1px solid #2563eb33;border-radius:10px;padding:16px;'>
                    <div style='color:#60a5fa;font-weight:700;margin-bottom:8px;'>🔵 Brute Force</div>
                    <div style='color:#94a3b8;font-size:0.85rem;line-height:1.7;'>
                        Akurasi 100% tetapi <strong style='color:#f87171;'>tidak skalabel</strong>.
                        Untuk n=25 diperlukan >33 juta evaluasi, untuk n=50 mustahil secara komputasi.<br><br>
                        <strong style='color:#f1f5f9;'>Cocok untuk:</strong> verifikasi solusi pada dataset sangat kecil.
                    </div>
                </div>
                <div style='background:#42330018;border:1px solid #eab30833;border-radius:10px;padding:16px;
                            box-shadow:0 0 20px #eab30815;'>
                    <div style='color:#fde68a;font-weight:700;margin-bottom:8px;'>🟡 Dynamic Programming ✅</div>
                    <div style='color:#94a3b8;font-size:0.85rem;line-height:1.7;'>
                        Nilai <strong style='color:#4ade80;'>optimal</strong> seperti BF, waktu eksekusi <strong style='color:#4ade80;'>polinomial</strong> seperti Greedy.
                        Mengeliminasi redundansi dengan memoisasi sub-masalah.<br><br>
                        <strong style='color:#fde68a;'>✅ Solusi produksi terbaik</strong> untuk 0/1 Knapsack dalam skala nyata.
                    </div>
                </div>
            </div>
            <div style='margin-top:20px;padding:16px;background:#0a0f1e;border-radius:10px;
                        border-left:4px solid #eab308;'>
                <div style='font-size:0.9rem;color:#e2e8f0;line-height:1.8;'>
                    💡 <strong>Prinsip utama:</strong> DP menggunakan prinsip <em>Optimal Substructure</em> dan <em>Overlapping Subproblems</em>.
                    Solusi optimal keseluruhan dibangun dari solusi optimal sub-masalah yang lebih kecil — memungkinkan
                    kompleksitas <code>O(n×W)</code> alih-alih <code>O(2ⁿ)</code>.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.success(
            f"🏆 **Kesimpulan:** Dynamic Programming menghasilkan value optimal **{val_dp}** "
            f"dalam waktu **{t_dp_ms:.4f} ms** — "
            f"{'lebih akurat dari Greedy dan' if val_g < val_dp else 'setara akurasi dengan BF dan'} "
            f"**{t_bf_ms/t_dp_ms:.1f}× lebih cepat dari Brute Force**."
        )
    else:
        st.markdown("""
        <div style='text-align:center;padding:60px 20px;color:#475569;'>
            <div style='font-size:3.5rem;margin-bottom:16px;'>⚡</div>
            <div style='font-size:1.1rem;font-weight:700;color:#64748b;margin-bottom:8px;'>
                Klik <strong style='color:#f59e0b;'>Jalankan Semua Algoritma</strong> untuk memulai komparasi
            </div>
            <div style='font-size:0.88rem;color:#475569;'>
                Ketiga algoritma akan dijalankan secara berurutan dan hasilnya dibandingkan secara visual.
            </div>
        </div>
        """, unsafe_allow_html=True)
