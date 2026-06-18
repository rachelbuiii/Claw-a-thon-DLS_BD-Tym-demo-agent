"""
BD Intelligence Agent — Streamlit UI (Dashboard Design)
Run: streamlit run app.py
"""
import os
import base64
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

def _asset_b64(filename: str) -> str | None:
    p = Path(__file__).parent / "assets" / filename
    if p.exists():
        ext = p.suffix.lstrip(".")
        mime = "svg+xml" if ext == "svg" else ext
        return f"data:image/{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
    return None

# ─── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="BD Intelligence Agent",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Skill Navigation ─────────────────────────────────────────────────────────

SKILL_GROUPS = [
    {
        "key": "research", "icon": "🔍", "label": "Research",
        "skills": [
            ("market_research", "Nghiên cứu thị trường"),
            ("competitor",      "Phân tích đối thủ"),
            ("brand_research",  "Tìm thương hiệu"),
            ("industry_trends", "Xu hướng ngành"),
        ],
    },
    {
        "key": "monitor", "icon": "📝", "label": "Monitor",
        "skills": [
            ("project_tracking",  "Theo dõi dự án"),
            ("kpi_monitoring",    "Theo dõi KPI"),
            ("merchant_tracking", "Theo dõi merchant"),
            ("progress_alert",    "Cảnh báo chậm tiến độ"),
        ],
    },
    {
        "key": "analyze", "icon": "📊", "label": "Analyze",
        "skills": [
            ("revenue_analysis",  "Phân tích doanh thu"),
            ("merchant_analysis", "Phân tích merchant"),
            ("forecast",          "Forecast"),
            ("insight",           "Insight"),
        ],
    },
    {
        "key": "execute", "icon": "✅", "label": "Execute",
        "skills": [
            ("action_plan", "Action Plan"),
            ("follow_up",   "Follow-up"),
            ("reminder",    "Reminder"),
            ("workflow",    "Workflow"),
        ],
    },
    {
        "key": "crm", "icon": "🤝", "label": "CRM & Partnership",
        "skills": [
            ("merchant_profile", "Merchant Profile"),
            ("meeting_note",     "Meeting Note"),
            ("opportunity",      "Opportunity Tracking"),
            ("next_action",      "Next Action"),
        ],
    },
]

_SKILL_META = {
    "research/market_research": (
        "Nghiên cứu thị trường",
        "Phân tích quy mô, xu hướng và cơ hội thị trường",
        "VD: Phân tích thị trường F&B Việt Nam năm nay...",
    ),
    "research/competitor": (
        "Phân tích đối thủ",
        "Đánh giá đối thủ cạnh tranh theo chiều sâu",
        "VD: Phân tích đối thủ cạnh tranh về merchant network...",
    ),
    "research/brand_research": (
        "Tìm thương hiệu",
        "Nghiên cứu thương hiệu tiềm năng để tiếp cận BD",
        "VD: Highland Coffee, Bách Hóa Xanh, Pharmacity...",
    ),
    "research/industry_trends": (
        "Xu hướng ngành",
        "Xu hướng tiêu dùng và thanh toán mới nhất",
        "VD: Xu hướng BNPL tại Đông Nam Á 2024-2025...",
    ),
    "monitor/project_tracking": (
        "Theo dõi dự án",
        "Cập nhật trạng thái và tiến độ dự án BD",
        "Mô tả tình trạng dự án hoặc upload file theo dõi...",
    ),
    "monitor/kpi_monitoring": (
        "Theo dõi KPI",
        "Giám sát KPI doanh thu và merchant theo mục tiêu",
        "Upload file KPI hoặc mô tả chỉ tiêu cần theo dõi...",
    ),
    "monitor/merchant_tracking": (
        "Theo dõi merchant",
        "Giám sát hoạt động và hiệu suất merchant",
        "VD: Merchant nào có doanh thu giảm >20% tháng này?",
    ),
    "monitor/progress_alert": (
        "Cảnh báo chậm tiến độ",
        "Phát hiện sớm rủi ro và chậm trễ trong pipeline",
        "Upload file kế hoạch hoặc mô tả tình trạng pipeline...",
    ),
    "analyze/revenue_analysis": (
        "Phân tích doanh thu",
        "Phân tích TPV, GD theo kênh thanh toán và xu hướng",
        "Upload file báo cáo → nhập câu hỏi phân tích...",
    ),
    "analyze/merchant_analysis": (
        "Phân tích merchant",
        "Đánh giá portfolio merchant và phân khúc hiệu suất",
        "VD: Top merchant theo TPV, ngành nào tăng trưởng nhất...",
    ),
    "analyze/forecast": (
        "Forecast",
        "Dự báo doanh thu và tăng trưởng merchant",
        "VD: Dự báo TPV Q4 dựa trên trend Q1-Q3...",
    ),
    "analyze/insight": (
        "Insight",
        "Khai thác insight chiến lược từ dữ liệu kinh doanh",
        "VD: Insight hành vi thanh toán cuối tuần vs ngày thường...",
    ),
    "execute/action_plan": (
        "Action Plan",
        "Xây dựng kế hoạch hành động BD chi tiết",
        "VD: Lập action plan onboard 10 merchant F&B trong Q4...",
    ),
    "execute/follow_up": (
        "Follow-up",
        "Soạn nội dung follow-up sau cuộc gặp / demo",
        "VD: Soạn email follow-up sau buổi demo với Pharmacity...",
    ),
    "execute/reminder": (
        "Reminder",
        "Ghi nhớ và lên lịch nhắc nhở công việc BD",
        "VD: Nhắc hợp đồng gia hạn với The Coffee House ngày 15/1...",
    ),
    "execute/workflow": (
        "Workflow",
        "Thiết kế quy trình BD chuẩn từ lead đến close",
        "VD: Quy trình onboard merchant từ prospect đến go-live...",
    ),
    "crm/merchant_profile": (
        "Merchant Profile",
        "Tạo hồ sơ merchant chuẩn để lưu trữ và chia sẻ",
        "VD: Tạo profile cho Bách Hóa Xanh — quy mô, sản phẩm, contact...",
    ),
    "crm/meeting_note": (
        "Meeting Note",
        "Ghi chú cuộc họp theo cấu trúc chuẩn BD",
        "Mô tả nội dung cuộc họp hoặc dán ghi chú thô vào đây...",
    ),
    "crm/opportunity": (
        "Opportunity Tracking",
        "Theo dõi cơ hội hợp tác trong pipeline BD",
        "VD: Liệt kê và đánh giá các deal đang trong pipeline Q4...",
    ),
    "crm/next_action": (
        "Next Action",
        "Xác định bước hành động tiếp theo cho từng deal",
        "VD: Next action cho deal với Vinmart sau khi gửi proposal...",
    ),
}


def _skill_meta(key):
    if key and key in _SKILL_META:
        return _SKILL_META[key]
    return (
        "BD Intelligence Agent",
        "Tìm kiếm & phân tích thông tin cho Business Development",
        "Nhập câu hỏi hoặc tên thương hiệu...",
    )


# ─── Research Overview Dashboard ─────────────────────────────────────────────

def _navigate_skill(full_key: str):
    st.session_state.current_skill = full_key
    st.session_state.current_group = full_key.split("/")[0]
    st.session_state.messages = []
    st.session_state.uploaded_files = {}
    for _k in ("col_source", "col_status", "col_error"):
        st.session_state.pop(_k, None)
    st.rerun()


def _render_research_overview():
    # ── KPI cards ────────────────────────────────────────────────────────────
    st.markdown("""
<style>
.rdb-kpi-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:14px}
.rdb-kpi{background:#fff;border-radius:12px;border:0.5px solid #e0e4ef;padding:16px}
.rdb-kpi-top{display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:10px}
.rdb-kpi-label{font-size:12px;color:#9aa5c4;font-weight:400}
.rdb-kpi-ico{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center}
.rdb-kpi-num{font-size:28px;font-weight:600;color:#1a1d2e;line-height:1.1;margin-bottom:5px}
.rdb-kpi-delta{font-size:12px}
.rdb-panel{background:#fff;border-radius:12px;border:0.5px solid #e0e4ef;padding:16px}
.rdb-panel-title{font-size:14px;font-weight:500;color:#1a1d2e;margin-bottom:2px}
.rdb-panel-sub{font-size:11px;color:#aaa;margin-bottom:14px}
.rdb-skill-row{display:flex;align-items:flex-start;gap:10px;padding:9px 0;
               border-bottom:0.5px solid #f0f2f8}
.rdb-skill-row:last-child{border-bottom:none;padding-bottom:0}
.rdb-ski-ico{width:30px;height:30px;border-radius:7px;display:flex;align-items:center;
             justify-content:center;flex-shrink:0;margin-top:1px}
.rdb-ski-name{font-size:13px;font-weight:500;color:#1a1d2e;margin-bottom:2px}
.rdb-ski-desc{font-size:11px;color:#9aa5c4;line-height:1.4}
.rdb-src-tag{display:inline-block;font-size:10px;padding:2px 6px;border-radius:4px;
             background:#f0f2f8;color:#9aa5c4;margin:3px 2px 0 0}
.rdb-leg-row{display:flex;align-items:center;gap:7px;padding:6px 0;
             border-bottom:0.5px solid #f0f2f8;font-size:12px;color:#1a1d2e}
.rdb-leg-row:last-child{border-bottom:none}
.rdb-leg-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.rdb-qp-item{display:flex;align-items:center;gap:8px;padding:8px 0;
             border-bottom:0.5px solid #f0f2f8}
.rdb-qp-item:last-child{border-bottom:none}
.rdb-qp-dot{width:7px;height:7px;border-radius:50%;flex-shrink:0}
.rdb-qp-text{font-size:12px;color:#1a1d2e;flex:1;line-height:1.4}
.rdb-qp-badge{font-size:10px;padding:2px 8px;border-radius:4px;flex-shrink:0;white-space:nowrap}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] {
    background: white !important;
    border-radius: 12px !important;
    border: 0.5px solid #e0e4ef !important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] > div {
    padding: 6px 14px 14px !important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] .stButton > button {
    font-size: 11px !important;
    padding: 4px 12px !important;
    border-radius: 6px !important;
    color: #3d5af1 !important;
    border: 0.5px solid #c8d0f5 !important;
    background: transparent !important;
    margin-top: 4px !important;
    width: auto !important;
    box-shadow: none !important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] .stButton > button:hover {
    background: #f0f2ff !important;
}
</style>""", unsafe_allow_html=True)
    st.markdown("""<div class="rdb-kpi-row">
  <div class="rdb-kpi">
    <div class="rdb-kpi-top">
      <span class="rdb-kpi-label">Công cụ nghiên cứu</span>
      <div class="rdb-kpi-ico" style="background:#E6F1FB">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#185FA5"
             stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="8"/>
          <line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
      </div>
    </div>
    <div class="rdb-kpi-num">4</div>
    <div class="rdb-kpi-delta" style="color:#185FA5">Thị trường · Thương hiệu · Đối thủ · Xu hướng</div>
  </div>
  <div class="rdb-kpi">
    <div class="rdb-kpi-top">
      <span class="rdb-kpi-label">Nguồn dữ liệu</span>
      <div class="rdb-kpi-ico" style="background:#E1F5EE">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#0F6E56"
             stroke-width="2" stroke-linecap="round">
          <ellipse cx="12" cy="5" rx="9" ry="3"/>
          <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/>
          <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>
      </div>
    </div>
    <div class="rdb-kpi-num">11</div>
    <div class="rdb-kpi-delta" style="color:#0F6E56">8 thị trường · 3 thương hiệu</div>
  </div>
  <div class="rdb-kpi">
    <div class="rdb-kpi-top">
      <span class="rdb-kpi-label">Quick prompts</span>
      <div class="rdb-kpi-ico" style="background:#FAEEDA">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#BA7517"
             stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <polyline points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
      </div>
    </div>
    <div class="rdb-kpi-num">4</div>
    <div class="rdb-kpi-delta" style="color:#BA7517">Template sẵn có · Bấm để dùng ngay</div>
  </div>
  <div class="rdb-kpi">
    <div class="rdb-kpi-top">
      <span class="rdb-kpi-label">Đối thủ Zalopay</span>
      <div class="rdb-kpi-ico" style="background:#FCEBEB">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#A32D2D"
             stroke-width="2" stroke-linecap="round">
          <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
          <line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
      </div>
    </div>
    <div class="rdb-kpi-num">4</div>
    <div class="rdb-kpi-delta" style="color:#A32D2D">Đối thủ cạnh tranh</div>
  </div>
</div>
""", unsafe_allow_html=True)

    # ── 3 panels ─────────────────────────────────────────────────────────────
    col_left, col_center, col_right = st.columns([2, 1.2, 1.4])

    _skills_info = [
        ("research/market_research", "Nghiên cứu thị trường",
         "Quy mô, tăng trưởng, players — CafeF, VietnamBiz, Q&Me",
         "#E6F1FB", "#185FA5",
         ("chart-bar", ["CafeF", "VietnamBiz", "Q&Me", "iPOS"]),
        ),
        ("research/brand_research", "Nghiên cứu thương hiệu",
         "Báo cáo 10 điểm — ShopeeFood, GrabFood, Google Maps",
         "#EEEDFE", "#534AB7",
         ("building-store", ["ShopeeFood", "GrabFood", "Google Maps"]),
        ),
        ("research/competitor", "Phân tích đối thủ",
         "So sánh Zalopay vs đối thủ cạnh tranh — website, báo chí",
         "#FAECE7", "#993C1D",
         ("sword", ["Website", "LinkedIn", "CafeBiz"]),
        ),
        ("research/industry_trends", "Xu hướng ngành",
         "Xu hướng 2025-2026 — Brands Vietnam, Q&Me, iPOS",
         "#E1F5EE", "#0F6E56",
         ("trending-up", ["Brands Vietnam", "Q&Me", "iPOS"]),
        ),
    ]

    _svg_icons = {
        "chart-bar": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
            'stroke="{c}" stroke-width="2" stroke-linecap="round">'
            '<line x1="18" y1="20" x2="18" y2="10"/>'
            '<line x1="12" y1="20" x2="12" y2="4"/>'
            '<line x1="6" y1="20" x2="6" y2="14"/>'
            '<line x1="2" y1="20" x2="22" y2="20"/></svg>'
        ),
        "building-store": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
            'stroke="{c}" stroke-width="2" stroke-linecap="round">'
            '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
            '<polyline points="9 22 9 12 15 12 15 22"/></svg>'
        ),
        "sword": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
            'stroke="{c}" stroke-width="2" stroke-linecap="round">'
            '<polyline points="14.5 17.5 3 6 3 3 6 3 17.5 14.5"/>'
            '<line x1="13" y1="19" x2="19" y2="13"/>'
            '<line x1="16" y1="16" x2="20" y2="20"/>'
            '<line x1="19" y1="21" x2="21" y2="19"/></svg>'
        ),
        "trending-up": (
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
            'stroke="{c}" stroke-width="2" stroke-linecap="round">'
            '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/>'
            '<polyline points="17 6 23 6 23 12"/></svg>'
        ),
    }

    with col_left:
        st.markdown('<div class="rdb-panel-title" style="padding-top:4px">4 công cụ nghiên cứu</div>'
                    '<div class="rdb-panel-sub">Chọn loại nghiên cứu phù hợp</div>',
                    unsafe_allow_html=True)
        for full_key, name, desc, bg, fg, (icon_key, sources) in _skills_info:
            icon_svg = _svg_icons.get(icon_key, "").replace("{c}", fg)
            src_tags = "".join(
                f'<span class="rdb-src-tag">{s}</span>' for s in sources
            )
            st.markdown(f"""
<div class="rdb-skill-row">
  <div class="rdb-ski-ico" style="background:{bg}">{icon_svg}</div>
  <div style="flex:1;min-width:0">
    <div class="rdb-ski-name">{name}</div>
    <div class="rdb-ski-desc">{desc}</div>
    <div>{src_tags}</div>
  </div>
</div>""", unsafe_allow_html=True)
            _btn_key = f"rdb_start_{full_key.replace('/', '_')}"
            if st.button("Bắt đầu →", key=_btn_key, use_container_width=False):
                _navigate_skill(full_key)

    with col_center:
        st.markdown("""
<div class="rdb-panel">
  <div class="rdb-panel-title">Phân bổ nguồn dữ liệu</div>
  <div class="rdb-panel-sub">11 nguồn theo nhóm</div>
  <div style="display:flex;justify-content:center;margin:8px 0 12px">
    <svg width="120" height="120" viewBox="0 0 120 120">
      <circle cx="60" cy="60" r="42" fill="none" stroke="#e0e4ef" stroke-width="16"/>
      <circle cx="60" cy="60" r="42" fill="none" stroke="#378ADD" stroke-width="16"
              stroke-dasharray="95 169" stroke-dashoffset="0"
              transform="rotate(-90 60 60)"/>
      <circle cx="60" cy="60" r="42" fill="none" stroke="#1D9E75" stroke-width="16"
              stroke-dasharray="55 169" stroke-dashoffset="-95"
              transform="rotate(-90 60 60)"/>
      <circle cx="60" cy="60" r="42" fill="none" stroke="#7F77DD" stroke-width="16"
              stroke-dasharray="36 169" stroke-dashoffset="-150"
              transform="rotate(-90 60 60)"/>
      <circle cx="60" cy="60" r="42" fill="none" stroke="#D85A30" stroke-width="16"
              stroke-dasharray="19 169" stroke-dashoffset="-186"
              transform="rotate(-90 60 60)"/>
      <text x="60" y="55" text-anchor="middle" font-size="18" font-weight="600"
            fill="#1a1d2e">11</text>
      <text x="60" y="70" text-anchor="middle" font-size="10" fill="#9aa5c4">nguồn</text>
    </svg>
  </div>
  <div class="rdb-leg-row">
    <div class="rdb-leg-dot" style="background:#378ADD"></div>
    <span style="flex:1">Báo chí thị trường</span>
    <span style="color:#9aa5c4;font-size:11px">4</span>
  </div>
  <div class="rdb-leg-row">
    <div class="rdb-leg-dot" style="background:#1D9E75"></div>
    <span style="flex:1">Báo cáo ngành</span>
    <span style="color:#9aa5c4;font-size:11px">3</span>
  </div>
  <div class="rdb-leg-row">
    <div class="rdb-leg-dot" style="background:#7F77DD"></div>
    <span style="flex:1">Thương hiệu / F&amp;B</span>
    <span style="color:#9aa5c4;font-size:11px">3</span>
  </div>
  <div class="rdb-leg-row">
    <div class="rdb-leg-dot" style="background:#D85A30"></div>
    <span style="flex:1">Đối thủ Zalopay</span>
    <span style="color:#9aa5c4;font-size:11px">1</span>
  </div>
</div>
""", unsafe_allow_html=True)

    with col_right:
        _quick_prompts = [
            ("research/brand_research",    "Nghiên cứu thương hiệu [Tên]",                 "#534AB7", "#EEEDFE", "Thương hiệu"),
            ("research/market_research",   "Phân tích thị trường [Ngành] 2025",             "#185FA5", "#E6F1FB", "Thị trường"),
            ("research/competitor",        "So sánh đối thủ cạnh tranh với Zalopay",         "#993C1D", "#FAECE7", "Đối thủ"),
            ("research/industry_trends",   "Xu hướng thanh toán số ngành [Ngành] 2025",     "#0F6E56", "#E1F5EE", "Xu hướng"),
        ]
        st.markdown('<div class="rdb-panel-title" style="padding-top:4px">Quick prompts</div>'
                    '<div class="rdb-panel-sub">Bấm để bắt đầu ngay</div>',
                    unsafe_allow_html=True)
        for full_key, label, fg, bg, tag in _quick_prompts:
            st.markdown(f"""
<div class="rdb-qp-item">
  <div class="rdb-qp-dot" style="background:{fg}"></div>
  <span class="rdb-qp-text">{label}</span>
  <span class="rdb-qp-badge" style="background:{bg};color:{fg}">{tag}</span>
</div>""", unsafe_allow_html=True)
            _qp_key = f"rdb_qp_{full_key.replace('/', '_')}"
            if st.button("→", key=_qp_key):
                _navigate_skill(full_key)
        st.markdown(
            '<div style="margin-top:10px;border-top:0.5px solid #f0f2f8;padding-top:10px;'
            'font-size:11px;color:#ccc;">Chưa có lịch sử nghiên cứu</div>',
            unsafe_allow_html=True,
        )


