"""
BD Intelligence Agent — Streamlit UI
Run: streamlit run app.py
"""
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ─── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="BD Intelligence Agent",
    page_icon="🎯",
    layout="wide",
)

# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🎯 BD Intelligence Agent")
    st.caption("Powered by AgentBase LLM")
    st.divider()

    api_key = st.text_input(
        "🔑 AgentBase LLM API Key",
        type="password",
        value=os.getenv("LLM_API_KEY", ""),
        help="API Key từ GreenNode AgentBase LLM",
    )
    if api_key:
        os.environ["LLM_API_KEY"] = api_key

    st.divider()
    st.markdown("### 📌 Hướng dẫn sử dụng")
    st.markdown(
        """
**Use Case 1 — Nghiên cứu thương hiệu:**
Nhập tên thương hiệu → nhận báo cáo đầy đủ
> _Quy mô · Sản phẩm · Giá · Hành vi tiêu dùng · Tệp khách · Solution_

**Use Case 2 — Phân tích doanh thu:**
Upload file → nhập câu hỏi → gửi
> _VD: "Phân tích % doanh thu theo từng kênh"_
        """
    )

    st.divider()
    if st.button("🗑️ Xóa lịch sử chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.uploaded_files = {}
        st.session_state.pop("col_source", None)
        st.session_state.pop("col_status", None)
        st.session_state.pop("col_error", None)
        st.rerun()

# ─── Session State ────────────────────────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = {}

# ─── Header ───────────────────────────────────────────────────────────────────

st.markdown("# 🎯 BD Intelligence Agent")
st.caption("Tìm kiếm & phân tích thông tin cho Business Development")

# ─── Helpers ──────────────────────────────────────────────────────────────────

def _show_metrics(metrics: dict):
    total_gd    = metrics.get("total_gd")
    total_tpv   = metrics.get("total_tpv")
    success_gd  = metrics.get("success_gd")
    error_gd    = metrics.get("error_gd")
    success_rate = metrics.get("success_rate")
    error_rate   = metrics.get("error_rate")
    date_range   = metrics.get("date_range", "")

    if not any([total_gd, total_tpv]):
        return

    def _card(label, value_html, subtitle=""):
        sub = f'<p style="font-size:12px;color:#888;margin:4px 0 0 0;">{subtitle}</p>' if subtitle else ""
        return (
            f'<div style="background:var(--color-background-secondary);'
            f'border-radius:12px;padding:16px 20px;min-width:0;">'
            f'<p style="font-size:13px;color:#888;margin:0 0 6px 0;font-weight:400;">{label}</p>'
            f'{value_html}'
            f'{sub}'
            f'</div>'
        )

    cards = []

    if total_gd is not None:
        val = f'<p style="font-size:28px;font-weight:600;color:var(--color-text-primary);margin:0;">{total_gd:,}</p>'
        cards.append(_card("Tổng GD", val, date_range))

    if total_tpv is not None:
        val = f'<p style="font-size:28px;font-weight:600;color:var(--color-text-primary);margin:0;">{total_tpv}</p>'
        cards.append(_card("Tổng TPV", val))

    if error_gd is not None and total_gd:
        rate_str = f"{error_rate:.2f}%" if error_rate is not None else ""
        val = (f'<p style="font-size:28px;font-weight:600;color:#E24B4A;margin:0;">'
               f'{error_gd:,}'
               f'<span style="font-size:15px;font-weight:400;color:#E24B4A;margin-left:8px;">/ {rate_str}</span>'
               f'</p>')
        cards.append(_card("GD lỗi", val, "Thất bại + chưa hoàn tất"))

    if success_rate is not None and success_gd is not None and total_gd:
        val = (f'<p style="font-size:28px;font-weight:600;color:#1D9E75;margin:0;">'
               f'{success_rate:.2f}%'
               f'</p>')
        cards.append(_card("Tỷ lệ thành công", val,
                           f"{success_gd:,} / {total_gd:,} GD"))

    if not cards:
        return

    cols_css = f"repeat({len(cards)}, 1fr)"
    html = (f'<div style="display:grid;grid-template-columns:{cols_css};'
            f'gap:16px;margin-bottom:8px;">'
            + "".join(cards) +
            f'</div>')
    st.markdown(html, unsafe_allow_html=True)


def _render_legend(chart: dict):
    chart_type = chart.get('chart_type', 'error')
    items = chart.get('legend_items', [])
    if not items:
        return

    if chart_type == 'status':
        parts = []
        for item in items:
            dot = (f'<span style="display:inline-block;width:10px;height:10px;'
                   f'border-radius:50%;background:{item["color"]};'
                   f'margin-right:8px;flex-shrink:0;"></span>')
            parts.append(
                f'<div style="display:flex;align-items:center;'
                f'margin-bottom:5px;font-size:13px;color:#333;">'
                f'{dot}<span>{item["label"]} — {item["count"]:,} ({item["pct"]})</span>'
                f'</div>'
            )
        st.markdown('<div style="padding:4px 8px;">' + ''.join(parts) + '</div>',
                    unsafe_allow_html=True)

    else:  # error / source — code + pct, progress bar, count
        parts = []
        for item in items:
            bar_w = item.get('bar_pct', 50)
            sq = (f'<span style="display:inline-block;width:10px;height:10px;'
                  f'border-radius:2px;background:{item["color"]};'
                  f'margin-right:6px;flex-shrink:0;"></span>')
            desc_html = (
                f'<div style="font-size:12px;color:#555;margin:0 0 4px 16px;">'
                f'{item["desc"]}</div>'
                if item.get("desc") else ""
            )
            parts.append(
                f'<div style="margin-bottom:10px;">'
                f'<div style="display:flex;justify-content:space-between;'
                f'align-items:center;margin-bottom:2px;">'
                f'<span style="display:flex;align-items:center;">'
                f'{sq}<strong style="font-size:14px;">{item["code"]}</strong>'
                f'</span>'
                f'<span style="font-size:13px;color:{item["color"]};'
                f'font-weight:600;">{item["pct"]}</span>'
                f'</div>'
                f'{desc_html}'
                f'<div style="margin-left:16px;">'
                f'<div style="background:#e8e8e8;border-radius:3px;height:4px;'
                f'overflow:hidden;margin-bottom:2px;">'
                f'<div style="background:{item["color"]};height:4px;'
                f'width:{bar_w:.0f}%;border-radius:3px;"></div>'
                f'</div>'
                f'<div style="font-size:11px;color:#888;">'
                f'{item["count"]} giao dịch</div>'
                f'</div>'
                f'</div>'
            )
        st.markdown('<div style="padding:4px 8px;">' + ''.join(parts) + '</div>',
                    unsafe_allow_html=True)


def _render_charts(chart_list, key_prefix: str):
    import plotly.io as pio

    _DONUT_TYPES = ('source', 'status', 'error')
    bar_charts   = [c for c in chart_list if c.get('chart_type') == 'bar']
    donut_charts = [c for c in chart_list if c.get('chart_type') in _DONUT_TYPES]
    other_charts = [c for c in chart_list
                    if c.get('chart_type') not in ('bar',) + _DONUT_TYPES]

    # Full-width bar charts
    for j, chart in enumerate(bar_charts):
        st.markdown(f"**{chart['title']}**")
        fig = pio.from_json(chart["fig_json"])
        st.plotly_chart(fig, use_container_width=True,
                        key=f"{key_prefix}bar{j}")

    # Donut charts — up to 3 side-by-side
    show_donuts = donut_charts or other_charts[:3]
    if show_donuts:
        n = min(len(show_donuts), 3)
        cols = st.columns(n)
        for i, chart in enumerate(show_donuts[:n]):
            with cols[i]:
                st.markdown(f"**{chart['title']}**")
                if chart.get('subtitle'):
                    st.markdown(
                        f'<p style="font-size:12px;color:#666;'
                        f'margin-top:-10px;margin-bottom:4px;">'
                        f'{chart["subtitle"]}</p>',
                        unsafe_allow_html=True
                    )
                fig = pio.from_json(chart["fig_json"])
                st.plotly_chart(fig, use_container_width=True,
                                key=f"{key_prefix}d{i}")
                if chart.get("legend_items"):
                    _render_legend(chart)


# ─── Chat History ─────────────────────────────────────────────────────────────

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("metrics"):
            _show_metrics(msg["metrics"])
        if msg.get("charts"):
            _render_charts(msg["charts"], key_prefix=f"hist_chart_{msg.get('_id','')}")
        st.markdown(msg["content"])

# ─── Compose Area (File + Prompt) ─────────────────────────────────────────────

# Show currently attached files with remove option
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

# File uploader — compact, right above chat input
uploaded = st.file_uploader(
    "📎 Đính kèm file phân tích (Excel, CSV, PDF)",
    type=["xlsx", "xls", "csv", "pdf"],
    label_visibility="collapsed",
    help="Upload file báo cáo doanh thu để phân tích cùng với câu hỏi của bạn",
)

if uploaded:
    content = uploaded.read()
    st.session_state.uploaded_files[uploaded.name] = content

# ── Column selector (shown after file upload) ──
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
                    src_sel = st.selectbox("Cột Nguồn thanh toán (TPV)",
                                           _all_cols,
                                           index=_all_cols.index(st.session_state.get("col_source", "(tự động)"))
                                                 if st.session_state.get("col_source") in _all_cols else 0,
                                           key="sel_source")
                    st.session_state.col_source = None if src_sel == "(tự động)" else src_sel
                with c2:
                    sta_sel = st.selectbox("Cột Trạng thái GD",
                                           _all_cols,
                                           index=_all_cols.index(st.session_state.get("col_status", "(tự động)"))
                                                 if st.session_state.get("col_status") in _all_cols else 0,
                                           key="sel_status")
                    st.session_state.col_status = None if sta_sel == "(tự động)" else sta_sel
                with c3:
                    err_sel = st.selectbox("Cột Mã lỗi GD",
                                           _all_cols,
                                           index=_all_cols.index(st.session_state.get("col_error", "(tự động)"))
                                                 if st.session_state.get("col_error") in _all_cols else 0,
                                           key="sel_error")
                    st.session_state.col_error = None if err_sel == "(tự động)" else err_sel
    except Exception:
        pass

# Chat input
placeholder = "Nhập câu hỏi hoặc tên thương hiệu... (VD: Phân tích doanh thu theo kênh)"
prompt = st.chat_input(placeholder)

# ─── Handle Submission ────────────────────────────────────────────────────────

if prompt:
    if not os.environ.get("LLM_API_KEY"):
        st.error("⚠️ Vui lòng nhập **AgentBase LLM API Key** trong sidebar trước khi sử dụng.")
        st.stop()

    # Build display message (prompt + attached files)
    display_parts = [prompt]
    current_files = list(st.session_state.uploaded_files.keys())
    if current_files:
        file_tags = "  ".join(f"📎 `{name}`" for name in current_files)
        display_parts.append(file_tags)
    display_prompt = "\n\n".join(display_parts)

    st.session_state.messages.append({"role": "user", "content": display_prompt})
    with st.chat_message("user"):
        st.markdown(display_prompt)

    # Build agent message
    agent_message = prompt
    if current_files:
        agent_message += f"\n\n[File đính kèm: {', '.join(current_files)}]"

    # Run agent
    with st.chat_message("assistant"):
        from tools import generate_charts, generate_metrics

        # ── 1. Visualize trước (từ file đính kèm) ──
        metrics = {}
        charts = []
        _col_src = st.session_state.get("col_source")
        _col_sta = st.session_state.get("col_status")
        _col_err = st.session_state.get("col_error")
        for fname, fcontent in st.session_state.uploaded_files.items():
            if fname.lower().rsplit(".", 1)[-1] in ("xlsx", "xls", "csv"):
                if not metrics:
                    metrics = generate_metrics(fcontent, fname, status_col=_col_sta)
                charts.extend(generate_charts(fcontent, fname,
                                              source_col=_col_src,
                                              status_col=_col_sta,
                                              error_col=_col_err))

        if metrics:
            _show_metrics(metrics)
        if charts:
            _render_charts(charts, key_prefix="new_chart_")

        # ── 2. Agent response bên dưới ──
        status_area = st.empty()
        response_area = st.empty()

        tool_log = []

        def on_tool_call(name, inp):
            icons = {"web_search": "🔍", "analyze_file": "📊", "fetch_url": "🌐"}
            icon = icons.get(name, "⚙️")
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
