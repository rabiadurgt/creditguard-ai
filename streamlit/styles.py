def load_css():
    return """
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');


/* ======================================================
GLOBAL
====================================================== */

html, body, [class*="css"]{
    font-family:"Inter",sans-serif;
}

body{
    background:#F4F7FB;
}

.block-container{
    max-width:1450px;
    padding-top:1rem;
    padding-bottom:2rem;
}


/* ======================================================
SIDEBAR
====================================================== */

section[data-testid="stSidebar"]{
    background:#2A2B32;
    border-right:1px solid #27272A;
}

/* Başlıklar ve Metinler */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] p {
    color: #E4E4E7 !important; 
}

/* Navigasyon Linkleri ve Menü Elemanları (Home, Executive Dashboard vb.) */
section[data-testid="stSidebar"] a,
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"],
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] span {
    color: #D1D5DB !important;
    font-weight: 500;
}

/* Menü Öğelerine On-Hover (Üzerine Gelince) Effect */
section[data-testid="stSidebar"] a:hover,
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
    color: #FFFFFF !important;
    background-color: rgba(255, 255, 255, 0.08) !important;
    border-radius: 8px;
}

/* Aktif / Seçili Menü Elemanı */
section[data-testid="stSidebar"] [aria-selected="true"],
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background-color: rgba(255, 255, 255, 0.15) !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    font-weight: 600;
}

/* Kenar çubuğundaki düğmeler (Çıkış yap) */
section[data-testid="stSidebar"] .stButton button {
    background-color: #383942 !important;
    border: 1px solid #4B5563 !important;
}

/* Input Alanlarının İç Yazıları ve Arka Planı */
section[data-testid="stSidebar"] input {
    background-color: #383942 !important;
    color: #FFFFFF !important;
    border: 1px solid #4B5563 !important;
    border-radius: 10px;
}


/* ======================================================
HEADINGS
====================================================== */

.main-title{
    font-size:40px;
    font-weight:700;
    color:#111827;
}

.subtitle{
    font-size:16px;
    color:#6B7280;
}

.section-title{
    font-size:24px;
    font-weight:700;
    color:#111827;
    margin-bottom:18px;
    margin-top:6px;
}

/* TÜM KART TİPLERİ İÇİN STANDART VE BİREBİR EŞİT YÜKSEKLİK / STİL */
.card {
    background: #23242A;
    border: 1px solid #33353F;
    border-radius: 18px;
    padding: 20px;
    height: 180px !important;
    min-height: 180px !important;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    color: white;
    box-sizing: border-box;
    width: 100%;
}

/* ======================================================
RISK DRIVER CARDS (Positive / Negative Factors)
====================================================== */

.risk-driver-card {
    background: #23242A;
    border: 1px solid #33353F;
    border-radius: 18px;
    padding: 16px 20px;
    margin-bottom: 12px;
    color: white;
    box-sizing: border-box;
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 6px;
    transition: all 0.25s ease;
}

.risk-driver-card:hover {
    transform: translateY(-4px);
    border-color: #4B4E5C;
}

.model-info-card {
    min-height: 320px;
    height: auto !important;
    overflow: visible !important;
}

.overview-card{
    all:unset;
}

/* Hover Effect */
.card:hover,
.kpi-card:hover,
.overview-card:hover{

    transform:translateY(-4px);
    border-color:#4B4E5C;

}

.status-badge-approved:hover, 
.status-badge-review:hover, 
.status-badge-rejected:hover {
    transform: translateY(-4px) !important;
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.35) !important;
}

/* Kart İçi Başlıklar */
.kpi-title{

    font-size:14px;
    color:#A8B1C3;
    font-weight:500;

}

/* Kart İçi Büyük Değerler (Örn: $300,000, 40, 2.35%) */
.kpi-value, .overview-value {
    font-size: 30px !important;
    font-weight: 700 !important;
    color: #FFFFFF !important; /* Beyaz parlak yazı */
    letter-spacing: -0.5px !important;
    margin-top: 0px !important;
    text-align: left !important;
}


/* ======================================================
AI DECISION BADGES / APPROVED CARD (EXECUTIVE SUMMARY HİZALAMASI)
====================================================== */

.status-badge-approved,
.status-badge-review,
.status-badge-rejected {
    width: 100% !important;
    height: 180px !important;
    min-height: 180px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    align-items: center !important;
    border-radius: 18px !important;
    box-sizing: border-box !important;
    padding: 20px !important;
    transition: all 0.25s ease !important;
}

/* APPROVE - Yeşil Işıltılı Kart */
.status-badge-approved {
    background: #122B1E !important;
    color: #4ADE80 !important;
    border: 2px solid #22C55E !important;
    box-shadow: 0 0 20px rgba(34, 197, 94, 0.3) !important;
}

.status-badge-approved span {
    color: #4ADE80 !important;
}

/* REVIEW - Sarı/Turuncu Kart */
.status-badge-review {
    background: #2A2415 !important;
    color: #FACC15 !important;
    border: 2px solid #FACC15 !important;
    box-shadow: 0 0 20px rgba(250, 204, 21, 0.3) !important;
}

/* REJECT - Kırmızı Kart */
.status-badge-rejected {
    background: #2B1212 !important;
    color: #EF4444 !important;
    border: 2px solid #EF4444 !important;
    box-shadow: 0 0 20px rgba(239, 68, 68, 0.3) !important;
}


/* ======================================================
INFO BOX
====================================================== */

.info-box{
    background:#F9FAFB;
    border-radius:14px;
    border:1px solid #E5E7EB;
    padding:18px;
}


/* ======================================================
RISK DRIVER
====================================================== */

.driver-positive{
    background:#ECFDF5;
    border-left:5px solid #22C55E;
    border-radius:12px;
    padding:14px;
    margin-bottom:12px;
}

.driver-negative{
    background:#FEF2F2;
    border-left:5px solid #EF4444;
    border-radius:12px;
    padding:14px;
    margin-bottom:12px;
}


/* ======================================================
POLICY
====================================================== */

.policy-box{
    background:#23242A;
    border-radius:14px;
    border:1px solid #33353F;
    padding:16px;
    margin-bottom:12px;
}

/* ======================================================
POLICY EVIDENCE CARDS
====================================================== */

.policy-evidence-card {
    background: #23242A;
    border: 1px solid #33353F;
    border-left: 4px solid #3B82F6;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 12px;
    transition: all 0.2s ease;
}

.policy-evidence-card:hover {
    border-color: #4B4E5C;
    transform: translateY(-2px);
}

.policy-evidence-title {
    display: flex;
    align-items: center;
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 6px;
}

.policy-evidence-icon {
    display: inline-block;
    width: 12px;
    height: 12px;
    border-radius: 4px;
    margin-right: 10px;
}

.policy-evidence-text {
    color: #A8B1C3;
    font-size: 13.5px;
    line-height: 1.6;
    padding-left: 22px;
}
/* ======================================================
FORM BUTTONS
====================================================== */

div[data-testid="stForm"] .stButton>button{
    border-radius:12px !important;
    height:48px !important;
    font-weight:600 !important;
    transition:.25s;
}

/* Analyze */
div[data-testid="stForm"] button[kind="primary"]{
    background:linear-gradient(90deg,#1BA8C8,#2A9FD6) !important;
    color:white !important;
    border:none !important;
    box-shadow:0 8px 20px rgba(43,173,214,.35);
}

div[data-testid="stForm"] button[kind="primary"]:hover{
    transform:translateY(-2px);
    box-shadow:0 12px 24px rgba(43,173,214,.45);
}

/* Reset */
div[data-testid="stForm"] button[kind="secondary"]{
    background:white !important;
    color:#374151 !important;
    border:1px solid #D1D5DB !important;
}

/* ======================================================
EXPANDER
====================================================== */

details{
    border-radius:14px;
    border:1px solid #E5E7EB;
    background:white;
}


/* ======================================================
DIVIDER
====================================================== */

hr{
    margin:22px 0;
}


/* ======================================================
RISK RESULTS - CONTAINER CARDS & PLOTLY GAUGE ALIGNMENT
====================================================== */


.st-key-shap_chart_card,
.st-key-feature_table_card,
.st-key-prediction_breakdown_card {
    background: #23242A !important;
    border: 1px solid #33353F !important;
    border-radius: 18px !important;
    padding: 16px 20px !important;
    min-height: 140px !important;
    height: 100% !important;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2) !important;
    transition: all 0.3s ease !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    box-sizing: border-box !important;
}

.st-key-confidence_gauge_card:hover,
.st-key-shap_chart_card:hover,
.st-key-feature_table_card:hover,
.st-key-prediction_breakdown_card:hover {
    transform: translateY(-4px) !important;
    border-color: #4B4E5C !important;
    box-shadow: 0 14px 30px rgba(0, 0, 0, 0.35) !important;
}

.st-key-confidence_gauge_card > div,
.st-key-shap_chart_card > div {
    gap: 0 !important;
}

.card-top{

    display:flex;
    align-items:center;
    gap:12px;
    margin-bottom:16px;

}

.card-icon{

    font-size:20px;
    width:28px;
    text-align:center;

}

.kpi-subtitle{
    color:#8F98A8;
    font-size:13px;
    margin-top:8px;
}


/* ======================================================
POLICY CARD
====================================================== */

.st-key-policy_card{
    background:#23242A;
    border:1px solid #33353F;
    border-radius:18px;
    padding:22px;
    min-height:420px;
    box-shadow:0 8px 24px rgba(0,0,0,.22);

}

/* ======================================================
GAUGE ALIGNMENT
====================================================== */

.st-key-gauge_card .stPlotlyChart{
    margin-top:-18px;
    margin-bottom:-18px;
}

.st-key-gauge_card iframe{
    border-radius:14px;
}

/* ======================================================
EXECUTIVE SUMMARY & GAUGE FIX
====================================================== */

/* Confidence Gauge Kartının 180px Yüksekliğe Tam Oturması */
.st-key-confidence_gauge_card {
    background: #23242A !important;
    border: 1px solid #33353F !important;
    border-radius: 18px !important;
    height: 180px !important;
    min-height: 180px !important;
    padding: 10px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-sizing: border-box !important;
}

/* Gauge Grafiğinin Dışına Taşmasını Önleme */
.st-key-confidence_gauge_card .stPlotlyChart {
    height: 100% !important;
    width: 100% !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}

/* ======================================================
EXPLAINABLE AI TABS - PILL / GRADIENT UNDERLINE
====================================================== */

div[data-baseweb="tab-list"] {
    gap: 6px !important;
    border-bottom: 1px solid #26272E !important;
    padding-bottom: 0 !important;
}

button[data-baseweb="tab"] {
    height: 46px !important;
    padding: 0 18px !important;
    border-radius: 10px 10px 0 0 !important;
    font-weight: 600 !important;
    color: #8B93A7 !important;
    background: transparent !important;
    border: none !important;
    transition: all 0.2s ease !important;
}

button[data-baseweb="tab"] p {
    font-size: 14px !important;
}

button[data-baseweb="tab"]:hover {
    color: #E4E4E7 !important;
    background: rgba(255, 255, 255, 0.04) !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #FFFFFF !important;
    background: rgba(10, 147, 166, 0.14) !important;
}

button[data-baseweb="tab"]:focus-visible {
    outline: 2px solid #2A9FD6 !important;
    outline-offset: -2px !important;
}

/* Baseweb'in hareketli, tüm sekmenin altında kayan çizgisi */
div[data-baseweb="tab-highlight"] {
    background: linear-gradient(90deg, #0A93A6, #2A9FD6) !important;
    height: 3px !important;
    border-radius: 4px !important;
}

/* Sekme içeriği ile tab bar arası boşluk */
div[data-testid="stTabsPanel"] {
    padding-top: 20px !important;
}

/* ======================================================
EXPLAINABLE AI CARDS
====================================================== */

.xai-card{

    background:#23242A;

    border:1px solid #33353F;
    border-radius:18px;
    padding:20px;
    margin-bottom:14px;
    transition:.25s;

}

.xai-card:hover{

    transform:translateY(-3px);
    border-color:#4B4E5C;

}

.xai-title{

    font-size:14px;
    color:#A8B1C3;
    margin-bottom:10px;

}

.xai-text{

    color:white;
    line-height:1.7;
    font-size:14px;

}



/* ======================================================
EXECUTIVE DECISION CARD (gauge gömülü)
====================================================== */

.executive-decision-card {
    height: auto !important;
    min-height: 200px !important;
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 28px;
    border-radius: 18px !important;
}

.executive-decision-content {
    flex: 1;
}

.exec-decision-gauge {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-width: 130px;
}

.exec-gauge-circle {
    width: 116px;
    height: 116px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.exec-gauge-inner {
    width: 90px;
    height: 90px;
    background: #181920;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.exec-gauge-value {
    color: #FFFFFF;
    font-size: 19px;
    font-weight: 700;
}

.exec-gauge-label {
    margin-top: 10px;
    color: #A8B1C3;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.4px;
}

/* ======================================================
AI REASONING TIMELINE
====================================================== */

.reasoning-timeline {
    display: flex;
    flex-direction: column;
}

.reasoning-step {
    position: relative;
    padding-left: 44px;
    padding-bottom: 26px;
}

.reasoning-step:last-child {
    padding-bottom: 0;
}

.reasoning-step-marker {
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
}

.reasoning-step-number {
    width: 30px;
    height: 30px;
    min-width: 30px;
    border-radius: 50%;
    border-width: 2px;
    border-style: solid;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 700;
    box-sizing: border-box;
    flex-shrink: 0;
}

.reasoning-step-line {
    flex: 1 1 auto;
    width: 2px;
    background: #4B4E5C;
    margin-top: 4px;
}

.reasoning-step:last-child .reasoning-step-line {
    display: none;
}

.reasoning-step-text {
    padding-top: 5px;
    font-size: 14.5px;
}

/* ======================================================
FINAL RECOMMENDATION STATUS COLORS
====================================================== */

.reasoning-step.final-approve .reasoning-step-number {
    background: rgba(22, 163, 74, 0.13) !important;
    border-color: #16a34a !important;
    color: #16a34a !important;
}

.reasoning-step.final-approve .reasoning-step-text {
    color: #16a34a !important;
    font-weight: 700 !important;
}


.reasoning-step.final-review .reasoning-step-number {
    background: rgba(245, 158, 11, 0.13) !important;
    border-color: #f59e0b !important;
    color: #f59e0b !important;
}

.reasoning-step.final-review .reasoning-step-text {
    color: #f59e0b !important;
    font-weight: 700 !important;
}


.reasoning-step.final-reject .reasoning-step-number {
    background: rgba(220, 38, 38, 0.13) !important;
    border-color: #dc2626 !important;
    color: #dc2626 !important;
}

.reasoning-step.final-reject .reasoning-step-text {
    color: #dc2626 !important;
    font-weight: 700 !important;
}

/* ======================================================
AUDIT TRAIL TABLE
====================================================== */

.audit-table-wrapper {
    width: 100%;
    border: 1px solid #33353F;
    border-radius: 16px;
    overflow: hidden;
    background: #23242A;
}

.audit-table {
    width: 100%;
    border-collapse: collapse;
}

.audit-table thead th {
    background: #2A2B33;
    color: #8F98A8;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
    padding: 12px 16px;
    border-bottom: 1px solid #33353F;
}

.audit-attr-cell {
    color: #A8B1C3;
    font-size: 13px;
    font-weight: 500;
    padding: 11px 16px;
    border-bottom: 1px solid #2E2F38;
    width: 40%;
}

.audit-value-cell {
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 600;
    padding: 11px 16px;
    border-bottom: 1px solid #2E2F38;
}

.audit-table tbody tr:last-child td {
    border-bottom: none;
}

.audit-table tbody tr:hover {
    background: #2A2B33;
}
/* ======================================================
DATAFRAME
====================================================== */

[data-testid="stDataFrame"]{
    background:#23242A !important;
    border-radius:18px !important;
    border:1px solid #33353F !important;
    padding:8px;
    width:100% !important;
    overflow:hidden !important;
}


/* ======================================================
DEBT TO INCOME (DTI) PROGRESS BAR
====================================================== */

.progress-container {

    width:100%;
    height:6px;
    background:#374151;
    border-radius:10px;
    overflow:hidden;
    margin-top:12px;
    margin-bottom:8px;

}


.progress-bar {

    height:100%;
    background:#22C55E;
    border-radius:10px;
    transition:width 0.4s ease;

}

/* ======================================================
FEATURE IMPACT TABLE
====================================================== */

.feature-table-card {
    width: 100%;
    max-width: 1000px;
    margin: 0 auto;
    box-sizing: border-box;
}


/* Table wrapper */

.feature-table-wrapper {
    width: 100%;
    border: 1px solid #33353F;
    border-radius: 16px;
    overflow: hidden;
    background: #23242A;
}

/* Table */

.feature-impact-table {
    width: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    background: #23242A;
}


/* Header */

.feature-impact-table thead th {
    background: #2A2B33;
    color: #8F98A8;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
    padding: 12px 14px;
    border-bottom: 1px solid #33353F;
}


/* Body */

.feature-impact-table tbody td {
    padding: 11px 14px;
    border-bottom: 1px solid #2E2F38;
    font-size: 13px;
    color: #E4E4E7;
    vertical-align: middle;
}

/* Last row */

.feature-impact-table tbody tr:last-child td {
    border-bottom: none;
}

/* Rank */

.feature-impact-table th:first-child,
.feature-impact-table td:first-child {
    width: 70px;
    text-align: center;
    color: #8F98A8;
}

/* Feature */

.feature-cell {
    font-weight: 600;
    color: #FFFFFF;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* Impact */

.impact-cell {
    width: 28%;
}

.impact-number {
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 5px;
    color: #E4E4E7;
}

/* Impact bar */

.impact-track {
    width: 100%;
    height: 5px;
    background: #33353F;
    border-radius: 10px;
    overflow: hidden;
}

.impact-bar {
    height: 100%;
    border-radius: 10px;
}

.bar-green {
    background: #22C55E;
}

.bar-red {
    background: #EF4444;
}

/* Direction */

.direction-cell {
    white-space: nowrap;
}

.direction-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 13px;
    font-weight: 600;
}

.risk-reducing {
    color: #4ADE80;
}

.risk-increasing {
    color: #F87171;
}


/* Dots */

.direction-dot {
    width: 9px;
    height: 9px;
    min-width: 9px;
    border-radius: 50%;
    display: inline-block;
}

.dot-green {
    background: #22C55E;
}

.dot-red {
    background: #EF4444;
}


/* Hover */

.feature-impact-table tbody tr:hover {
    background: #2A2B33;
}

/* ======================================================
POLICY EXPLORER — STAT CARDS
====================================================== */

.policy-stat-card {
    background: #23242A;
    border: 1px solid #33353F;
    border-radius: 16px;
    padding: 18px 20px;
    text-align: left;
}

.policy-stat-value {
    font-size: 28px;
    font-weight: 700;
    color: #FFFFFF;
}

.policy-stat-label {
    font-size: 13px;
    color: #A8B1C3;
    margin-top: 6px;
}

/* ======================================================
POLICY EXPLORER — KNOWLEDGE BASE CARDS
====================================================== */

.policy-kb-card {
    background: #23242A;
    border: 1px solid #0A93A6;
    border-bottom: none;
    border-radius: 14px 14px 0 0;
    padding: 16px 18px;
    margin-bottom: 0;
    box-sizing: border-box;
    width: 100%;
}

.policy-kb-title {
    font-size: 15px;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 6px;
}

.policy-kb-source {
    font-size: 12px;
    color: #8F98A8;
}

.policy-kb-source code {
    background: #1C1D22;
    color: #A8B1C3;
    padding: 2px 6px;
    border-radius: 4px;
}

/* ======================================================
POLICY EXPLORER — RETRIEVED EVIDENCE CARDS
====================================================== */
.policy-explorer-card {
    background: #23242A;
    border: 1px solid #0A93A6;
    border-bottom: none;
    border-radius: 14px 14px 0 0;
    padding: 18px 20px;
    margin-bottom: 0;
    box-sizing: border-box;
    width: 100%;
    transition: all 0.2s ease;
}


.policy-explorer-card:hover {
    border-color: #2AB6CC;
}

.policy-explorer-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
}

.policy-explorer-title {
    font-size: 15px;
    font-weight: 700;
    color: #FFFFFF;
}

.policy-explorer-score {
    font-size: 12.5px;
    font-weight: 600;
    color: #2AB6CC;
    background: rgba(10, 147, 166, 0.14);
    padding: 4px 10px;
    border-radius: 8px;
}

.policy-explorer-reason {
    margin-top: 10px;
    font-size: 13.5px;
    color: #A8B1C3;
    line-height: 1.6;
}

.policy-explorer-source {
    margin-top: 10px;
    font-size: 12px;
    color: #6B7280;
}

.policy-explorer-source code {
    background: #1C1D22;
    color: #8F98A8;
    padding: 2px 6px;
    border-radius: 4px;
}

/* ======================================================
POLICY EXPLORER — RANKING CHART CONTAINER
====================================================== */

.st-key-ranking_chart_card {
    background: #23242A !important;
    border: 1px solid #33353F !important;
    border-radius: 18px !important;
    padding: 16px 20px !important;
    box-sizing: border-box !important;
}

/* ======================================================
POLICY EXPLORER — EVALUATION MATRIX TABLE
====================================================== */

.matrix-table-wrapper {
    width: 100%;
    border: 1px solid #33353F;
    border-radius: 16px;
    overflow: hidden;
    background: #23242A;
}

.matrix-table {
    width: 100%;
    border-collapse: collapse;
}

.matrix-table thead th {
    background: #2A2B33;
    color: #8F98A8;
    font-size: 13px;
    font-weight: 600;
    text-align: left;
    padding: 12px 16px;
    border-bottom: 1px solid #33353F;
}

.matrix-table tbody td {
    padding: 11px 16px;
    font-size: 13px;
    border-bottom: 1px solid #2E2F38;
}

.matrix-table tbody tr:last-child td {
    border-bottom: none;
}

.matrix-table tbody tr:hover {
    background: #2A2B33;
}

.matrix-name {
    color: #FFFFFF;
    font-weight: 600;
}

.matrix-name-muted {
    color: #6B7280;
}

.matrix-score {
    color: #E4E4E7;
    font-weight: 600;
}

.matrix-status {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 13px;
    font-weight: 600;
}

.matrix-retrieved {
    color: #4ADE80;
}

.matrix-not-retrieved {
    color: #6B7280;
}

.matrix-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    display: inline-block;
}

.dot-gray {
    background: #4B4E5C;
}

/* ======================================================
EXPANDER — DARK THEME (overrides light "details" rule above)
====================================================== */
.st-key-policy_explorer_page [data-testid="stExpander"],
.st-key-policy_explorer_page [data-testid="stExpander"] > details,
.st-key-policy_explorer_page [data-testid="stExpander"] summary,
.st-key-policy_explorer_page [data-testid="stExpanderDetails"],
.st-key-policy_explorer_page div[data-testid="stExpander"] div[data-testid="stVerticalBlock"] {
    background: #1C1D22 !important;
    color: #A8B1C3 !important;
}

.st-key-policy_explorer_page [data-testid="stExpander"] {
    border: 1px solid #0A93A6 !important;
    border-top: none !important;
    border-radius: 0 0 14px 14px !important;
    margin-top: -6px !important;
    margin-bottom: 14px !important;
    overflow: hidden !important;
}

.st-key-policy_explorer_page [data-testid="stExpander"] summary {
    background: #3b3b40 !important;
    color: #8F98A8 !important;
    font-size: 12.5px !important;
    padding: 10px 14px !important;
}

.st-key-policy_explorer_page [data-testid="stExpander"] summary:hover {
    color: #C4CBDA !important;
    background: #33353F !important;
}

.st-key-policy_explorer_page [data-testid="stExpander"] summary svg {
    fill: #8F98A8 !important;
}

.st-key-policy_explorer_page [data-testid="stExpanderDetails"] {
    background: #3b3b40 !important;
    padding: 14px !important;
}

.st-key-policy_explorer_page [data-testid="stExpanderDetails"],
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] *,
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] [data-testid="stMarkdownContainer"],
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] [data-testid="stMarkdown"] {
    background: #3b3b40 !important;
}

.st-key-policy_explorer_page [data-testid="stExpanderDetails"] p,
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] li,
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] span,
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] code,
.st-key-policy_explorer_page [data-testid="stExpanderDetails"] pre {
    color: #A8B1C3 !important;
}

/* ======================================================
SAVED RESULT
====================================================== */

.sr { color: #191919; padding: 4px 2px 8px; }
.st-key-result_top .sr { padding-bottom: 22px; }
.sr h5, .sr h6, .sr p { margin: 0; padding: 0; }

.sr-head {
    display: flex; flex-wrap: wrap; gap: 16px 32px;
    justify-content: space-between; align-items: flex-start;
}
.sr-head > div:first-child { flex: 1 1 320px; }
.sr-head p { margin-top: 10px; color: #4B5563; font-size: 15px; }
.sr-status {
    display: inline-block; padding: 6px 16px; border-radius: 999px;
    font-size: 18px; font-weight: 700;
}
.sr-APPROVE { background: #E3F6E6; }
.sr-REVIEW { background: #FFF2D2; }
.sr-REJECT { background: #FBE3E3; }

.sr-facts { display: flex; flex-wrap: wrap; gap: 8px 28px; }
.sr-facts span { display: block; color: #666666; font-size: 13px; }
.sr-facts b { font-size: 18px; }

.sr-gauge { position: relative; margin: 30px 0 28px; padding-top: 30px; }
.sr-score {
    position: absolute; top: 0; font-size: 14px; white-space: nowrap;
}
.sr-score b { font-size: 17px; }
.sr-bar { position: relative; display: flex; gap: 2px; height: 26px; }
.sr-zone {
    display: flex; align-items: center; justify-content: center;
    font-size: 13px; font-weight: 600; box-sizing: border-box; overflow: hidden;
}
.sr-zone:first-child { border-radius: 8px 0 0 8px; }
.sr-zone:nth-child(3) { border-radius: 0 8px 8px 0; }
.sr-zone-APPROVE { background: #BFE9C5; }
.sr-zone-REVIEW { background: #FDE3A3; }
.sr-zone-REJECT { background: #F4BDBD; }
.sr-bar i {
    position: absolute; top: -5px; width: 4px; height: 36px;
    margin-left: -2px; border-radius: 2px; background: #191919;
    box-shadow: 0 0 0 2px #FFFFFF;
}
.sr-ticks { position: relative; height: 18px; margin-top: 4px; }
.sr-ticks span {
    position: absolute; transform: translateX(-50%);
    color: #666666; font-size: 12px;
}
.sr-ticks span:first-child { transform: none; }

.sr-columns {
    display: grid; grid-template-columns: 3fr 2fr; gap: 16px;
}
.sr-box { border: 1px solid #E5E7EB; border-radius: 12px; padding: 16px 18px; }
.sr-box h5 { font-size: 15px; font-weight: 700; margin-bottom: 10px; }

.sr-row {
    display: grid; grid-template-columns: 190px 1fr 1fr;
    align-items: center; min-height: 32px; font-size: 14px;
}
.sr-row > span { padding-right: 12px; line-height: 1.25; }
.sr-axis { min-height: 22px; color: #666666; font-size: 12px; }
.sr-left { display: flex; align-items: center; justify-content: flex-end; height: 100%; padding-right: 1px; }
.sr-right { display: flex; align-items: center; height: 100%; border-left: 1px solid #C2C2C2; }
.sr-axis .sr-left { padding-right: 8px; }
.sr-axis .sr-right { padding-left: 8px; }
.sr-row i { display: block; height: 14px; }
.sr-down { background: #0AAC23; border-radius: 4px 0 0 4px; }
.sr-up { background: #DC3C3D; border-radius: 0 4px 4px 0; }

.sr-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.sr-chip { padding: 5px 12px; border-radius: 999px; font-size: 13.5px; }
.sr-ok { background: #E3F6E6; }
.sr-warn { background: #FBE3E3; font-weight: 600; }

.sr details.sr-answers { margin-top: 16px; border-radius: 12px; padding: 0; }
.sr-answers summary { cursor: pointer; padding: 12px 18px; font-weight: 600; font-size: 15px; }
.sr-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 18px 28px; padding: 6px 18px 18px;
}
.sr-grid h6 { font-size: 13px; font-weight: 700; color: #666666; margin-bottom: 6px; }
.sr-grid p {
    display: flex; justify-content: space-between; gap: 12px;
    padding: 5px 0; border-bottom: 1px solid #F0F0F0; font-size: 13.5px;
}
.sr-grid p span { color: #666666; }
.sr-grid p b { font-weight: 600; text-align: right; }

@media (max-width: 800px) {
    .sr-columns { grid-template-columns: 1fr; }
    .sr-row { grid-template-columns: 130px 1fr 1fr; }
}

/* ======================================================
HOME
====================================================== */

.home-intro { padding: 72px 0 12px; text-align: center; }
.home-intro > span { font-weight: 600; color: #666666; }
.home-intro h1 { color: #191919; font-weight: 700; font-size: 44px; line-height: 1.15; padding: 10px 0 14px; }
.home-intro [data-testid="stHeaderActionElements"] { display: none; }
.home-intro p { font-size: 18px; color: #4B5563; }

.home-steps {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin: 56px 0 20px;
}
.home-steps > div { border: 1px solid #E5E7EB; border-radius: 12px; padding: 18px; }
.home-steps i {
    display: inline-flex; align-items: center; justify-content: center;
    width: 28px; height: 28px; margin-right: 10px; border-radius: 50%;
    background: #C73848; color: #FFFFFF; font-style: normal; font-weight: 700; font-size: 14px;
}
.home-note { text-align: center; color: #666666; font-size: 14px; }
.home-steps p { margin: 10px 0 0; color: #4B5563; font-size: 14px; }

@media (max-width: 800px) {
    .home-intro h1 { font-size: 32px; }
    .home-steps { grid-template-columns: 1fr; }
}

</style>
"""