# ─── Shared Overview Helpers ──────────────────────────────────────────────────

_OV_CSS = """<style>
.rdb-kpi-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:14px}
.rdb-kpi{background:#fff;border-radius:12px;border:0.5px solid #e0e4ef;padding:16px}
.rdb-kpi-top{display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:10px}
.rdb-kpi-label{font-size:12px;color:#9aa5c4;font-weight:400}
.rdb-kpi-ico{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center}
.rdb-kpi-num{font-size:28px;font-weight:600;color:#1a1d2e;line-height:1.1;margin-bottom:5px}
.rdb-kpi-delta{font-size:12px}
.rdb-panel-title{font-size:14px;font-weight:500;color:#1a1d2e;margin-bottom:2px}
.rdb-panel-sub{font-size:11px;color:#aaa;margin-bottom:14px}
.rdb-skill-row{display:flex;align-items:flex-start;gap:10px;padding:9px 0;
               border-bottom:0.5px solid #f0f2f8}
.rdb-skill-row:last-child{border-bottom:none;padding-bottom:0}
.rdb-ski-ico{width:30px;height:30px;border-radius:7px;display:flex;align-items:center;
             justify-content:center;flex-shrink:0;margin-top:1px}
.rdb-ski-name{font-size:13px;font-weight:500;color:#1a1d2e;margin-bottom:2px}
.rdb-ski-desc{font-size:11px;color:#9aa5c4;line-height:1.4}
.rdb-src-tag{display:inline-block;font-size:10px;padding:2px 6px;border-radius:4px;
             background:#f0f2f8;color:#9aa5c4;margin:3px 2px 0 0}
.rdb-leg-row{display:flex;align-items:center;gap:7px;padding:6px 0;
             border-bottom:0.5px solid #f0f2f8;font-size:12px;color:#1a1d2e}
.rdb-leg-row:last-child{border-bottom:none}
.rdb-leg-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0}
.rdb-qp-item{display:flex;align-items:center;gap:8px;padding:8px 0;
             border-bottom:0.5px solid #f0f2f8}
.rdb-qp-item:last-child{border-bottom:none}
.rdb-qp-dot{width:7px;height:7px;border-radius:50%;flex-shrink:0}
.rdb-qp-text{font-size:12px;color:#1a1d2e;flex:1;line-height:1.4}
.rdb-qp-badge{font-size:10px;padding:2px 8px;border-radius:4px;flex-shrink:0;white-space:nowrap}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] {
    background: white !important; border-radius: 12px !important;
    border: 0.5px solid #e0e4ef !important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] > div {
    padding: 6px 14px 14px !important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] .stButton > button {
    font-size: 11px !important; padding: 4px 12px !important;
    border-radius: 6px !important; color: #3d5af1 !important;
    border: 0.5px solid #c8d0f5 !important; background: transparent !important;
    margin-top: 4px !important; width: auto !important; box-shadow: none !important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] .stButton > button:hover {
    background: #f0f2ff !important;
}
</style>"""

_OV_ICONS = {
    "clipboard": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
        '<rect x="8" y="2" width="8" height="4" rx="1" ry="1"/></svg>'
    ),
    "target": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<circle cx="12" cy="12" r="6"/>'
        '<circle cx="12" cy="12" r="2"/></svg>'
    ),
    "users": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M23 21v-2a4 4 0 0 0-3-3.87"/>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
    ),
    "alert-triangle": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/>'
        '<line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
    ),
    "chart-bar": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<line x1="18" y1="20" x2="18" y2="10"/>'
        '<line x1="12" y1="20" x2="12" y2="4"/>'
        '<line x1="6" y1="20" x2="6" y2="14"/>'
        '<line x1="2" y1="20" x2="22" y2="20"/></svg>'
    ),
    "trending-up": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/>'
        '<polyline points="17 6 23 6 23 12"/></svg>'
    ),
    "lightning": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<polyline points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>'
    ),
    "mail": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>'
        '<polyline points="22,6 12,13 2,6"/></svg>'
    ),
    "calendar": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>'
        '<line x1="16" y1="2" x2="16" y2="6"/>'
        '<line x1="8" y1="2" x2="8" y2="6"/>'
        '<line x1="3" y1="10" x2="21" y2="10"/></svg>'
    ),
    "git-branch": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<line x1="6" y1="3" x2="6" y2="15"/>'
        '<circle cx="18" cy="6" r="3"/>'
        '<circle cx="6" cy="18" r="3"/>'
        '<path d="M18 9a9 9 0 0 1-9 9"/></svg>'
    ),
    "user": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/></svg>'
    ),
    "message-square": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
    ),
    "arrow-right": (
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" '
        'stroke="{c}" stroke-width="2" stroke-linecap="round">'
        '<line x1="5" y1="12" x2="19" y2="12"/>'
        '<polyline points="12 5 19 12 12 19"/></svg>'
    ),
}


def _render_overview_panels(left_title, left_sub, skills_info,
                             donut_html, right_title, quick_prompts):
    col_left, col_center, col_right = st.columns([2, 1.2, 1.4])

    with col_left:
        st.markdown(
            f'<div class="rdb-panel-title" style="padding-top:4px">{left_title}</div>'
            f'<div class="rdb-panel-sub">{left_sub}</div>',
            unsafe_allow_html=True,
        )
        for full_key, name, desc, bg, fg, icon_key, sources in skills_info:
            icon_svg = _OV_ICONS.get(icon_key, "").replace("{c}", fg)
            src_tags = "".join(
                f'<span class="rdb-src-tag">{s}</span>' for s in sources
            )
            st.markdown(f"""
<div class="rdb-skill-row">
  <div class="rdb-ski-ico" style="background:{bg}">{icon_svg}</div>
  <div style="flex:1;min-width:0">
    <div class="rdb-ski-name">{name}</div>
    <div class="rdb-ski-desc">{desc}</div>
    <div>{src_tags}</div>
  </div>
</div>""", unsafe_allow_html=True)
            if st.button("Bắt đầu →",
                         key=f"rdb_start_{full_key.replace('/', '_')}",
                         use_container_width=False):
                _navigate_skill(full_key)

    with col_center:
        st.markdown(donut_html, unsafe_allow_html=True)

    with col_right:
        st.markdown(
            f'<div class="rdb-panel-title" style="padding-top:4px">{right_title}</div>'
            f'<div class="rdb-panel-sub">Bắt đầu ngay bằng 1 click</div>',
            unsafe_allow_html=True,
        )
        for full_key, label, fg, bg, tag in quick_prompts:
            st.markdown(f"""
<div class="rdb-qp-item">
  <div class="rdb-qp-dot" style="background:{fg}"></div>
  <span class="rdb-qp-text">{label}</span>
  <span class="rdb-qp-badge" style="background:{bg};color:{fg}">{tag}</span>
</div>""", unsafe_allow_html=True)
            if st.button("→", key=f"rdb_qp_{full_key.replace('/', '_')}"):
                _navigate_skill(full_key)
        st.markdown(
            '<div style="margin-top:10px;border-top:0.5px solid #f0f2f8;padding-top:10px;'
            'font-size:11px;color:#ccc;">Chưa có lịch sử</div>',
            unsafe_allow_html=True,
        )


# ─── Google Sheets Helpers ────────────────────────────────────────────────────

def _parse_sheet_id(url: str):
    import re
    m = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", url)
    return m.group(1) if m else None


def _fetch_gsheet_sheets(sheet_id: str):
    """Download xlsx export and extract sheet names via openpyxl."""
    import requests, io, openpyxl
    try:
        url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=xlsx"
        r = requests.get(
            url, timeout=25, allow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        r.raise_for_status()
        wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=True, data_only=True)
        return [{"name": name, "gid": name} for name in wb.sheetnames]
    except Exception:
        return []


def _fetch_gsheet_csv(sheet_id: str, sheet_name: str):
    """Fetch sheet as CSV bytes using sheet name via gviz endpoint."""
    import requests, urllib.parse
    try:
        url = (
            f"https://docs.google.com/spreadsheets/d/{sheet_id}"
            f"/gviz/tq?tqx=out:csv&sheet={urllib.parse.quote(sheet_name)}"
        )
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        return r.content
    except Exception:
        return None


# ─── Monitor Overview ─────────────────────────────────────────────────────────

def _render_monitor_overview():
    # ── Google Sheets Live Connector (top) ───────────────────────────────────
    st.markdown(_OV_CSS + """
<div style="background:white;border-radius:12px;border:0.5px solid #e0e4ef;
            padding:14px 18px;margin-bottom:10px;">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:3px">
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#185FA5"
         stroke-width="2" stroke-linecap="round">
      <rect x="3" y="3" width="18" height="18" rx="2"/>
      <line x1="3" y1="9" x2="21" y2="9"/>
      <line x1="9" y1="21" x2="9" y2="9"/>
    </svg>
    <span style="font-size:14px;font-weight:500;color:#1a1d2e">Kết nối Google Sheets</span>
    <span style="font-size:10px;background:#E6F1FB;color:#185FA5;padding:2px 8px;
                 border-radius:4px;margin-left:2px;font-weight:500">Live</span>
  </div>
  <div style="font-size:11px;color:#9aa5c4">
    Nhập link → chọn sheet → lọc trường → agent tự vẽ biểu đồ phù hợp
  </div>
</div>
""", unsafe_allow_html=True)

    _gu_col, _gb_col = st.columns([5, 1])
    with _gu_col:
        _gs_url_val = st.text_input(
            "gs_url_input",
            value=st.session_state.get("gs_url", ""),
            placeholder="https://docs.google.com/spreadsheets/d/...",
            label_visibility="collapsed",
        )
    with _gb_col:
        if st.button("Kết nối", key="gs_connect_btn", use_container_width=True):
            _sid = _parse_sheet_id(_gs_url_val)
            if _sid:
                with st.spinner("Đang tải danh sách sheet..."):
                    _sl = _fetch_gsheet_sheets(_sid)
                if _sl:
                    st.session_state.gs_url = _gs_url_val
                    st.session_state.gs_sheet_id = _sid
                    st.session_state.gs_sheets = _sl
                    st.session_state.pop("gs_df_bytes", None)
                    st.rerun()
                else:
                    st.error("Không tải được sheet. Kiểm tra sheet có được chia sẻ công khai không.")
            else:
                st.error("URL không hợp lệ. Vui lòng dán đúng link Google Sheets.")

    _gs_sheets_list = st.session_state.get("gs_sheets", [])
    if _gs_sheets_list:
        _gs1, _gs2 = st.columns([3, 2])
        with _gs1:
            _gs_names = [s["name"] for s in _gs_sheets_list]
            _gs_sel_name = st.selectbox("Chọn sheet", _gs_names, key="gs_sheet_sel")
            _gs_sel = next(s for s in _gs_sheets_list if s["name"] == _gs_sel_name)
        with _gs2:
            if st.button("Tải dữ liệu", key="gs_load_btn", use_container_width=True):
                with st.spinner(f"Đang tải '{_gs_sel_name}'..."):
                    _raw = _fetch_gsheet_csv(
                        st.session_state.gs_sheet_id, _gs_sel["gid"]
                    )
                if _raw:
                    st.session_state.gs_df_bytes = _raw
                    st.session_state.gs_active_name = _gs_sel_name
                    st.rerun()
                else:
                    st.error("Không tải được dữ liệu. Sheet có thể chưa được chia sẻ công khai.")

    _gs_raw = st.session_state.get("gs_df_bytes")
    if _gs_raw:
        import io, pandas as pd
        try:
            _gs_df = pd.read_csv(io.BytesIO(_gs_raw))
        except Exception:
            _gs_df = None
        if _gs_df is not None:
            _gs_aname = st.session_state.get("gs_active_name", "sheet")
            st.success(
                f"✅ **{_gs_aname}** — {len(_gs_df):,} dòng · {len(_gs_df.columns)} cột"
            )
            _all_cols = list(_gs_df.columns)
            _gs_sel_cols = st.multiselect(
                "Chọn trường cần phân tích",
                _all_cols,
                default=_all_cols[:min(6, len(_all_cols))],
                key="gs_cols_sel",
            )
            if st.button(
                "Phân tích & Vẽ biểu đồ →",
                key="gs_analyze_btn",
                type="primary",
            ):
                if _gs_sel_cols:
                    _fname = f"{_gs_aname.replace(' ', '_')}.csv"
                    _csv_bytes = _gs_df[_gs_sel_cols].to_csv(index=False).encode("utf-8")
                    # Navigate manually so uploaded_files is NOT wiped
                    st.session_state.current_skill = "monitor/kpi_monitoring"
                    st.session_state.current_group = "monitor"
                    st.session_state.messages = []
                    for _k in ("col_source", "col_status", "col_error"):
                        st.session_state.pop(_k, None)
                    st.session_state.uploaded_files = {_fname: _csv_bytes}
                    cols_label = ", ".join(_gs_sel_cols[:4])
                    if len(_gs_sel_cols) > 4:
                        cols_label += f" và {len(_gs_sel_cols) - 4} trường khác"
                    st.session_state.gs_pending_prompt = (
                        f"Hãy phân tích dữ liệu file '{_fname}' ({len(_gs_df):,} dòng, "
                        f"các trường: {cols_label}). "
                        f"Vẽ biểu đồ phù hợp để thể hiện xu hướng, phân bố và so sánh."
                    )
                    st.rerun()

    # ── Header + skill tabs ───────────────────────────────────────────────────
    st.markdown("""<style>
.mn-lbl{font-size:10px;font-weight:700;color:#9aa5c4;text-transform:uppercase;letter-spacing:1px}
.mn-big{font-size:26px;font-weight:700;color:#1a1d2e;line-height:1.1}
.mn-sub{font-size:11px;color:#9aa5c4}
.mn-dot{width:9px;height:9px;border-radius:50%;display:inline-block;flex-shrink:0}
.mn-tab{display:inline-flex;align-items:center;gap:6px;padding:4px 12px;border-radius:20px;
        font-size:11px;font-weight:600;cursor:pointer;border:1px solid transparent}
.mn-kpi-card{background:white;border:0.5px solid #e0e4ef;border-radius:12px;padding:14px 16px}
.mn-kpi-lbl{font-size:10px;font-weight:600;color:#9aa5c4;text-transform:uppercase;letter-spacing:.8px;margin-bottom:6px}
.mn-kpi-num{font-size:28px;font-weight:700;color:#1a1d2e;line-height:1}
.mn-kpi-spark{margin-top:8px}
.mn-queue-row{display:flex;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid #f3f4f8}
.mn-queue-row:last-child{border-bottom:none}
.mn-queue-name{font-size:12px;color:#2d3142;font-weight:500;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mn-track{height:4px;background:#f0f2f8;border-radius:2px;flex:1}
.mn-bar{height:4px;border-radius:2px}
.mn-alert-row{display:flex;align-items:flex-start;gap:8px;padding:7px 0;border-bottom:1px solid #f3f4f8}
.mn-alert-row:last-child{border-bottom:none}
.mn-alert-title{font-size:12px;color:#2d3142;font-weight:500;line-height:1.3}
.mn-alert-sub{font-size:10px;color:#9aa5c4;margin-top:1px}
</style>
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
  <div>
    <div style="font-size:20px;font-weight:700;color:#1a1d2e">Monitor Intelligence</div>
    <div style="font-size:13px;color:#9aa5c4;margin-top:2px">Giám sát real-time · Dự án · KPI · Merchant · Cảnh báo</div>
  </div>
  <div style="display:flex;gap:8px;flex-wrap:wrap">
    <span class="mn-tab" style="background:#EBF2FF;color:#185FA5;border-color:#c6d9f7">
      <span class="mn-dot" style="background:#378ADD"></span>PROJECT
    </span>
    <span class="mn-tab" style="background:#E1F5EE;color:#0F6E56;border-color:#b5e0d0">
      <span class="mn-dot" style="background:#1D9E75"></span>KPI
    </span>
    <span class="mn-tab" style="background:#FAEEDA;color:#BA7517;border-color:#f0d09a">
      <span class="mn-dot" style="background:#D89115"></span>MERCHANT
    </span>
    <span class="mn-tab" style="background:#FCEBEB;color:#A32D2D;border-color:#f0baba">
      <span class="mn-dot" style="background:#D85A30"></span>ALERT
    </span>
  </div>
</div>""", unsafe_allow_html=True)

    # ── KPI metric row ────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    _kpi_spark = lambda color, vals: f"""<svg viewBox="0 0 80 24" style="width:80px;height:24px;display:block">
  <polyline points="{vals}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
</svg>"""
    with k1:
        st.markdown(f"""<div class="mn-kpi-card">
  <div class="mn-kpi-lbl">Projects</div>
  <div style="display:flex;align-items:baseline;gap:8px">
    <div class="mn-kpi-num">12</div>
    <span style="font-size:11px;color:#2ECC71;font-weight:600">↑ +3</span>
  </div>
  <div class="mn-kpi-spark">{_kpi_spark("#378ADD","0,18 13,14 27,16 40,10 53,12 67,6 80,8")}</div>
</div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="mn-kpi-card">
  <div class="mn-kpi-lbl">KPIs Active</div>
  <div style="display:flex;align-items:baseline;gap:8px">
    <div class="mn-kpi-num">48</div>
    <span style="font-size:11px;color:#2ECC71;font-weight:600">↑ +6</span>
  </div>
  <div class="mn-kpi-spark">{_kpi_spark("#1D9E75","0,20 13,16 27,18 40,12 53,9 67,11 80,7")}</div>
</div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="mn-kpi-card">
  <div class="mn-kpi-lbl">Merchants</div>
  <div style="display:flex;align-items:baseline;gap:8px">
    <div class="mn-kpi-num">286</div>
    <span style="font-size:11px;color:#2ECC71;font-weight:600">↑ +12</span>
  </div>
  <div class="mn-kpi-spark">{_kpi_spark("#D89115","0,16 13,14 27,12 40,15 53,10 67,8 80,6")}</div>
</div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="mn-kpi-card">
  <div class="mn-kpi-lbl">Alerts</div>
  <div style="display:flex;align-items:baseline;gap:8px">
    <div class="mn-kpi-num">5</div>
    <span style="font-size:11px;color:#E74C3C;font-weight:600">↓ cần xử lý</span>
  </div>
  <div class="mn-kpi-spark">{_kpi_spark("#D85A30","0,8 13,10 27,6 40,12 53,16 67,14 80,18")}</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Row 2: Gauge (left) | Project Queue (right) ───────────────────────────
    g_col, q_col = st.columns([1, 1.1])

    with g_col:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
  <span class="mn-lbl">Pipeline Progress</span>
  <div style="display:flex;gap:6px">
    <span style="font-size:10px;font-weight:600;color:#378ADD;background:#EBF2FF;padding:2px 8px;border-radius:10px">DATA</span>
    <span style="font-size:10px;font-weight:600;color:#1D9E75;background:#E1F5EE;padding:2px 8px;border-radius:10px">KPI</span>
    <span style="font-size:10px;font-weight:600;color:#BA7517;background:#FAEEDA;padding:2px 8px;border-radius:10px">SYNC</span>
  </div>
</div>
<div style="display:flex;justify-content:center;margin:6px 0 10px">
  <svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg" style="width:180px;height:180px">
    <defs>
      <linearGradient id="mn-gauge-g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#378ADD"/>
        <stop offset="100%" stop-color="#2ECC71"/>
      </linearGradient>
    </defs>
    <circle cx="100" cy="100" r="78" fill="none" stroke="#eef1f8" stroke-width="18"/>
    <circle cx="100" cy="100" r="78" fill="none" stroke="url(#mn-gauge-g)" stroke-width="18"
            stroke-dasharray="363 490" stroke-linecap="round" transform="rotate(-90 100 100)"/>
    <text x="100" y="92" text-anchor="middle" font-size="36" font-weight="700" fill="#1a1d2e">74%</text>
    <text x="100" y="112" text-anchor="middle" font-size="11" fill="#9aa5c4" letter-spacing="1">PIPELINE HEALTH</text>
  </svg>
</div>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;text-align:center">
  <div style="background:#f7f8fc;border-radius:8px;padding:8px 4px">
    <div style="font-size:18px;font-weight:700;color:#378ADD">12</div>
    <div style="font-size:9px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.5px">PROJECTS</div>
  </div>
  <div style="background:#f7f8fc;border-radius:8px;padding:8px 4px">
    <div style="font-size:18px;font-weight:700;color:#1D9E75">286</div>
    <div style="font-size:9px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.5px">MERCHANTS</div>
  </div>
  <div style="background:#f7f8fc;border-radius:8px;padding:8px 4px">
    <div style="font-size:18px;font-weight:700;color:#D85A30">5</div>
    <div style="font-size:9px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.5px">ALERTS</div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Xem Pipeline →", key="mn_b_gauge", use_container_width=True):
            _navigate_skill("monitor/project_tracking")

    with q_col:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
  <span class="mn-lbl">Project Queue</span>
  <div style="display:flex;gap:16px">
    <span style="font-size:9px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.8px">STATUS</span>
    <span style="font-size:9px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.8px">TIMELINE</span>
  </div>
</div>
<div class="mn-queue-row">
  <span class="mn-dot" style="background:#2ECC71"></span>
  <span class="mn-queue-name">Onboarding Fashion Q4</span>
  <div style="display:flex;flex-direction:column;gap:3px;width:100px">
    <div class="mn-track"><div class="mn-bar" style="width:88%;background:#2ECC71"></div></div>
    <div class="mn-track"><div class="mn-bar" style="width:72%;background:#9B7FE8"></div></div>
  </div>
</div>
<div class="mn-queue-row">
  <span class="mn-dot" style="background:#378ADD"></span>
  <span class="mn-queue-name">KPI Review Ecommerce</span>
  <div style="display:flex;flex-direction:column;gap:3px;width:100px">
    <div class="mn-track"><div class="mn-bar" style="width:64%;background:#378ADD"></div></div>
    <div class="mn-track"><div class="mn-bar" style="width:55%;background:#9B7FE8"></div></div>
  </div>
</div>
<div class="mn-queue-row">
  <span class="mn-dot" style="background:#F39C12"></span>
  <span class="mn-queue-name">Merchant Health Check</span>
  <div style="display:flex;flex-direction:column;gap:3px;width:100px">
    <div class="mn-track"><div class="mn-bar" style="width:50%;background:#F39C12"></div></div>
    <div class="mn-track"><div class="mn-bar" style="width:40%;background:#9B7FE8"></div></div>
  </div>
</div>
<div class="mn-queue-row">
  <span class="mn-dot" style="background:#E74C3C"></span>
  <span class="mn-queue-name">Pipeline Risk – Minimart</span>
  <div style="display:flex;flex-direction:column;gap:3px;width:100px">
    <div class="mn-track"><div class="mn-bar" style="width:30%;background:#E74C3C"></div></div>
    <div class="mn-track"><div class="mn-bar" style="width:25%;background:#9B7FE8"></div></div>
  </div>
</div>
<div class="mn-queue-row">
  <span class="mn-dot" style="background:#9B7FE8"></span>
  <span class="mn-queue-name">Forecast Model Q1/2026</span>
  <div style="display:flex;flex-direction:column;gap:3px;width:100px">
    <div class="mn-track"><div class="mn-bar" style="width:15%;background:#9B7FE8"></div></div>
    <div class="mn-track"><div class="mn-bar" style="width:10%;background:#9B7FE8"></div></div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Theo dõi dự án →", key="mn_b_queue", use_container_width=True):
            _navigate_skill("monitor/project_tracking")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Row 3: Merchant Trend (left) | Alert Stack (right) ────────────────────
    t_col, a_col = st.columns(2)

    with t_col:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
  <span class="mn-lbl">Merchant Trend</span>
  <span style="font-size:9px;color:#2ECC71;font-weight:600">● Live</span>
</div>
<svg viewBox="0 0 260 80" xmlns="http://www.w3.org/2000/svg" style="width:100%;display:block;margin-bottom:6px">
  <defs>
    <linearGradient id="mn-trend-g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#378ADD" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#378ADD" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M0,65 C20,60 40,55 65,48 C90,41 105,50 130,42 C155,34 175,20 200,18 C220,16 240,22 260,16 L260,80 L0,80 Z"
        fill="url(#mn-trend-g)"/>
  <path d="M0,65 C20,60 40,55 65,48 C90,41 105,50 130,42 C155,34 175,20 200,18 C220,16 240,22 260,16"
        fill="none" stroke="#378ADD" stroke-width="2" stroke-linejoin="round"/>
  <circle cx="260" cy="16" r="3.5" fill="#378ADD"/>
  <circle cx="200" cy="18" r="3" fill="#1D9E75"/>
  <circle cx="130" cy="42" r="3" fill="#D89115"/>
  <line x1="0" y1="80" x2="260" y2="80" stroke="#eef1f8" stroke-width="1"/>
</svg>
<div style="display:flex;justify-content:space-between;font-size:9px;color:#b0b8cc;padding:0 2px">
  <span>T7</span><span>T8</span><span>T9</span><span>T10</span><span>T11</span><span>T12</span>
</div>
<div style="display:flex;gap:14px;margin-top:10px">
  <div style="display:flex;align-items:center;gap:4px">
    <span style="width:10px;height:3px;background:#378ADD;display:inline-block;border-radius:2px"></span>
    <span style="font-size:9px;color:#9aa5c4">Active</span>
  </div>
  <div style="display:flex;align-items:center;gap:4px">
    <span style="width:10px;height:3px;background:#1D9E75;display:inline-block;border-radius:2px"></span>
    <span style="font-size:9px;color:#9aa5c4">New</span>
  </div>
  <div style="display:flex;align-items:center;gap:4px">
    <span style="width:10px;height:3px;background:#D89115;display:inline-block;border-radius:2px"></span>
    <span style="font-size:9px;color:#9aa5c4">Churn</span>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Theo dõi merchant →", key="mn_b_trend", use_container_width=True):
            _navigate_skill("monitor/merchant_tracking")

    with a_col:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px">
  <span class="mn-lbl">Alert Stack</span>
  <span style="font-size:10px;font-weight:700;color:#E74C3C;background:#FCEBEB;padding:2px 8px;border-radius:10px">5 alerts</span>
</div>
<div class="mn-alert-row">
  <div style="width:6px;height:6px;border-radius:50%;background:#E74C3C;flex-shrink:0;margin-top:4px"></div>
  <div>
    <div class="mn-alert-title">Vinmart – trễ 7 ngày chưa ký kết</div>
    <div class="mn-alert-sub">Giai đoạn: Process · Hành động: Gửi proposal</div>
  </div>
</div>
<div class="mn-alert-row">
  <div style="width:6px;height:6px;border-radius:50%;background:#F39C12;flex-shrink:0;margin-top:4px"></div>
  <div>
    <div class="mn-alert-title">KPI Go-live Q4 đạt 44.8%</div>
    <div class="mn-alert-sub">Target: 100% · Cần thêm 57 merchants</div>
  </div>
</div>
<div class="mn-alert-row">
  <div style="width:6px;height:6px;border-radius:50%;background:#F39C12;flex-shrink:0;margin-top:4px"></div>
  <div>
    <div class="mn-alert-title">Drop rate tăng lên 17.4%</div>
    <div class="mn-alert-sub">Top lý do: MC không muốn mở thêm</div>
  </div>
</div>
<div class="mn-alert-row">
  <div style="width:6px;height:6px;border-radius:50%;background:#9B7FE8;flex-shrink:0;margin-top:4px"></div>
  <div>
    <div class="mn-alert-title">Thế Giới Di Động – chờ ký hợp đồng</div>
    <div class="mn-alert-sub">Giai đoạn: Ký kết · 3 ngày trễ</div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Xem tất cả cảnh báo →", key="mn_b_alert", use_container_width=True):
            _navigate_skill("monitor/progress_alert")



# ─── Analyze Overview ─────────────────────────────────────────────────────────

def _render_analyze_overview():
    st.markdown(_OV_CSS + """<style>
.az-lbl{font-size:10px;font-weight:700;color:#9aa5c4;text-transform:uppercase;letter-spacing:1px}
.az-metric{font-size:22px;font-weight:700;color:#1a1d2e;line-height:1.2;margin:5px 0 2px}
.az-sub{font-size:11px;color:#9aa5c4}
.az-dot{width:8px;height:8px;border-radius:50%;display:inline-block}
.az-prog-row{margin-bottom:9px}
.az-prog-hd{display:flex;justify-content:space-between;font-size:11px;color:#5a6475;margin-bottom:3px}
.az-prog-track{height:4px;background:#f0f2f8;border-radius:2px}
.az-prog-bar{height:4px;border-radius:2px}
.az-act-item{display:flex;align-items:flex-start;gap:9px;padding:8px 0;border-bottom:1px solid #f3f4f8}
.az-act-item:last-child{border-bottom:none}
.az-avatar{width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;flex-shrink:0}
.az-act-title{font-size:12px;color:#2d3142;font-weight:500;line-height:1.3}
.az-act-time{font-size:10px;color:#9aa5c4;margin-top:1px}
.az-skill-tile{text-align:center;padding:10px 6px;background:#f7f8fc;border-radius:8px;border:1px solid #eef0f8}
.az-skill-icon{font-size:18px;margin-bottom:4px}
.az-skill-name{font-size:11px;font-weight:600;color:#1a1d2e}
.az-skill-tag{font-size:9px;color:#9aa5c4;margin-top:2px}
</style>""", unsafe_allow_html=True)

    # ── Page header ───────────────────────────────────────────────────────────
    st.markdown("""
<div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:14px">
  <div>
    <div style="font-size:20px;font-weight:700;color:#1a1d2e">Analytics Overview</div>
    <div style="font-size:13px;color:#9aa5c4;margin-top:2px">
      Phân tích dữ liệu BD · Doanh thu · Merchant · Forecast · Insight
    </div>
  </div>
  <span style="font-size:11px;color:#2ECC71;font-weight:600">
    <span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:#2ECC71;margin-right:5px"></span>
    Real-time analytics
  </span>
</div>""", unsafe_allow_html=True)

    # ── KPI row ───────────────────────────────────────────────────────────────
    st.markdown("""<div class="rdb-kpi-row">
  <div class="rdb-kpi"><div class="rdb-kpi-top">
    <span class="rdb-kpi-label">Skills phân tích</span>
    <div class="rdb-kpi-ico" style="background:#E6F1FB">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#185FA5" stroke-width="2" stroke-linecap="round">
        <line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>
        <line x1="6" y1="20" x2="6" y2="14"/><line x1="2" y1="20" x2="22" y2="20"/>
      </svg>
    </div>
  </div><div class="rdb-kpi-num">4</div>
  <div class="rdb-kpi-delta" style="color:#185FA5">Revenue · Merchant · Forecast · Insight</div></div>

  <div class="rdb-kpi"><div class="rdb-kpi-top">
    <span class="rdb-kpi-label">Hỗ trợ file</span>
    <div class="rdb-kpi-ico" style="background:#E1F5EE">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#0F6E56" stroke-width="2" stroke-linecap="round">
        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
        <polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
      </svg>
    </div>
  </div><div class="rdb-kpi-num">xlsx · csv</div>
  <div class="rdb-kpi-delta" style="color:#0F6E56">Upload &amp; Google Sheets</div></div>

  <div class="rdb-kpi"><div class="rdb-kpi-top">
    <span class="rdb-kpi-label">Loại đầu ra</span>
    <div class="rdb-kpi-ico" style="background:#FAEEDA">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#BA7517" stroke-width="2" stroke-linecap="round">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
      </svg>
    </div>
  </div><div class="rdb-kpi-num">3 loại</div>
  <div class="rdb-kpi-delta" style="color:#BA7517">Biểu đồ · Bảng · Văn bản</div></div>

  <div class="rdb-kpi"><div class="rdb-kpi-top">
    <span class="rdb-kpi-label">Tốc độ xử lý</span>
    <div class="rdb-kpi-ico" style="background:#EEEDFE">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#534AB7" stroke-width="2" stroke-linecap="round">
        <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
      </svg>
    </div>
  </div><div class="rdb-kpi-num">~30s</div>
  <div class="rdb-kpi-delta" style="color:#534AB7">Phân tích real-time</div></div>
</div>""", unsafe_allow_html=True)

    # ── Row 1: Revenue | Merchant | Forecast ──────────────────────────────────
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2px">
  <span class="az-lbl">Phân tích Doanh thu</span>
  <span class="az-dot" style="background:#2ECC71"></span>
</div>
<div class="az-metric">Revenue Analysis</div>
<div class="az-sub" style="margin-bottom:10px">TPV · Xu hướng · So sánh kỳ trước</div>
<svg viewBox="0 0 220 62" xmlns="http://www.w3.org/2000/svg" style="width:100%;display:block">
  <defs>
    <linearGradient id="rev-g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#5B8AF7" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#5B8AF7" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M0,52 C18,46 35,38 55,30 C75,22 88,36 108,24 C128,12 145,8 165,10 C180,12 200,18 220,12 L220,62 L0,62 Z" fill="url(#rev-g)"/>
  <path d="M0,52 C18,46 35,38 55,30 C75,22 88,36 108,24 C128,12 145,8 165,10 C180,12 200,18 220,12"
        fill="none" stroke="#5B8AF7" stroke-width="2.2" stroke-linejoin="round"/>
  <circle cx="220" cy="12" r="4" fill="#5B8AF7"/>
  <circle cx="220" cy="12" r="7" fill="#5B8AF7" opacity="0.15"/>
</svg>
<div style="display:flex;justify-content:space-between;font-size:9px;color:#b0b8cc;margin-top:4px;padding:0 2px">
  <span>T1</span><span>T2</span><span>T3</span><span>T4</span><span>T5</span><span>T6</span>
</div>
<div style="margin-top:10px;display:flex;gap:12px">
  <div><div style="font-size:13px;font-weight:700;color:#2ECC71">+18.3%</div><div style="font-size:9px;color:#9aa5c4">vs kỳ trước</div></div>
  <div><div style="font-size:13px;font-weight:700;color:#5B8AF7">4 kênh</div><div style="font-size:9px;color:#9aa5c4">phân tích</div></div>
</div>""", unsafe_allow_html=True)
        if st.button("Phân tích doanh thu →", key="az_b_rev", use_container_width=True):
            _navigate_skill("analyze/revenue_analysis")

    with c2:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2px">
  <span class="az-lbl">Merchant Health</span>
  <span class="az-dot" style="background:#F39C12"></span>
</div>
<div class="az-metric">Merchant Analysis</div>
<div class="az-sub" style="margin-bottom:6px">Hiệu suất · Phân khúc · So sánh</div>
<div style="display:flex;justify-content:center;align-items:center;margin:4px 0 6px">
  <svg viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg" style="width:118px;height:118px">
    <circle cx="65" cy="65" r="50" fill="none" stroke="#f0f2f8" stroke-width="11"/>
    <circle cx="65" cy="65" r="50" fill="none" stroke="#5B8AF7" stroke-width="11"
            stroke-dasharray="220 314" stroke-linecap="round" transform="rotate(-90 65 65)"/>
    <circle cx="65" cy="65" r="35" fill="none" stroke="#f0f2f8" stroke-width="9"/>
    <circle cx="65" cy="65" r="35" fill="none" stroke="#F39C12" stroke-width="9"
            stroke-dasharray="132 220" stroke-linecap="round" transform="rotate(-90 65 65)"/>
    <text x="65" y="61" text-anchor="middle" font-size="18" font-weight="700" fill="#1a1d2e">70%</text>
    <text x="65" y="75" text-anchor="middle" font-size="9" fill="#9aa5c4">active</text>
  </svg>
</div>
<div style="display:flex;justify-content:space-around;font-size:11px;text-align:center">
  <div><div style="font-weight:700;color:#5B8AF7;font-size:14px">+12%</div><div style="color:#9aa5c4;font-size:9px">Growth</div></div>
  <div style="width:1px;background:#eef0f8"></div>
  <div><div style="font-weight:700;color:#F39C12;font-size:14px">30%</div><div style="color:#9aa5c4;font-size:9px">Inactive</div></div>
  <div style="width:1px;background:#eef0f8"></div>
  <div><div style="font-weight:700;color:#E74C3C;font-size:14px">5%</div><div style="color:#9aa5c4;font-size:9px">Churn</div></div>
</div>""", unsafe_allow_html=True)
        if st.button("Phân tích merchant →", key="az_b_merch", use_container_width=True):
            _navigate_skill("analyze/merchant_analysis")

    with c3:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2px">
  <span class="az-lbl">Dự báo Xu hướng</span>
  <span class="az-dot" style="background:#9B7FE8"></span>
</div>
<div class="az-metric">Forecast</div>
<div class="az-sub" style="margin-bottom:10px">Mô hình dự báo · Kịch bản tăng trưởng</div>
<svg viewBox="0 0 210 72" xmlns="http://www.w3.org/2000/svg" style="width:100%;display:block">
  <rect x="6"   y="52" width="20" height="20" rx="3" fill="#c5d4f9"/>
  <rect x="34"  y="38" width="20" height="34" rx="3" fill="#c5d4f9"/>
  <rect x="62"  y="28" width="20" height="44" rx="3" fill="#5B8AF7"/>
  <rect x="90"  y="12" width="20" height="60" rx="3" fill="#5B8AF7"/>
  <rect x="118" y="20" width="20" height="52" rx="3" fill="#5B8AF7"/>
  <rect x="146" y="30" width="20" height="42" rx="3" fill="#9B7FE8" opacity="0.5" stroke="#9B7FE8" stroke-width="1.5" stroke-dasharray="4 2"/>
  <rect x="174" y="10" width="20" height="62" rx="3" fill="#9B7FE8" opacity="0.5" stroke="#9B7FE8" stroke-width="1.5" stroke-dasharray="4 2"/>
</svg>
<div style="display:flex;justify-content:space-between;font-size:9px;padding:3px 6px 0;color:#b0b8cc">
  <span>Q1</span><span>Q2</span><span>Q3</span><span>Q4</span><span>Q1'26</span>
  <span style="color:#9B7FE8">Q2'</span><span style="color:#9B7FE8">Q3'</span>
</div>
<div style="margin-top:10px;display:flex;gap:12px">
  <div style="display:flex;align-items:center;gap:5px">
    <span style="width:10px;height:3px;background:#5B8AF7;display:inline-block;border-radius:2px"></span>
    <span style="font-size:9px;color:#9aa5c4">Thực tế</span>
  </div>
  <div style="display:flex;align-items:center;gap:5px">
    <span style="width:10px;height:3px;background:#9B7FE8;display:inline-block;border-radius:2px;opacity:0.6"></span>
    <span style="font-size:9px;color:#9aa5c4">Dự báo</span>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Xây dựng forecast →", key="az_b_fore", use_container_width=True):
            _navigate_skill("analyze/forecast")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Row 2: Pipeline status | Recent insights | Skill grid ─────────────────
    c4, c5, c6 = st.columns(3)

    with c4:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px">
  <span class="az-lbl">Quy trình phân tích</span>
  <span style="font-size:9px;color:#2ECC71;font-weight:600">● Live</span>
</div>
<div class="az-prog-row">
  <div class="az-prog-hd"><span>Phân tích Revenue</span><span style="color:#5B8AF7;font-weight:600">Sẵn sàng</span></div>
  <div class="az-prog-track"><div class="az-prog-bar" style="width:100%;background:#5B8AF7"></div></div>
</div>
<div class="az-prog-row">
  <div class="az-prog-hd"><span>Phân tích Merchant</span><span style="color:#F39C12;font-weight:600">Xử lý...</span></div>
  <div class="az-prog-track"><div class="az-prog-bar" style="width:62%;background:linear-gradient(90deg,#F39C12,#f7c060)"></div></div>
</div>
<div class="az-prog-row">
  <div class="az-prog-hd"><span>Forecast Model</span><span style="color:#9B7FE8;font-weight:600">Sẵn sàng</span></div>
  <div class="az-prog-track"><div class="az-prog-bar" style="width:100%;background:#9B7FE8"></div></div>
</div>
<div class="az-prog-row">
  <div class="az-prog-hd"><span>Insight Engine</span><span style="color:#b0b8cc">Chờ dữ liệu</span></div>
  <div class="az-prog-track"><div class="az-prog-bar" style="width:28%;background:#dde2f0"></div></div>
</div>""", unsafe_allow_html=True)
        if st.button("Bắt đầu phân tích →", key="az_b_pipe", use_container_width=True):
            _navigate_skill("analyze/revenue_analysis")

    with c5:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:2px">
  <span class="az-lbl">Recent Insights</span>
  <span class="az-dot" style="background:#2ECC71"></span>
</div>
<div class="az-act-item">
  <div class="az-avatar" style="background:#E6F1FB;color:#185FA5">RA</div>
  <div>
    <div class="az-act-title">Revenue Q4 tăng 23% YoY</div>
    <div class="az-act-time">Fashion &amp; Ecommerce dẫn đầu tăng trưởng</div>
  </div>
</div>
<div class="az-act-item">
  <div class="az-avatar" style="background:#E1F5EE;color:#0F6E56">MA</div>
  <div>
    <div class="az-act-title">15 merchant chưa kích hoạt</div>
    <div class="az-act-time">Cần follow-up trong tuần này</div>
  </div>
</div>
<div class="az-act-item">
  <div class="az-avatar" style="background:#FAEEDA;color:#BA7517">FC</div>
  <div>
    <div class="az-act-title">Forecast Q1/2026: +18%</div>
    <div class="az-act-time">Dựa trên trend 6 tháng gần nhất</div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Xem tất cả insights →", key="az_b_ins", use_container_width=True):
            _navigate_skill("analyze/insight")

    with c6:
        st.markdown("""
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
  <span class="az-lbl">Phân bổ Skills</span>
</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:10px">
  <div class="az-skill-tile">
    <div class="az-skill-icon">📊</div>
    <div class="az-skill-name">Revenue</div>
    <div class="az-skill-tag">Doanh thu</div>
  </div>
  <div class="az-skill-tile">
    <div class="az-skill-icon">🏪</div>
    <div class="az-skill-name">Merchant</div>
    <div class="az-skill-tag">Đối tác</div>
  </div>
  <div class="az-skill-tile">
    <div class="az-skill-icon">📈</div>
    <div class="az-skill-name">Forecast</div>
    <div class="az-skill-tag">Dự báo</div>
  </div>
  <div class="az-skill-tile">
    <div class="az-skill-icon">💡</div>
    <div class="az-skill-name">Insight</div>
    <div class="az-skill-tag">Tổng hợp</div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Khám phá tất cả →", key="az_b_sum", use_container_width=True):
            _navigate_skill("analyze/insight")


# ─── Execute Overview ─────────────────────────────────────────────────────────

def _render_execute_overview():
    st.markdown(_OV_CSS + """<style>
.ex-lbl{font-size:10px;font-weight:700;color:#9aa5c4;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px}
.ex-amt{font-size:26px;font-weight:700;color:#1a1d2e;line-height:1.1;margin-bottom:2px}
.ex-amt-sub{font-size:11px;color:#9aa5c4;margin-bottom:14px}
.ex-divider{border:none;border-top:1px solid #f0f2f8;margin:12px 0}
.ex-trow{display:flex;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid #f5f6fa}
.ex-trow:last-child{border-bottom:none}
.ex-tname{font-size:12px;font-weight:500;color:#2d3142;flex:1.2;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ex-tdesc{font-size:11px;color:#b0b8cc;flex:1.4;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ex-tbtn{font-size:10px;font-weight:600;padding:3px 10px;border-radius:6px;border:none;cursor:default;white-space:nowrap}
.ex-rrow{display:flex;align-items:center;justify-content:space-between;padding:7px 0;border-bottom:1px solid #f5f6fa}
.ex-rrow:last-child{border-bottom:none}
.ex-rname{font-size:12px;color:#2d3142}
.ex-rnum{font-size:13px;font-weight:700;color:#1a1d2e}
.ex-hrow{margin-bottom:9px}
.ex-hlbl{display:flex;justify-content:space-between;font-size:11px;color:#5a6475;margin-bottom:3px}
.ex-htrack{height:5px;background:#f0f2f8;border-radius:3px}
.ex-hbar{height:5px;border-radius:3px}
.ex-stat{background:white;border:0.5px solid #e0e4ef;border-radius:12px;padding:14px 16px;display:flex;align-items:center;gap:12px}
.ex-stat-icon{width:36px;height:36px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.ex-stat-val{font-size:22px;font-weight:700;color:#1a1d2e;line-height:1}
.ex-stat-lbl{font-size:10px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.6px;margin-top:2px}
.ex-step-lbl{font-size:10px;font-weight:700;padding:3px 10px;border-radius:5px;display:inline-block;margin-bottom:4px}
.ex-step-desc{font-size:11px;color:#5a6475;line-height:1.35}
</style>""", unsafe_allow_html=True)

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown("""
<div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:14px">
  <div>
    <div style="font-size:20px;font-weight:700;color:#1a1d2e">Execute Intelligence</div>
    <div style="font-size:13px;color:#9aa5c4;margin-top:2px">
      Thực thi BD · Action Plan · Follow-up · Reminder · Workflow
    </div>
  </div>
  <span style="font-size:11px;color:#2ECC71;font-weight:600">
    <span style="display:inline-block;width:7px;height:7px;border-radius:50%;background:#2ECC71;margin-right:5px"></span>
    4 skills ready
  </span>
</div>""", unsafe_allow_html=True)

    # ── Row 1: 5-Step staircase (left) | Risk gauge (right) ─────────────────
    r1a, r1b = st.columns([2.5, 1])

    with r1a:
        st.markdown("""
<div style="display:flex;gap:14px;align-items:flex-start">
  <div style="width:125px;flex-shrink:0;padding-top:6px">
    <div style="font-size:14px;font-weight:700;color:#3B82F6;line-height:1.35;margin-bottom:6px">Tối ưu BD trong 5 Bước Chiến Lược</div>
    <div style="font-size:10px;color:#9aa5c4;line-height:1.5">Tăng hiệu suất · giảm rủi ro · mở rộng bền vững. Bắt đầu ngay!</div>
  </div>
  <svg viewBox="0 0 248 202" xmlns="http://www.w3.org/2000/svg" style="width:210px;flex-shrink:0">
    <rect x="0" y="174" width="40" height="21" fill="#F59E0B"/>
    <polygon points="0,174 40,174 48,166 8,166" fill="#FBBF24"/>
    <polygon points="40,174 48,166 48,195 40,195" fill="#D97706"/>
    <text x="20" y="182" text-anchor="middle" font-size="7" font-weight="700" fill="white">STEP</text>
    <text x="20" y="192" text-anchor="middle" font-size="9" font-weight="700" fill="white">1</text>
    <rect x="40" y="149" width="42" height="46" fill="#84CC16"/>
    <polygon points="40,149 82,149 90,141 48,141" fill="#A3E635"/>
    <polygon points="82,149 90,141 90,195 82,195" fill="#65A30D"/>
    <text x="61" y="168" text-anchor="middle" font-size="7" font-weight="700" fill="white">STEP</text>
    <text x="61" y="180" text-anchor="middle" font-size="9" font-weight="700" fill="white">2</text>
    <rect x="82" y="119" width="45" height="76" fill="#14B8A6"/>
    <polygon points="82,119 127,119 135,111 90,111" fill="#2DD4BF"/>
    <polygon points="127,119 135,111 135,195 127,195" fill="#0D9488"/>
    <text x="104" y="149" text-anchor="middle" font-size="7" font-weight="700" fill="white">STEP</text>
    <text x="104" y="161" text-anchor="middle" font-size="9" font-weight="700" fill="white">3</text>
    <rect x="127" y="84" width="47" height="111" fill="#8B5CF6"/>
    <polygon points="127,84 174,84 182,76 135,76" fill="#A78BFA"/>
    <polygon points="174,84 182,76 182,195 174,195" fill="#7C3AED"/>
    <text x="150" y="132" text-anchor="middle" font-size="7" font-weight="700" fill="white">STEP</text>
    <text x="150" y="144" text-anchor="middle" font-size="9" font-weight="700" fill="white">4</text>
    <rect x="174" y="44" width="52" height="151" fill="#3B82F6"/>
    <polygon points="174,44 226,44 234,36 182,36" fill="#60A5FA"/>
    <polygon points="226,44 234,36 234,195 226,195" fill="#2563EB"/>
    <text x="200" y="112" text-anchor="middle" font-size="7" font-weight="700" fill="white">STEP</text>
    <text x="200" y="124" text-anchor="middle" font-size="9" font-weight="700" fill="white">5</text>
    <polygon points="182,29 224,29 224,22 238,36 224,50 224,43 182,43" fill="#1D4ED8"/>
  </svg>
  <div style="flex:1;padding-top:2px">
    <div style="margin-bottom:9px">
      <span class="ex-step-lbl" style="background:#DBEAFE;color:#1D4ED8">&#8594; Chốt Deal &amp; Mở rộng</span>
      <div class="ex-step-desc">Ký hợp đồng, onboard merchant, khai thác upsell và mở rộng danh mục.</div>
    </div>
    <div style="margin-bottom:9px">
      <span class="ex-step-lbl" style="background:#EDE9FE;color:#7C3AED">&#8594; Thực thi &amp; Follow-up</span>
      <div class="ex-step-desc">Gửi proposal, nhắc lịch meeting, theo dõi phản hồi qua workflow tự động.</div>
    </div>
    <div style="margin-bottom:9px">
      <span class="ex-step-lbl" style="background:#CCFBF1;color:#0D9488">&#8594; Tạo Action Plan</span>
      <div class="ex-step-desc">Xây kế hoạch hành động theo từng cơ hội với deadline và owner cụ thể.</div>
    </div>
    <div style="margin-bottom:9px">
      <span class="ex-step-lbl" style="background:#ECFCCB;color:#65A30D">&#8594; Xác định cơ hội</span>
      <div class="ex-step-desc">Phân tích data, chấm điểm lead và xác định merchant tiềm năng cao nhất.</div>
    </div>
    <div>
      <span class="ex-step-lbl" style="background:#FEF3C7;color:#D97706">&#8594; Phân tích thị trường</span>
      <div class="ex-step-desc">Nắm tổng quan ngành, đối thủ, xu hướng để định hướng chiến lược BD.</div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Tạo Action Plan →", key="ex_b_chart", use_container_width=True):
            _navigate_skill("execute/action_plan")

    with r1b:
        st.markdown("""
<div class="ex-lbl" style="text-align:center;margin-bottom:8px">PROJECT RISK</div>
<div style="display:flex;justify-content:center;margin-bottom:10px">
  <svg viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg" style="width:110px;height:110px">
    <circle cx="65" cy="65" r="52" fill="none" stroke="#eef1f8" stroke-width="9"/>
    <circle cx="65" cy="65" r="52" fill="none" stroke="#2BC5D4" stroke-width="9"
            stroke-dasharray="254 327" stroke-linecap="round" transform="rotate(-90 65 65)"/>
    <text x="65" y="61" text-anchor="middle" font-size="24" font-weight="700" fill="#1a1d2e">78%</text>
    <text x="65" y="77" text-anchor="middle" font-size="9" fill="#9aa5c4" letter-spacing="0.5">COMPLETE</text>
  </svg>
</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px">
  <div style="background:#f7f8fc;border-radius:8px;padding:10px 6px;text-align:center">
    <div class="ex-lbl" style="margin-bottom:2px">NEW ORDERS</div>
    <div style="font-size:17px;font-weight:700;color:#1a1d2e">5,680</div>
  </div>
  <div style="background:#f7f8fc;border-radius:8px;padding:10px 6px;text-align:center">
    <div class="ex-lbl" style="margin-bottom:2px">MONTHLY</div>
    <div style="font-size:17px;font-weight:700;color:#2BC5D4">$3,250</div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Xem Workflow →", key="ex_b_gauge", use_container_width=True):
            _navigate_skill("execute/workflow")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Row 2: 3 REPORTS panels ────────────────────────────────────────────────
    r2a, r2b, r2c = st.columns(3)

    with r2a:
        st.markdown("""
<div class="ex-lbl" style="margin-bottom:2px">REPORTS</div>
<div style="font-size:10px;color:#b0b8cc;margin-bottom:10px">Kế hoạch đang thực hiện</div>
<div class="ex-trow">
  <span class="ex-tname">Onboard Pharmacity</span>
  <span class="ex-tdesc">Q4 2025</span>
  <span class="ex-tbtn" style="background:#E1F5EE;color:#0F6E56">On track</span>
</div>
<div class="ex-trow">
  <span class="ex-tname">Follow-up Vinmart</span>
  <span class="ex-tdesc">Gửi proposal</span>
  <span class="ex-tbtn" style="background:#EBF2FF;color:#185FA5">In progress</span>
</div>
<div class="ex-trow">
  <span class="ex-tname">Demo Coffee House</span>
  <span class="ex-tdesc">Chờ phản hồi</span>
  <span class="ex-tbtn" style="background:#FAEEDA;color:#BA7517">Pending</span>
</div>
<div class="ex-trow">
  <span class="ex-tname">Contract TGDĐ</span>
  <span class="ex-tdesc">Ký kết HĐ</span>
  <span class="ex-tbtn" style="background:#FCEBEB;color:#A32D2D">At risk</span>
</div>
<div class="ex-trow">
  <span class="ex-tname">Bách Hóa Xanh</span>
  <span class="ex-tdesc">Tìm contact</span>
  <span class="ex-tbtn" style="background:#EEEDFE;color:#534AB7">Queued</span>
</div>
<div class="ex-trow">
  <span class="ex-tname">Hana Milk F&amp;B</span>
  <span class="ex-tdesc">Nego contract</span>
  <span class="ex-tbtn" style="background:#E1F5EE;color:#0F6E56">On track</span>
</div>""", unsafe_allow_html=True)
        if st.button("Tạo Action Plan →", key="ex_b_ap", use_container_width=True):
            _navigate_skill("execute/action_plan")

    with r2b:
        st.markdown("""
<div class="ex-lbl" style="margin-bottom:2px">REPORTS</div>
<div style="font-size:10px;color:#b0b8cc;margin-bottom:10px">Tần suất theo dõi merchant</div>
<div class="ex-rrow">
  <span class="ex-rname">Email follow-up</span>
  <span class="ex-rnum" style="color:#534AB7">872</span>
</div>
<div class="ex-rrow">
  <span class="ex-rname">Zalo message</span>
  <span class="ex-rnum" style="color:#2BC5D4">650</span>
</div>
<div class="ex-rrow">
  <span class="ex-rname">Meeting note</span>
  <span class="ex-rnum" style="color:#1D9E75">400</span>
</div>
<div class="ex-rrow">
  <span class="ex-rname">Call recap</span>
  <span class="ex-rnum" style="color:#D89115">323</span>
</div>
<div class="ex-rrow">
  <span class="ex-rname">Proposal sent</span>
  <span class="ex-rnum" style="color:#E74C3C">78</span>
</div>
<div class="ex-rrow">
  <span class="ex-rname">Contract follow</span>
  <span class="ex-rnum" style="color:#9aa5c4">12</span>
</div>
<div class="ex-rrow">
  <span class="ex-rname">Reminder tasks</span>
  <span class="ex-rnum" style="color:#1a1d2e">1,255</span>
</div>
<div style="display:flex;gap:8px;margin-top:10px">
  <button style="flex:1;background:#2BC5D4;color:white;border:none;border-radius:8px;padding:7px 0;font-size:11px;font-weight:600;cursor:default">Follow-up</button>
  <button style="flex:1;background:#e8ecf5;color:#9aa5c4;border:none;border-radius:8px;padding:7px 0;font-size:11px;font-weight:600;cursor:default">Reminder</button>
</div>""", unsafe_allow_html=True)
        if st.button("Soạn Follow-up →", key="ex_b_fu", use_container_width=True):
            _navigate_skill("execute/follow_up")

    with r2c:
        st.markdown("""
<div class="ex-lbl" style="margin-bottom:2px">REPORTS</div>
<div style="font-size:10px;color:#b0b8cc;margin-bottom:10px">Phân bổ theo giai đoạn BD</div>
<div class="ex-hrow">
  <div class="ex-hlbl"><span>Prospecting</span><span style="font-weight:600;color:#1a1d2e">5,298</span></div>
  <div class="ex-htrack"><div class="ex-hbar" style="width:88%;background:#2BC5D4"></div></div>
</div>
<div class="ex-hrow">
  <div class="ex-hlbl"><span>Qualification</span><span style="font-weight:600;color:#1a1d2e">765</span></div>
  <div class="ex-htrack"><div class="ex-hbar" style="width:52%;background:#2BC5D4"></div></div>
</div>
<div class="ex-hrow">
  <div class="ex-hlbl"><span>Demo / Pitch</span><span style="font-weight:600;color:#1a1d2e">1,285</span></div>
  <div class="ex-htrack"><div class="ex-hbar" style="width:34%;background:#8B5CF6"></div></div>
</div>
<div class="ex-hrow">
  <div class="ex-hlbl"><span>Proposal</span><span style="font-weight:600;color:#1a1d2e">398</span></div>
  <div class="ex-htrack"><div class="ex-hbar" style="width:13%;background:#F59E0B"></div></div>
</div>""", unsafe_allow_html=True)
        if st.button("Thiết kế Workflow →", key="ex_b_wf", use_container_width=True):
            _navigate_skill("execute/workflow")

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Row 3: 4 stat cards (circle + label + big number) ────────────────────
    s1, s2, s3, s4 = st.columns(4)

    with s1:
        st.markdown("""<div class="ex-stat">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
    <div style="width:36px;height:36px;border-radius:50%;background:#3B82F6;flex-shrink:0"></div>
    <div style="font-size:10px;color:#9aa5c4;font-weight:500">BD Execution</div>
  </div>
  <div style="font-size:12px;font-weight:600;color:#5a6475">Action Plan</div>
  <div style="font-size:28px;font-weight:700;color:#3B82F6;line-height:1.1;margin-top:2px">24</div>
  <div style="font-size:10px;color:#9aa5c4;margin-top:2px">kế hoạch tuần này</div>
</div>""", unsafe_allow_html=True)
        if st.button("Mở Action Plan →", key="ex_b_s1", use_container_width=True):
            _navigate_skill("execute/action_plan")

    with s2:
        st.markdown("""<div class="ex-stat">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
    <div style="width:36px;height:36px;border-radius:50%;background:#2BC5D4;flex-shrink:0"></div>
    <div style="font-size:10px;color:#9aa5c4;font-weight:500">BD Execution</div>
  </div>
  <div style="font-size:12px;font-weight:600;color:#5a6475">Follow-up</div>
  <div style="font-size:28px;font-weight:700;color:#2BC5D4;line-height:1.1;margin-top:2px">18</div>
  <div style="font-size:10px;color:#9aa5c4;margin-top:2px">đang chờ xử lý</div>
</div>""", unsafe_allow_html=True)
        if st.button("Mở Follow-up →", key="ex_b_s2", use_container_width=True):
            _navigate_skill("execute/follow_up")

    with s3:
        st.markdown("""<div class="ex-stat">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
    <div style="width:36px;height:36px;border-radius:50%;background:#8B5CF6;flex-shrink:0"></div>
    <div style="font-size:10px;color:#9aa5c4;font-weight:500">BD Execution</div>
  </div>
  <div style="font-size:12px;font-weight:600;color:#5a6475">Reminder</div>
  <div style="font-size:28px;font-weight:700;color:#8B5CF6;line-height:1.1;margin-top:2px">5</div>
  <div style="font-size:10px;color:#9aa5c4;margin-top:2px">hết hạn hôm nay</div>
</div>""", unsafe_allow_html=True)
        if st.button("Mở Reminder →", key="ex_b_s3", use_container_width=True):
            _navigate_skill("execute/reminder")

    with s4:
        st.markdown("""<div class="ex-stat">
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px">
    <div style="width:36px;height:36px;border-radius:50%;background:linear-gradient(135deg,#667eea,#764ba2);flex-shrink:0;display:flex;align-items:center;justify-content:center">
      <span style="color:white;font-size:13px;font-weight:700">BD</span>
    </div>
    <div>
      <div style="font-size:12px;font-weight:700;color:#1a1d2e">Execute Summary</div>
      <div style="font-size:9px;color:#9aa5c4">BD Intelligence Agent</div>
    </div>
  </div>
  <div style="display:flex;gap:10px">
    <div style="text-align:center">
      <div style="font-size:16px;font-weight:700;color:#1a1d2e">142</div>
      <div style="font-size:9px;color:#9aa5c4">Tasks</div>
    </div>
    <div style="text-align:center">
      <div style="font-size:16px;font-weight:700;color:#1a1d2e">24</div>
      <div style="font-size:9px;color:#9aa5c4">Plans</div>
    </div>
    <div style="text-align:center">
      <div style="font-size:16px;font-weight:700;color:#2BC5D4">78%</div>
      <div style="font-size:9px;color:#9aa5c4">Health</div>
    </div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Mở Workflow →", key="ex_b_s4", use_container_width=True):
            _navigate_skill("execute/workflow")


# ─── CRM Overview ─────────────────────────────────────────────────────────────

def _render_crm_overview():
    # Workflow-style light theme (resets any dark override from previous renders)
    st.markdown(_OV_CSS + """<style>
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"]{
  background:white!important;border:1px solid #eaecf5!important;
  box-shadow:0 2px 14px rgba(88,100,140,.07)!important;border-radius:16px!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] button{
  background:transparent!important;border:1px solid #e0e4ef!important;
  color:#1a1d2e!important;font-weight:500!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] button:hover{
  background:#f5f7ff!important;border-color:#4a6cf7!important;color:#4a6cf7!important;
}
[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] p{color:#5a6070!important}
.c2-lbl{font-size:9px;font-weight:700;color:#9aa5c4;text-transform:uppercase;letter-spacing:1.2px;margin-bottom:5px}
.c2-big{font-size:28px;font-weight:700;color:#1a1d2e;line-height:1.1}
.c2-up{font-size:12px;color:#10b981;font-weight:600;margin-left:6px}
.c2-notch{width:38px;height:5px;background:#e8ecf5;border-radius:3px;margin:0 auto 12px}
.c2-ptitle{font-size:14px;font-weight:700;color:#1a1d2e;margin-bottom:1px;text-align:center}
.c2-psub{font-size:9px;font-weight:700;color:#10b981;text-transform:uppercase;letter-spacing:.8px;text-align:center;margin-bottom:12px}
.c2-doc-box{border:1.5px solid #e8ecf5;border-radius:8px;padding:8px 10px}
.c2-doc-id{font-size:12px;font-weight:700;color:#1a1d2e}
.c2-doc-sub{font-size:9px;color:#9aa5c4;margin-top:1px}
.c2-safe{font-size:10px;font-weight:700;color:#10b981;background:#e6faf3;padding:2px 8px;border-radius:5px}
.c2-chk-row{display:flex;align-items:center;justify-content:space-between;padding:7px 0;border-bottom:1px solid #f3f4f8}
.c2-chk-row:last-child{border-bottom:none}
.c2-chk-name{font-size:12px;color:#2d3142;font-weight:500;display:flex;align-items:center;gap:6px}
.c2-exc-card{background:#fff8e6;border-left:4px solid #f59e0b;border-radius:8px;padding:10px 12px;margin-bottom:10px}
.c2-exc-title{font-size:12px;font-weight:700;color:#92400e;display:flex;align-items:center;gap:6px}
.c2-exc-sub{font-size:10px;color:#b45309;margin-top:3px}
.c2-exc-tags{display:flex;gap:6px;margin-top:6px}
.c2-exc-tag{font-size:9px;font-weight:700;padding:2px 8px;border-radius:4px;background:rgba(0,0,0,.06);color:#92400e}
.c2-log-row{display:flex;align-items:flex-start;gap:8px;padding:7px 0;border-bottom:1px solid #f3f4f8}
.c2-log-row:last-child{border-bottom:none}
.c2-log-dot{width:7px;height:7px;border-radius:50%;flex-shrink:0;margin-top:4px}
.c2-log-title{font-size:11px;font-weight:600;color:#2d3142;line-height:1.3}
.c2-log-time{font-size:9px;color:#9aa5c4;margin-top:1px}
.c2-act-row{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid #f3f4f8}
.c2-act-row:last-child{border-bottom:none}
.c2-act-icon{width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;flex-shrink:0;font-weight:700}
.c2-act-name{font-size:11px;font-weight:500;color:#2d3142;flex:1;line-height:1.3}
.c2-act-time{font-size:9px;color:#9aa5c4;flex-shrink:0}
.c2-step{display:flex;align-items:center;gap:9px;padding:6px 0;position:relative;z-index:1}
.c2-step-dot{width:18px;height:18px;border-radius:50%;display:flex;align-items:center;justify-content:center;flex-shrink:0;z-index:2}
.c2-step-name{font-size:11px;font-weight:500;color:#2d3142;flex:1}
.c2-badge{font-size:9px;font-weight:700;padding:2px 7px;border-radius:5px}
</style>""", unsafe_allow_html=True)

    # ── Page header ───────────────────────────────────────────────────────────
    st.markdown("""
<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px">
  <div>
    <div style="font-size:20px;font-weight:700;color:#1a1d2e">CRM &amp; Partnership</div>
    <div style="font-size:13px;color:#9aa5c4;margin-top:2px">
      Workflow · Profile · Meeting Notes · Opportunity · Next Action
    </div>
  </div>
  <div style="display:flex;align-items:center;gap:8px">
    <span style="font-size:11px;background:#E1F5EE;color:#0F6E56;padding:4px 12px;border-radius:12px;font-weight:600">MEETING</span>
    <span style="font-size:11px;background:#EEEDFE;color:#534AB7;padding:4px 12px;border-radius:12px;font-weight:600">OPPORTUNITY</span>
    <span style="font-size:11px;background:#FAEEDA;color:#BA7517;padding:4px 12px;border-radius:12px;font-weight:600">NEXT ACTION</span>
    <span style="font-size:10px;color:#10b981;font-weight:700;margin-left:6px">SYNC STATUS:</span>
    <span style="font-size:10px;font-weight:700;color:#10b981;background:#e6faf3;padding:3px 10px;border-radius:10px">READY</span>
  </div>
</div>""", unsafe_allow_html=True)

    # ── 4-column workflow layout ───────────────────────────────────────────────
    s1, s2, s3, s4 = st.columns([1, 1.3, 1.3, 1])

    with s1:
        st.markdown("""
<div class="c2-lbl">CRM SCORE</div>
<div style="display:flex;align-items:baseline;gap:4px;margin-bottom:10px">
  <div class="c2-big">94.8%</div>
  <span class="c2-up">+2.3%</span>
</div>
<svg viewBox="0 0 160 40" style="width:100%;display:block;margin-bottom:16px">
  <defs>
    <linearGradient id="crm2-sg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#10b981" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#10b981" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M0,32 C20,30 35,22 55,18 C75,14 90,26 110,15 C130,4 148,8 160,6 L160,40 L0,40 Z" fill="url(#crm2-sg)"/>
  <path d="M0,32 C20,30 35,22 55,18 C75,14 90,26 110,15 C130,4 148,8 160,6" fill="none" stroke="#10b981" stroke-width="2"/>
  <circle cx="160" cy="6" r="3" fill="#10b981"/>
</svg>
<div class="c2-lbl" style="margin-bottom:10px">DEAL PIPELINE</div>
<div style="position:relative;padding-left:4px">
  <div style="position:absolute;left:13px;top:14px;bottom:14px;width:2px;background:#eaecf5"></div>
  <div class="c2-step">
    <div class="c2-step-dot" style="background:#10b981;color:white;font-size:10px">&#10003;</div>
    <span class="c2-step-name">Profile Created</span>
    <span class="c2-badge" style="background:#e6faf3;color:#10b981">DONE</span>
  </div>
  <div class="c2-step">
    <div class="c2-step-dot" style="background:#10b981;color:white;font-size:10px">&#10003;</div>
    <span class="c2-step-name">Meeting Held</span>
    <span class="c2-badge" style="background:#e6faf3;color:#10b981">DONE</span>
  </div>
  <div class="c2-step">
    <div class="c2-step-dot" style="background:#4a6cf7;color:white;font-size:10px">&#8594;</div>
    <span class="c2-step-name" style="font-weight:700;color:#4a6cf7">Proposal Sent</span>
    <span class="c2-badge" style="background:#eef0fe;color:#4a6cf7">ACTIVE</span>
  </div>
  <div class="c2-step">
    <div class="c2-step-dot" style="background:#e8ecf5;border:2px solid #cbd2e3"></div>
    <span class="c2-step-name" style="color:#9aa5c4">Contract Sign</span>
    <span class="c2-badge" style="background:#f5f6fa;color:#9aa5c4">PENDING</span>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Xem CRM Overview →", key="crm_b_s1", use_container_width=True):
            _navigate_skill("crm/merchant_profile")

    with s2:
        st.markdown("""
<div class="c2-notch"></div>
<div class="c2-ptitle">Merchant Profile</div>
<div class="c2-psub">SYNC STATUS: READY</div>
<div class="c2-doc-box" style="margin-bottom:8px;display:flex;align-items:center;justify-content:space-between">
  <div>
    <div class="c2-doc-id">MCH_2024_0042</div>
    <div class="c2-doc-sub">Business Registration</div>
  </div>
  <span class="c2-safe">SAFE</span>
</div>
<div class="c2-doc-box" style="margin-bottom:12px;display:flex;align-items:center;justify-content:space-between">
  <div>
    <div class="c2-doc-id">TAX_VN_19210</div>
    <div class="c2-doc-sub">Tax Certificate</div>
  </div>
  <span class="c2-safe">SAFE</span>
</div>
<div class="c2-chk-row">
  <span class="c2-chk-name"><span style="color:#10b981;font-size:13px">&#10003;</span> KYC Verified</span>
  <span class="c2-safe">PASS</span>
</div>
<div class="c2-chk-row">
  <span class="c2-chk-name"><span style="color:#10b981;font-size:13px">&#10003;</span> AML Screening</span>
  <span class="c2-safe">PASS</span>
</div>
<div class="c2-chk-row">
  <span class="c2-chk-name"><span style="color:#10b981;font-size:13px">&#10003;</span> Risk Score Low</span>
  <span class="c2-safe">PASS</span>
</div>""", unsafe_allow_html=True)
        if st.button("Tạo Merchant Profile →", key="crm_b_s2", use_container_width=True):
            _navigate_skill("crm/merchant_profile")

    with s3:
        st.markdown("""
<div class="c2-notch"></div>
<div class="c2-ptitle">Meeting &amp; Notes</div>
<div class="c2-psub">3 RECENT SESSIONS</div>
<div class="c2-exc-card">
  <div class="c2-exc-title">&#9888; Contract Exception Alert</div>
  <div class="c2-exc-sub">Missing clause §4.2 — Renewal terms undefined</div>
  <div class="c2-exc-tags">
    <span class="c2-exc-tag">CONTRACT</span>
    <span class="c2-exc-tag">HIGH</span>
    <span class="c2-exc-tag">REVIEW</span>
  </div>
</div>
<div class="c2-log-row">
  <div class="c2-log-dot" style="background:#4a6cf7"></div>
  <div>
    <div class="c2-log-title">Discovery Call — Pharmacity HQ</div>
    <div class="c2-log-time">10:30 · June 12, 2026</div>
  </div>
</div>
<div class="c2-log-row">
  <div class="c2-log-dot" style="background:#10b981"></div>
  <div>
    <div class="c2-log-title">Demo Session — Signed MOU</div>
    <div class="c2-log-time">14:00 · June 10, 2026</div>
  </div>
</div>
<div class="c2-log-row">
  <div class="c2-log-dot" style="background:#f59e0b"></div>
  <div>
    <div class="c2-log-title">Follow-up — Pending Response</div>
    <div class="c2-log-time">09:00 · June 08, 2026</div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Ghi chú Meeting →", key="crm_b_s3", use_container_width=True):
            _navigate_skill("crm/meeting_note")

    with s4:
        st.markdown("""
<div class="c2-lbl" style="margin-bottom:8px">ACTIVITY STREAM</div>
<div class="c2-act-row">
  <div class="c2-act-icon" style="background:#e6faf3;color:#10b981">&#10003;</div>
  <div class="c2-act-name">Bách Hóa Xanh — Profile created</div>
  <span class="c2-act-time">5m</span>
</div>
<div class="c2-act-row">
  <div class="c2-act-icon" style="background:#fff8e6;color:#f59e0b">!</div>
  <div class="c2-act-name">Vinmart — Contract pending review</div>
  <span class="c2-act-time">1h</span>
</div>
<div class="c2-act-row">
  <div class="c2-act-icon" style="background:#e6faf3;color:#10b981">&#10003;</div>
  <div class="c2-act-name">Pharmacity — Meeting note saved</div>
  <span class="c2-act-time">2h</span>
</div>
<div class="c2-act-row">
  <div class="c2-act-icon" style="background:#fef2f2;color:#ef4444">&#10005;</div>
  <div class="c2-act-name">Coffee House — Opp. closed</div>
  <span class="c2-act-time">1d</span>
</div>
<div class="c2-lbl" style="margin:10px 0 8px">TOTAL VOLUME</div>
<div style="display:flex;align-items:center;gap:10px">
  <svg viewBox="0 0 100 100" style="width:78px;height:78px;flex-shrink:0">
    <circle cx="50" cy="50" r="38" fill="none" stroke="#e8ecf5" stroke-width="14"/>
    <circle cx="50" cy="50" r="38" fill="none" stroke="#10b981" stroke-width="14"
            stroke-dasharray="167 72" stroke-linecap="round" transform="rotate(-90 50 50)"/>
    <circle cx="50" cy="50" r="38" fill="none" stroke="#4a6cf7" stroke-width="14"
            stroke-dasharray="48 191" stroke-linecap="round" transform="rotate(162 50 50)"/>
    <circle cx="50" cy="50" r="38" fill="none" stroke="#f59e0b" stroke-width="14"
            stroke-dasharray="24 215" stroke-linecap="round" transform="rotate(234 50 50)"/>
    <text x="50" y="47" text-anchor="middle" font-size="11" font-weight="700" fill="#1a1d2e">286</text>
    <text x="50" y="59" text-anchor="middle" font-size="7" fill="#9aa5c4">MERCHANTS</text>
  </svg>
  <div style="flex:1">
    <div style="display:flex;align-items:center;gap:5px;margin-bottom:5px">
      <div style="width:8px;height:8px;border-radius:50%;background:#10b981"></div>
      <span style="font-size:10px;color:#5a6070;flex:1">Matched</span>
      <span style="font-size:11px;font-weight:700;color:#1a1d2e">70%</span>
    </div>
    <div style="display:flex;align-items:center;gap:5px;margin-bottom:5px">
      <div style="width:8px;height:8px;border-radius:50%;background:#4a6cf7"></div>
      <span style="font-size:10px;color:#5a6070;flex:1">Pending</span>
      <span style="font-size:11px;font-weight:700;color:#1a1d2e">20%</span>
    </div>
    <div style="display:flex;align-items:center;gap:5px">
      <div style="width:8px;height:8px;border-radius:50%;background:#f59e0b"></div>
      <span style="font-size:10px;color:#5a6070;flex:1">Exception</span>
      <span style="font-size:11px;font-weight:700;color:#1a1d2e">10%</span>
    </div>
  </div>
</div>""", unsafe_allow_html=True)
        if st.button("Theo dõi Opportunity →", key="crm_b_s4", use_container_width=True):
            _navigate_skill("crm/opportunity")


# ─── Dashboard CSS ────────────────────────────────────────────────────────────

st.markdown("""<style>
/* ── Hide Streamlit chrome ─────────────────────────────────── */
#MainMenu { visibility: hidden !important; }
footer { display: none !important; }
.stDeployButton { display: none !important; }

/* ── Header: transparent, keep toolbar actions (bell + account) ── */
[data-testid="stHeader"] {
    background: transparent !important;
    border-bottom: none !important;
    box-shadow: none !important;
}
/* ── Hide top nav section ("Research" search bar) — Streamlit 1.58 ── */
[data-testid="stTopNavSection"],
[data-testid="stSidebarNav"],
[data-testid="stSidebarNavItems"],
[data-testid="stSidebarNavSeparator"],
[data-testid="stSidebarNavViewButton"],
[data-testid="stNavSectionHeader"] {
    display: none !important;
}

/* ── App & main area background ───────────────────────────── */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.stMain {
    background: #f0f2f8 !important;
}
.stMain .block-container {
    padding-top: 0.6rem !important;
    padding-left: 1.4rem !important;
    padding-right: 1.4rem !important;
    max-width: none !important;
}

/* ── Sidebar dark theme ────────────────────────────────────── */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] > div > div,
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    background: #15172b !important;
}
section[data-testid="stSidebarCollapsedControl"] {
    background: #15172b !important;
    border-right: 1px solid #1e2139 !important;
}
/* Sidebar scrollbar */
section[data-testid="stSidebar"] ::-webkit-scrollbar { width: 3px; }
section[data-testid="stSidebar"] ::-webkit-scrollbar-track { background: transparent; }
section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
    background: rgba(255,255,255,0.1); border-radius: 2px;
}

/* ── Sidebar text ──────────────────────────────────────────── */
section[data-testid="stSidebar"] .stMarkdown p {
    color: #9aa5c4 !important;
}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #6b7399 !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.07) !important;
    margin: 6px 0 !important;
}
section[data-testid="stSidebar"] p { margin-bottom: 0 !important; }

/* ── Sidebar API key input ─────────────────────────────────── */
section[data-testid="stSidebar"] .stTextInput input {
    background: rgba(255,255,255,0.05) !important;
    border: 0.5px solid rgba(255,255,255,0.12) !important;
    color: #e0e4f0 !important;
    font-size: 12px !important;
    border-radius: 7px !important;
}
section[data-testid="stSidebar"] .stTextInput input::placeholder { color: #404567 !important; }
section[data-testid="stSidebar"] .stTextInput label,
section[data-testid="stSidebar"] [data-testid="InputInstructions"] {
    color: #6b7399 !important;
}
section[data-testid="stSidebar"] button[aria-label="Show password text"],
section[data-testid="stSidebar"] button[aria-label="Hide password text"] {
    color: #6b7399 !important;
    background: transparent !important;
    border: none !important;
}

/* ── Active nav item: injected dynamically per skill below ────── */

/* ── Sidebar nav buttons (sub-skills) ──────────────────────── */
section[data-testid="stSidebar"] .stButton > button {
    -webkit-appearance: none !important;
    appearance: none !important;
    background-color: transparent !important;
    background-image: none !important;
    color: #3d4a6b !important;
    border: none !important;
    border-radius: 7px !important;
    text-align: left !important;
    justify-content: flex-start !important;
    font-size: 11px !important;
    font-weight: 400 !important;
    padding: 4px 9px 4px 28px !important;
    width: 100% !important;
    box-shadow: none !important;
    line-height: 1.45 !important;
    transition: background-color 0.1s, color 0.1s !important;
    cursor: pointer !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background-color: rgba(255,255,255,0.06) !important;
    color: #9aa5c4 !important;
    border: none !important;
    box-shadow: none !important;
}
/* ── Group header buttons (larger, icon via bg-image) ─────── */
section[data-testid="stSidebar"] [class*="st-key-grp_"] .stButton > button {
    font-size: 13px !important;
    font-weight: 600 !important;
    padding: 9px 12px 9px 34px !important;
    color: #8b9cc8 !important;
    text-align: left !important;
    justify-content: flex-start !important;
    background-repeat: no-repeat !important;
    background-position: 10px center !important;
    background-size: 17px 17px !important;
}
section[data-testid="stSidebar"] [class*="st-key-grp_"] .stButton > button p {
    text-align: left !important;
    width: 100% !important;
    color: inherit !important;
}
section[data-testid="stSidebar"] [class*="st-key-grp_"] .stButton > button:hover {
    background-color: rgba(255,255,255,0.06) !important;
    color: #c4ccf0 !important;
}
section[data-testid="stSidebar"] .stButton > button:focus {
    box-shadow: none !important;
    border: none !important;
    outline: none !important;
}
/* Strip monospace from button inner elements */
section[data-testid="stSidebar"] .stButton > button code,
section[data-testid="stSidebar"] .stButton > button p {
    font-family: inherit !important;
    font-size: 12px !important;
    background: transparent !important;
    padding: 0 !important;
    border: none !important;
    color: inherit !important;
    border-radius: 0 !important;
}

/* ── Chat input ────────────────────────────────────────────── */
[data-testid="stChatInput"] {
    border-radius: 12px !important;
    border: 0.5px solid #dde1ec !important;
    background: white !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06) !important;
}
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    border: none !important;
}
[data-testid="stChatInput"]:focus-within {
    border-color: #4f67f5 !important;
    box-shadow: 0 0 0 3px rgba(79,103,245,0.1) !important;
}

/* ── File uploader ─────────────────────────────────────────── */
[data-testid="stFileUploader"] {
    background: white !important;
    border: 1px dashed #dde1ec !important;
    border-radius: 10px !important;
}

/* ── Chat messages ─────────────────────────────────────────── */
[data-testid="stChatMessage"] {
    background: white !important;
    border: 0.5px solid #e8eaf2 !important;
    border-radius: 12px !important;
    padding: 12px 14px !important;
    margin-bottom: 8px !important;
}
[data-testid="stChatMessage"][data-testid*="user"] {
    background: #f7f8fd !important;
}

/* ── Expander ──────────────────────────────────────────────── */
[data-testid="stExpander"] {
    background: white !important;
    border: 0.5px solid #e8eaf2 !important;
    border-radius: 10px !important;
}
</style>""", unsafe_allow_html=True)

# ─── Sidebar nav SVG icons (monochrome, data URI) ────────────────────────────

_NAV_SVG_PATHS = {
    "research": (
        "%3Ccircle cx='11' cy='11' r='7'/%3E"
        "%3Cline x1='16.65' y1='16.65' x2='21' y2='21'/%3E"
    ),
    "monitor": "%3Cpolyline points='22 12 18 12 15 21 9 3 6 12 2 12'/%3E",
    "analyze": (
        "%3Cline x1='18' y1='20' x2='18' y2='10'/%3E"
        "%3Cline x1='12' y1='20' x2='12' y2='4'/%3E"
        "%3Cline x1='6' y1='20' x2='6' y2='14'/%3E"
        "%3Cline x1='2' y1='20' x2='22' y2='20'/%3E"
    ),
    "execute": "%3Cpolyline points='13 2 3 14 12 14 11 22 21 10 12 10 13 2'/%3E",
    "crm": (
        "%3Cpath d='M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2'/%3E"
        "%3Ccircle cx='9' cy='7' r='4'/%3E"
        "%3Cpath d='M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75'/%3E"
    ),
}

def _nav_svg_url(group_key: str, color: str = "8b9cc8") -> str:
    paths = _NAV_SVG_PATHS.get(group_key, "")
    return (
        f"url(\"data:image/svg+xml,"
        f"%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none'"
        f" stroke='%23{color}' stroke-width='1.75'"
        f" stroke-linecap='round' stroke-linejoin='round'%3E"
        f"{paths}%3C/svg%3E\")"
    )

_icon_css = "".join(
    f"section[data-testid='stSidebar'] [class*='st-key-grp_{g}'] .stButton > button "
    f"{{ background-image: {_nav_svg_url(g)} !important; }}\n"
    for g in _NAV_SVG_PATHS
)
st.markdown(f"<style>{_icon_css}</style>", unsafe_allow_html=True)

# ─── Session State ────────────────────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = {}
if "current_skill" not in st.session_state:
    st.session_state.current_skill = None
if "current_group" not in st.session_state:
    st.session_state.current_group = None

# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    # Logo + brand
    st.markdown("""
    <div style="padding:2px 0 14px;">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:7px;">
            <div style="width:38px;height:38px;border-radius:9px;flex-shrink:0;
                        background:linear-gradient(145deg,#060c1a,#0c1828);
                        display:flex;align-items:center;justify-content:center;
                        box-shadow:0 0 0 1px rgba(61,220,255,0.18),
                                   0 0 10px rgba(59,130,246,0.28);">
                <svg width="24" height="21" viewBox="0 0 44 36" fill="none"
                     style="filter:drop-shadow(0 0 2px rgba(96,165,250,0.5))">
                    <!-- Left hemisphere — dark blue -->
                    <path d="M22 6 L17 4 L12 4 L8 7 L5 11 L4 16 L6 21 L10 24 L16 25 L22 25"
                          stroke="#3b82f6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
                    <!-- Right hemisphere — cyan -->
                    <path d="M22 6 L27 4 L32 4 L36 7 L39 11 L40 16 L38 21 L34 24 L28 25 L22 25"
                          stroke="#22d3ee" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
                    <!-- Center divider -->
                    <line x1="22" y1="6" x2="22" y2="25" stroke="#60a5fa" stroke-width="1.3" opacity="0.7"/>
                    <!-- Left traces -->
                    <line x1="7"  y1="12" x2="20" y2="12" stroke="#3b82f6" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="6"  y1="17" x2="20" y2="17" stroke="#3b82f6" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="8"  y1="22" x2="20" y2="22" stroke="#3b82f6" stroke-width="1.5" stroke-linecap="round"/>
                    <!-- Right traces -->
                    <line x1="24" y1="12" x2="37" y2="12" stroke="#22d3ee" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="24" y1="17" x2="38" y2="17" stroke="#22d3ee" stroke-width="1.5" stroke-linecap="round"/>
                    <line x1="24" y1="22" x2="36" y2="22" stroke="#22d3ee" stroke-width="1.5" stroke-linecap="round"/>
                    <!-- Left nodes -->
                    <circle cx="7"  cy="12" r="2" fill="#3b82f6"/>
                    <circle cx="20" cy="12" r="2" fill="#60a5fa"/>
                    <circle cx="6"  cy="17" r="2" fill="#3b82f6"/>
                    <circle cx="20" cy="17" r="2" fill="#60a5fa"/>
                    <circle cx="8"  cy="22" r="2" fill="#3b82f6"/>
                    <circle cx="20" cy="22" r="2" fill="#60a5fa"/>
                    <!-- Right nodes -->
                    <circle cx="24" cy="12" r="2" fill="#22d3ee"/>
                    <circle cx="37" cy="12" r="2" fill="#38bdf8"/>
                    <circle cx="24" cy="17" r="2" fill="#22d3ee"/>
                    <circle cx="38" cy="17" r="2" fill="#38bdf8"/>
                    <circle cx="24" cy="22" r="2" fill="#22d3ee"/>
                    <circle cx="36" cy="22" r="2" fill="#38bdf8"/>
                </svg>
            </div>
            <div>
                <div style="font-size:14px;font-weight:600;color:#ffffff;letter-spacing:0.6px;
                            line-height:1.15;white-space:nowrap;">BD INTELLIGENCE</div>
                <div style="font-size:11px;font-weight:700;letter-spacing:2.5px;line-height:1.2;
                            white-space:nowrap;color:#22d3ee;">AGENT</div>
            </div>
        </div>
        <div style="display:flex;align-items:center;gap:4px;">
            <div style="width:5px;height:5px;border-radius:50%;background:#1D9E75;flex-shrink:0;"></div>
            <span style="font-size:9px;color:#1D9E75;letter-spacing:0.3px;">Active</span>
        </div>
        <div style="font-size:9px;color:#353d60;margin-top:2px;letter-spacing:0.2px;">AI Platform</div>
    </div>
    """, unsafe_allow_html=True)

    # API Key
    api_key = st.text_input(
        "API Key",
        type="password",
        value=os.getenv("LLM_API_KEY", ""),
        placeholder="AgentBase LLM API Key...",
        help="API Key từ GreenNode AgentBase LLM",
        label_visibility="collapsed",
    )
    if api_key:
        os.environ["LLM_API_KEY"] = api_key

    st.divider()

    # Skill navigation — group headers show overview page,
    # sub-skills expand only under the active group
    for group in SKILL_GROUPS:
        is_active_group = bool(
            (st.session_state.current_skill and st.session_state.current_skill.startswith(group["key"] + "/"))
            or st.session_state.get("current_group") == group["key"]
        )
        # Group header button → shows group overview page
        grp_label = group['label']
        if st.button(grp_label, key=f"grp_{group['key']}", use_container_width=True):
            if st.session_state.get("current_group") != group["key"] or st.session_state.current_skill:
                st.session_state.current_group = group["key"]
                st.session_state.current_skill = None
                st.session_state.messages = []
                st.session_state.uploaded_files = {}
                for _k in ("col_source", "col_status", "col_error"):
                    st.session_state.pop(_k, None)
                st.rerun()
        # Sub-skills: visible only when this group is active
        if is_active_group:
            for sub_key, label in group["skills"]:
                full_key = f"{group['key']}/{sub_key}"
                is_active = st.session_state.current_skill == full_key
                btn_text = f"▶  {label}" if is_active else label
                if st.button(btn_text, key=f"nav_{full_key}", use_container_width=True):
                    if not is_active:
                        st.session_state.current_skill = full_key
                        st.session_state.current_group = group["key"]
                        st.session_state.messages = []
                        st.session_state.uploaded_files = {}
                        for _k in ("col_source", "col_status", "col_error"):
                            st.session_state.pop(_k, None)
                        st.rerun()

    st.divider()

    if st.button("🗑  Xóa lịch sử chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.uploaded_files = {}
        for _k in ("col_source", "col_status", "col_error"):
            st.session_state.pop(_k, None)
        st.rerun()


# ─── Active nav highlight (dynamic CSS keyed to current skill) ───────────────

_active_group = (
    st.session_state.current_skill.split("/")[0] if st.session_state.current_skill
    else st.session_state.get("current_group")
)
if _active_group:
    _grp_key = f"st-key-grp_{_active_group}"
    _sub_css = ""
    if st.session_state.current_skill:
        _css_key = "st-key-nav_" + st.session_state.current_skill.replace("/", "-")
        _sub_css = f"""
section[data-testid="stSidebar"] .{_css_key} {{
    background: rgba(99,102,241,0.20) !important;
    border-radius: 7px !important;
    overflow: hidden !important;
}}
section[data-testid="stSidebar"] .{_css_key} .stButton > button p {{
    color: #a5b4fc !important;
    font-weight: 500 !important;
}}"""
    st.markdown(f"""<style>{_sub_css}
section[data-testid="stSidebar"] .{_grp_key} .stButton > button {{
    background-color: rgba(255,255,255,0.08) !important;
    background-image: {_nav_svg_url(_active_group, "ffffff")} !important;
    color: #ffffff !important;
}}
</style>""", unsafe_allow_html=True)

# ─── Main: Top Bar ────────────────────────────────────────────────────────────

skill_label, skill_subtitle, skill_placeholder = _skill_meta(
    st.session_state.current_skill
)

# Breadcrumb path
if st.session_state.current_skill:
    grp_key, sub_key = st.session_state.current_skill.split("/")
    grp_label = next(
        (g["label"] for g in SKILL_GROUPS if g["key"] == grp_key), grp_key
    )
    breadcrumb = f"{grp_label} / {skill_label}"
elif st.session_state.get("current_group"):
    _grp = st.session_state.current_group
    grp_label = next((g["label"] for g in SKILL_GROUPS if g["key"] == _grp), _grp)
    breadcrumb = grp_label
    skill_label = grp_label
    skill_subtitle = next(
        (f"Chọn công cụ từ {len(g['skills'])} skills bên dưới"
         for g in SKILL_GROUPS if g["key"] == _grp), ""
    )
else:
    breadcrumb = "Dashboard"

st.markdown(f"""
<div style="display:flex;align-items:center;gap:10px;
            background:white;border:0.5px solid #dde1ec;border-radius:12px;
            padding:8px 14px;margin-bottom:14px;
            box-shadow:0 1px 4px rgba(0,0,0,0.05);">
    <div style="flex:1;display:flex;align-items:center;gap:8px;
                background:#f4f6fb;border:0.5px solid #e5e7f0;
                border-radius:8px;padding:0 11px;height:31px;">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none"
             stroke="#9aa5c4" stroke-width="2.2" stroke-linecap="round">
            <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        <span style="font-size:12px;color:#9aa5c4;">{breadcrumb}</span>
    </div>
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none"
         stroke="#9aa5c4" stroke-width="1.8" stroke-linecap="round">
        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
        <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
    </svg>
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none"
         stroke="#9aa5c4" stroke-width="1.8" stroke-linecap="round">
        <circle cx="12" cy="12" r="3"/>
        <path d="M19.07 4.93a10 10 0 0 1 0 14.14M4.93 4.93a10 10 0 0 0 0 14.14"/>
    </svg>
    <div style="width:27px;height:27px;border-radius:50%;background:#3d5af1;
                display:flex;align-items:center;justify-content:center;
                font-size:9px;font-weight:600;color:white;flex-shrink:0;
                letter-spacing:0.5px;">BD</div>
</div>
""", unsafe_allow_html=True)

# ─── Main: Skill Title ────────────────────────────────────────────────────────

st.markdown(f"""
<div style="margin-bottom:16px;">
    <h2 style="font-size:20px;font-weight:600;color:#1a1d2e;margin:0 0 4px 0;
               letter-spacing:-0.2px;">{skill_label}</h2>
    <p style="font-size:12px;color:#9aa5c4;margin:0;">{skill_subtitle}</p>
</div>
""", unsafe_allow_html=True)

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _show_metrics(metrics: dict):
    total_gd     = metrics.get("total_gd")
    total_tpv    = metrics.get("total_tpv")
    success_gd   = metrics.get("success_gd")
    error_gd     = metrics.get("error_gd")
    success_rate = metrics.get("success_rate")
    error_rate   = metrics.get("error_rate")
    date_range   = metrics.get("date_range", "")

    if not any([total_gd, total_tpv]):
        return

    def _card(label, value_html, sub="", border_color="#e5e7f0"):
        sub_html = (
            f'<div style="font-size:10px;color:#9aa5c4;margin-top:4px;">{sub}</div>'
            if sub else ""
        )
        return (
            f'<div style="background:white;border:0.5px solid {border_color};'
            f'border-radius:11px;padding:14px 16px;min-width:0;">'
            f'<div style="font-size:10px;color:#9aa5c4;text-transform:uppercase;'
            f'letter-spacing:0.5px;margin-bottom:6px;">{label}</div>'
            f'{value_html}{sub_html}'
            f'</div>'
        )

    cards = []

    if total_gd is not None:
        val = (f'<div style="font-size:26px;font-weight:600;color:#1a1d2e;'
               f'line-height:1.1;">{total_gd:,}</div>')
        cards.append(_card("Tổng GD", val, date_range))

    if total_tpv is not None:
        val = (f'<div style="font-size:26px;font-weight:600;color:#1a1d2e;'
               f'line-height:1.1;">{total_tpv}</div>')
        cards.append(_card("Tổng TPV", val))

    if success_rate is not None and success_gd is not None and total_gd:
        val = (f'<div style="font-size:26px;font-weight:600;color:#15a870;'
               f'line-height:1.1;">{success_rate:.2f}%</div>')
        cards.append(_card("Tỷ lệ thành công", val,
                           f"{success_gd:,} / {total_gd:,} GD", "#c6f0de"))

    if error_gd is not None and total_gd:
        rate_str = f"{error_rate:.2f}%" if error_rate is not None else ""
        val = (f'<div style="font-size:26px;font-weight:600;color:#e04545;'
               f'line-height:1.1;">{error_gd:,}'
               f'<span style="font-size:13px;font-weight:400;margin-left:6px;">'
               f'/ {rate_str}</span></div>')
        cards.append(_card("Tỷ lệ lỗi", val, "Thất bại + chưa hoàn tất", "#f8d7d7"))

    if not cards:
        return

    cols_css = f"repeat({len(cards)}, 1fr)"
    html = (
        f'<div style="display:grid;grid-template-columns:{cols_css};'
        f'gap:12px;margin-bottom:14px;">'
        + "".join(cards) +
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def _render_legend(chart: dict):
    chart_type = chart.get("chart_type", "error")
    items = chart.get("legend_items", [])
    if not items:
        return

    if chart_type == "status":
        parts = []
        for item in items:
            dot = (
                f'<span style="display:inline-block;width:9px;height:9px;'
                f'border-radius:50%;background:{item["color"]};'
                f'margin-right:7px;flex-shrink:0;"></span>'
            )
            parts.append(
                f'<div style="display:flex;align-items:center;'
                f'margin-bottom:4px;font-size:12px;color:#4a5080;">'
                f'{dot}<span>{item["label"]} — {item["count"]:,} ({item["pct"]})</span>'
                f'</div>'
            )
        st.markdown(
            '<div style="padding:4px 8px;">' + "".join(parts) + "</div>",
            unsafe_allow_html=True,
        )
    else:
        parts = []
        for item in items:
            bar_w = item.get("bar_pct", 50)
            sq = (
                f'<span style="display:inline-block;width:9px;height:9px;'
                f'border-radius:2px;background:{item["color"]};'
                f'margin-right:6px;flex-shrink:0;"></span>'
            )
            desc_html = (
                f'<div style="font-size:11px;color:#888;margin:0 0 3px 15px;">'
                f'{item["desc"]}</div>'
                if item.get("desc") else ""
            )
            parts.append(
                f'<div style="margin-bottom:10px;">'
                f'<div style="display:flex;justify-content:space-between;'
                f'align-items:center;margin-bottom:2px;">'
                f'<span style="display:flex;align-items:center;">'
                f'{sq}<strong style="font-size:13px;">{item["code"]}</strong>'
                f'</span>'
                f'<span style="font-size:12px;color:{item["color"]};'
                f'font-weight:600;">{item["pct"]}</span>'
                f'</div>'
                f'{desc_html}'
                f'<div style="margin-left:15px;">'
                f'<div style="background:#eef0f7;border-radius:3px;height:4px;overflow:hidden;margin-bottom:2px;">'
                f'<div style="background:{item["color"]};height:4px;'
                f'width:{bar_w:.0f}%;border-radius:3px;"></div>'
                f'</div>'
                f'<div style="font-size:11px;color:#9aa5c4;">'
                f'{item["count"]} giao dịch</div>'
                f'</div>'
                f'</div>'
            )
        st.markdown(
            '<div style="padding:4px 8px;">' + "".join(parts) + "</div>",
            unsafe_allow_html=True,
        )


def _render_charts(chart_list, key_prefix: str):
    import plotly.io as pio

    _DONUT_TYPES = ("source", "status", "error")
    bar_charts   = [c for c in chart_list if c.get("chart_type") == "bar"]
    donut_charts = [c for c in chart_list if c.get("chart_type") in _DONUT_TYPES]
    other_charts = [c for c in chart_list
                    if c.get("chart_type") not in ("bar",) + _DONUT_TYPES]

    for j, chart in enumerate(bar_charts):
        st.markdown(
            f'<div style="background:white;border:0.5px solid #e5e7f0;'
            f'border-radius:11px;padding:14px 16px;margin-bottom:12px;">'
            f'<div style="font-size:12px;font-weight:500;color:#1a1d2e;'
            f'margin-bottom:10px;">{chart["title"]}</div>',
            unsafe_allow_html=True,
        )
        fig = pio.from_json(chart["fig_json"])
        st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}bar{j}")
        st.markdown("</div>", unsafe_allow_html=True)

    show_donuts = donut_charts or other_charts[:3]
    if show_donuts:
        n = min(len(show_donuts), 3)
        cols = st.columns(n)
        for i, chart in enumerate(show_donuts[:n]):
            with cols[i]:
                st.markdown(
                    f'<div style="background:white;border:0.5px solid #e5e7f0;'
                    f'border-radius:11px;padding:14px 16px;">'
                    f'<div style="font-size:12px;font-weight:500;color:#1a1d2e;'
                    f'margin-bottom:2px;">{chart["title"]}</div>',
                    unsafe_allow_html=True,
                )
                if chart.get("subtitle"):
                    st.markdown(
                        f'<p style="font-size:11px;color:#9aa5c4;margin:0 0 8px 0;">'
                        f'{chart["subtitle"]}</p>',
                        unsafe_allow_html=True,
                    )
                fig = pio.from_json(chart["fig_json"])
                st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}d{i}")
                if chart.get("legend_items"):
                    _render_legend(chart)
                st.markdown("</div>", unsafe_allow_html=True)


# ─── Group Overview Pages ─────────────────────────────────────────────────────

_cg = st.session_state.get("current_group")
if _cg and not st.session_state.current_skill:
    _ov_fn = {
        "research": _render_research_overview,
        "monitor":  _render_monitor_overview,
        "analyze":  _render_analyze_overview,
        "execute":  _render_execute_overview,
        "crm":      _render_crm_overview,
    }.get(_cg)
    if _ov_fn:
        _ov_fn()
        st.stop()

# ─── Chat History ─────────────────────────────────────────────────────────────

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("metrics"):
            _show_metrics(msg["metrics"])
        if msg.get("charts"):
            _render_charts(msg["charts"], key_prefix=f"hist_chart_{msg.get('_id', '')}")
        st.markdown(msg["content"])

# ─── Compose Area (File + Prompt) ─────────────────────────────────────────────

if st.session_state.uploaded_files:
    with st.container():
        cols = st.columns([6, 1])
        with cols[0]:
            file_list = ", ".join(
                f"📎 **{name}**" for name in st.session_state.uploaded_files
            )
            st.caption(f"Đính kèm: {file_list}")
        with cols[1]:
            if st.button("✕ Xóa file", key="clear_files", help="Xóa tất cả file đính kèm"):
                st.session_state.uploaded_files = {}
                st.rerun()

uploaded = st.file_uploader(
    "📎 Đính kèm file phân tích (Excel, CSV, PDF)",
    type=["xlsx", "xls", "csv", "pdf"],
    label_visibility="collapsed",
    help="Upload file báo cáo để phân tích cùng với câu hỏi của bạn",
)

if uploaded:
    content = uploaded.read()
    st.session_state.uploaded_files[uploaded.name] = content

# Column selector (shown for Analyze / Monitor skills with file uploads)
if st.session_state.uploaded_files:
    try:
        import pandas as pd
        from io import BytesIO

        fname, fcontent = next(iter(st.session_state.uploaded_files.items()))
        ext = fname.lower().rsplit(".", 1)[-1]
        if ext in ("xlsx", "xls"):
            _df_preview = pd.read_excel(BytesIO(fcontent), nrows=0)
        elif ext == "csv":
            _df_preview = pd.read_csv(BytesIO(fcontent), nrows=0)
        else:
            _df_preview = None
        if _df_preview is not None:
            _all_cols = ["(tự động)"] + list(_df_preview.columns)
            with st.expander("⚙️ Cấu hình cột biểu đồ", expanded=False):
                c1, c2, c3 = st.columns(3)
                with c1:
                    src_sel = st.selectbox(
                        "Cột Nguồn thanh toán (TPV)", _all_cols,
                        index=_all_cols.index(st.session_state.get("col_source", "(tự động)"))
                              if st.session_state.get("col_source") in _all_cols else 0,
                        key="sel_source",
                    )
                    st.session_state.col_source = None if src_sel == "(tự động)" else src_sel
                with c2:
                    sta_sel = st.selectbox(
                        "Cột Trạng thái GD", _all_cols,
                        index=_all_cols.index(st.session_state.get("col_status", "(tự động)"))
                              if st.session_state.get("col_status") in _all_cols else 0,
                        key="sel_status",
                    )
                    st.session_state.col_status = None if sta_sel == "(tự động)" else sta_sel
                with c3:
                    err_sel = st.selectbox(
                        "Cột Mã lỗi GD", _all_cols,
                        index=_all_cols.index(st.session_state.get("col_error", "(tự động)"))
                              if st.session_state.get("col_error") in _all_cols else 0,
                        key="sel_error",
                    )
                    st.session_state.col_error = None if err_sel == "(tự động)" else err_sel
    except Exception:
        pass

prompt = st.chat_input(skill_placeholder)

# Auto-fire prompt injected by Google Sheets connector
if not prompt and st.session_state.get("gs_pending_prompt"):
    prompt = st.session_state.pop("gs_pending_prompt")

# ─── Handle Submission ────────────────────────────────────────────────────────

if prompt:
    if not os.environ.get("LLM_API_KEY"):
        st.error("⚠️ Vui lòng nhập **AgentBase LLM API Key** trong sidebar trước khi sử dụng.")
        st.stop()

    display_parts = [prompt]
    current_files = list(st.session_state.uploaded_files.keys())
    if current_files:
        file_tags = "  ".join(f"📎 `{name}`" for name in current_files)
        display_parts.append(file_tags)
    display_prompt = "\n\n".join(display_parts)

    st.session_state.messages.append({"role": "user", "content": display_prompt})
    with st.chat_message("user"):
        st.markdown(display_prompt)

    agent_message = prompt
    if current_files:
        agent_message += f"\n\n[File đính kèm: {', '.join(current_files)}]"

    with st.chat_message("assistant"):
        from tools import generate_charts, generate_metrics, generate_bd_dashboard

        metrics = {}
        charts  = []
        _bd_dashboard_shown = False
        _col_src = st.session_state.get("col_source")
        _col_sta = st.session_state.get("col_status")
        _col_err = st.session_state.get("col_error")
        for fname, fcontent in st.session_state.uploaded_files.items():
            if fname.lower().rsplit(".", 1)[-1] in ("xlsx", "xls", "csv"):
                # Try full BD dashboard first (Google Sheets / BD tracking data)
                if not _bd_dashboard_shown:
                    _dash_html = generate_bd_dashboard(fcontent, fname)
                    if _dash_html:
                        import streamlit.components.v1 as _stc
                        _stc.html(_dash_html, height=720, scrolling=True)
                        _bd_dashboard_shown = True
                if not _bd_dashboard_shown:
                    if not metrics:
                        metrics = generate_metrics(fcontent, fname, status_col=_col_sta)
                    charts.extend(
                        generate_charts(fcontent, fname,
                                        source_col=_col_src,
                                        status_col=_col_sta,
                                        error_col=_col_err)
                    )

        if not _bd_dashboard_shown:
            if metrics:
                _show_metrics(metrics)
            if charts:
                _render_charts(charts, key_prefix="new_chart_")

        status_area   = st.empty()
        response_area = st.empty()
        tool_log      = []

        def on_tool_call(name, inp):
            icons = {"web_search": "🔍", "analyze_file": "📊", "fetch_url": "🌐"}
            icon  = icons.get(name, "⚙️")
            if name == "web_search":
                msg = f"{icon} Tìm kiếm: _{inp.get('query', '')}_"
            elif name == "analyze_file":
                msg = f"{icon} Đọc file: _{inp.get('filename', '')}_"
            elif name == "fetch_url":
                msg = f"{icon} Fetch URL: _{inp.get('url', '')}_"
            else:
                msg = f"{icon} {name}"
            tool_log.append(msg)
            status_area.markdown("\n\n".join(tool_log))

        try:
            from agent import run_agent

            result = run_agent(
                agent_message,
                uploaded_files=st.session_state.uploaded_files or None,
                on_tool_call=on_tool_call,
                skill=st.session_state.current_skill,
            )
            status_area.empty()
            response_area.markdown(result)

            msg_id = str(len(st.session_state.messages))
            st.session_state.messages.append({
                "role": "assistant",
                "content": result,
                "charts": charts,
                "metrics": metrics,
                "_id": msg_id,
            })

        except Exception as e:
            status_area.empty()
            err_msg = f"❌ Lỗi: {str(e)}"
            response_area.error(err_msg)
            st.session_state.messages.append({"role": "assistant", "content": err_msg})
