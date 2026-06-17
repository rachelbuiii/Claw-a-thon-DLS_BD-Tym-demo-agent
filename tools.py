"""
BD Agent Tools — web search, file analysis, URL fetching
"""
import json
import pandas as pd
import pdfplumber
import requests
from io import BytesIO

# ─── Error Code Map ───────────────────────────────────────────────────────────

_ERROR_CODES = {
    '-5025': ('Không đủ số dư',
              'Tài khoản không đủ số dư'),
    '-5031': ('Thẻ hết hạn',
              'Thẻ hết hạn sử dụng, vui lòng liên hệ ngân hàng phát hành thẻ để được hỗ trợ'),
    '-5033': ('Thẻ không HĐ',
              'Thẻ không hoạt động, vui lòng liên hệ ngân hàng phát hành thẻ để được hỗ trợ'),
    '-3155': ('Chưa nhận TT NH',
              'Hệ thống chưa nhận được thông tin thanh toán từ ngân hàng'),
}
_ERROR_SHORT   = {k: v[0] for k, v in _ERROR_CODES.items()}
_ERROR_FULL    = {k: v[1] for k, v in _ERROR_CODES.items()}
_ERROR_DEFAULT_SHORT = 'Lỗi khác'
_ERROR_DEFAULT_FULL  = 'Thông tin thẻ không chính xác, vui lòng nhập lại'

# ─── Web Search ───────────────────────────────────────────────────────────────

def web_search(query: str, max_results: int = 8) -> str:
    """Search the web using DuckDuckGo (no API key needed)."""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return "Không tìm thấy kết quả nào."

        output = []
        for r in results:
            output.append(f"Tiêu đề: {r['title']}\nNội dung: {r['body']}\nURL: {r['href']}")
        return "\n---\n".join(output)

    except Exception as e:
        return f"Lỗi khi tìm kiếm: {str(e)}"


# ─── File Analysis ────────────────────────────────────────────────────────────

def analyze_file(file_content: bytes, filename: str) -> str:
    """Parse Excel, CSV, or PDF and return structured text for the agent."""
    try:
        ext = filename.lower().rsplit(".", 1)[-1]

        if ext in ("xlsx", "xls"):
            # Try reading all sheets
            xls = pd.ExcelFile(BytesIO(file_content))
            parts = []
            for sheet in xls.sheet_names:
                df = pd.read_excel(BytesIO(file_content), sheet_name=sheet)
                parts.append(f"[Sheet: {sheet}]\n{_df_to_text(df)}")
            return "\n\n".join(parts)

        elif ext == "csv":
            df = pd.read_csv(BytesIO(file_content))
            return _df_to_text(df)

        elif ext == "pdf":
            text_parts = []
            with pdfplumber.open(BytesIO(file_content)) as pdf:
                for i, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ""
                    # Extract tables if present
                    tables = page.extract_tables()
                    table_text = ""
                    for table in tables:
                        if table and len(table) > 1:
                            try:
                                df = pd.DataFrame(table[1:], columns=table[0])
                                table_text += f"\n[Bảng trang {i}]\n{df.to_string(index=False)}\n"
                            except Exception:
                                pass
                    text_parts.append(f"--- Trang {i} ---\n{page_text}{table_text}")
            return "\n".join(text_parts)[:15000]

        else:
            return f"Định dạng '{ext}' chưa được hỗ trợ. Vui lòng dùng xlsx, csv hoặc pdf."

    except Exception as e:
        return f"Lỗi khi đọc file '{filename}': {str(e)}"


def _df_to_text(df: pd.DataFrame, max_chars: int = 12000) -> str:
    """
    Convert dataframe to a token-efficient summary for the agent.
    Sends statistics + value counts + sample rows instead of full raw dump.
    """
    parts = []

    # Overview
    parts.append(f"Tổng số dòng: {len(df)} | Số cột: {len(df.columns)}")
    parts.append(f"Các cột: {', '.join(str(c) for c in df.columns)}")

    # Numeric stats
    num_cols = df.select_dtypes(include="number").columns.tolist()
    if num_cols:
        parts.append("\n[Thống kê số liệu]")
        parts.append(df[num_cols].describe().round(2).to_string())

        # Column totals
        totals = {c: df[c].sum() for c in num_cols}
        parts.append("\n[Tổng cộng] " + " | ".join(f"{c}: {v:,.0f}" for c, v in totals.items()))

    # Categorical value counts (top 10 per column)
    cat_cols = [c for c in df.columns
                if pd.api.types.is_object_dtype(df[c]) or pd.api.types.is_string_dtype(df[c])]
    if cat_cols:
        parts.append("\n[Phân bổ theo cột phân loại]")
        for col in cat_cols[:6]:  # limit to 6 categorical cols
            vc = df[col].value_counts().head(10)
            total = len(df)
            rows = [f"  {v}: {c} ({c/total*100:.1f}%)" for v, c in vc.items()]
            parts.append(f"{col}:\n" + "\n".join(rows))

    # Date columns — range
    for col in df.columns:
        if any(k in str(col).lower() for k in ['date', 'ngày', 'time', 'thời gian', 'created']):
            try:
                parsed = pd.to_datetime(df[col], errors='coerce').dropna()
                if len(parsed) > 0:
                    parts.append(f"\n[Khoảng thời gian] {col}: {parsed.min().date()} → {parsed.max().date()}")
            except Exception:
                pass

    # Sample rows (first 20)
    parts.append(f"\n[Mẫu dữ liệu — 20 dòng đầu]")
    parts.append(df.head(20).to_string(index=False))

    result = "\n".join(parts)

    # Hard truncate to stay within context budget
    if len(result) > max_chars:
        result = result[:max_chars] + f"\n\n[... đã cắt bớt, tổng {len(df)} dòng]"

    return result


# ─── Chart Generator ──────────────────────────────────────────────────────────

def generate_charts(file_content: bytes, filename: str,
                    source_col=None, status_col=None, error_col=None) -> list:
    """
    Auto-detect columns and generate Plotly figures from tabular data.
    Returns list of {"title": str, "fig_json": str} dicts (max 6 charts).
    """
    try:
        import plotly.express as px
    except ImportError:
        return []

    ext = filename.lower().rsplit(".", 1)[-1]
    try:
        if ext in ("xlsx", "xls"):
            df = pd.read_excel(BytesIO(file_content))
        elif ext == "csv":
            df = pd.read_csv(BytesIO(file_content))
        else:
            return []
    except Exception:
        return []

    if df is None or df.empty or len(df) < 2:
        return []

    import unicodedata as _ud
    def _norm(s):
        return _ud.normalize('NFKC', str(s)).lower().strip()

    col_lower = {c: _norm(c) for c in df.columns}
    charts = []

    # ── Detect semantic columns ──
    money_kw   = ['amount', 'tien', 'doanh', 'revenue', 'value', 'gia tri', 'so tien',
                  'tong tien', 'price', 'fee', 'phi', 'charge', 'tpv', 'gmv', 'vnd',
                  'tiền', 'giá trị', 'số tiền', 'tổng tiền', 'phí']
    date_kw    = ['date', 'ngay', 'thoi gian', 'time', 'thang', 'day', 'month', 'year',
                  'created', 'ngày', 'thời gian', 'tháng']
    source_kw  = ['nguon thanh toan', 'nguon', 'payment source', 'payment_method',
                  'phuong thuc', 'loai the', 'kenh', 'channel', 'source', 'method',
                  'nguồn thanh toán', 'nguồn', 'phương thức', 'loại thẻ', 'kênh',
                  'wallet', 'vi', 'ví', 'instrument', 'issuer']
    cat_kw     = ['loai', 'type', 'category', 'danh muc', 'nhom', 'group', 'segment',
                  'loại', 'danh mục', 'nhóm']
    status_kw  = ['trang thai', 'trang thai gd', 'status', 'result', 'ket qua',
                  'state', 'tinh trang',
                  'trạng thái', 'trạng thái gd', 'kết quả', 'tình trạng']
    error_kw   = ['ma loi', 'error_code', 'error', 'loi', 'response_code',
                  'reason_code', 'fail_reason', 'reason',
                  'mã lỗi', 'lỗi']
    count_kw   = ['count', 'giao dich', 'sl_gd', 'quantity', 'txn_count',
                  'so luong', 'cnt', 'num_txn', 'total_txn',
                  'giao dịch', 'số lượng']
    merch_kw   = ['merchant', 'thuong hieu', 'brand', 'ten', 'name', 'shop', 'store',
                  'cua hang', 'doi tac', 'partner',
                  'thương hiệu', 'tên', 'cửa hàng', 'đối tác']

    # Normalize all keywords for consistent comparison
    source_kw  = [_norm(k) for k in source_kw]
    status_kw  = [_norm(k) for k in status_kw]
    error_kw   = [_norm(k) for k in error_kw]
    money_kw   = [_norm(k) for k in money_kw]
    date_kw    = [_norm(k) for k in date_kw]
    count_kw   = [_norm(k) for k in count_kw]
    merch_kw   = [_norm(k) for k in merch_kw]

    def _is_str(s):
        return pd.api.types.is_object_dtype(s) or pd.api.types.is_string_dtype(s)

    def _col_matches(c, kw_list):
        return any(k in col_lower[c] for k in kw_list)

    num_cols    = df.select_dtypes(include='number').columns.tolist()
    money_cols  = ([c for c in num_cols if _col_matches(c, money_kw)]
                   or (num_cols[:1] if num_cols else []))
    date_cols   = [c for c in df.columns if _col_matches(c, date_kw)]
    # Source: prefer low-cardinality columns (payment type > store name)
    source_cols = sorted(
        [c for c in df.columns if _is_str(df[c])
         and _col_matches(c, source_kw) and 2 <= df[c].nunique() <= 30],
        key=lambda c: df[c].nunique()
    )
    cat_cols    = [c for c in df.columns if _is_str(df[c])
                   and _col_matches(c, ['loai', 'type', 'category', 'danh muc', 'nhom', 'group', 'segment'])
                   and 2 <= df[c].nunique() <= 20]
    _status_val_kw = [_norm(k) for k in [
        'thành công', 'thanh cong', 'thất bại', 'that bai',
        'chưa hoàn tất', 'chua hoan tat', 'success', 'failed',
        'fail', 'pending', 'declined', 'rejected', 'completed']]
    # Allow any dtype for status (can be numeric 0/1/2)
    status_cols = [c for c in df.columns
                   if _col_matches(c, status_kw) and 2 <= df[c].nunique() <= 15]
    if not status_cols:
        for c in df.columns:
            if not _is_str(df[c]) or not (2 <= df[c].nunique() <= 15):
                continue
            sample = [_norm(v) for v in df[c].dropna().astype(str).tolist()[:200]]
            if any(any(k in v for k in _status_val_kw) for v in sample):
                status_cols.append(c)
                break

    _excl = set(source_cols + status_cols)
    error_cols = [c for c in df.columns if c not in _excl
                  and _col_matches(c, error_kw) and df[c].nunique() <= 50]
    if not error_cols:
        import re as _re
        _err_pat = _re.compile(r'^-?\d{3,6}$')
        for c in df.columns:
            if c in _excl or df[c].nunique() < 2 or df[c].nunique() > 50:
                continue
            sample = df[c].dropna().astype(str).str.strip().tolist()[:100]
            if sum(bool(_err_pat.match(v)) for v in sample) / max(len(sample), 1) > 0.3:
                error_cols.append(c)
                break
    count_cols  = [c for c in num_cols if c not in money_cols and _col_matches(c, count_kw)]
    merch_cols  = [c for c in df.columns if _is_str(df[c])
                   and _col_matches(c, merch_kw) and df[c].nunique() <= 100]

    # ── Override with explicitly selected columns ──
    if source_col and source_col in df.columns:
        source_cols = [source_col] + [c for c in source_cols if c != source_col]
    if status_col and status_col in df.columns:
        status_cols = [status_col] + [c for c in status_cols if c != status_col]
    if error_col and error_col in df.columns:
        error_cols = [error_col] + [c for c in error_cols if c != error_col]

    _BAR_LAYOUT = dict(
        height=380, margin=dict(t=10, b=48, l=56, r=16),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12)
    )
    _DONUT_LAYOUT = dict(
        height=300, margin=dict(t=10, b=10, l=10, r=10),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12), showlegend=False
    )

    def _normalize_payment_src(val):
        v = str(val).lower()
        if any(k in v for k in ['qrpay', 'qr pay', 'qr đa năng', 'qr_pay']):
            return 'QR đa năng'
        if any(k in v for k in ['app', 'ví', 'wallet', 'zalopay', 'zalo pay', 'số dư']):
            return 'Số dư ví'
        if any(k in v for k in ['atm', 'domestic', 'thẻ atm', 'nội địa', 'napas']):
            return 'Thẻ ATM'
        if any(k in v for k in ['visa', 'master', 'jcb', 'quốc tế', 'international', 'credit']):
            return 'Thẻ quốc tế'
        return 'Khác'

    # Chart 1: Stacked bar — TPV daily by payment source (full-width)
    if date_cols and money_cols and source_cols:
        date_col, amt, src = date_cols[0], money_cols[0], source_cols[0]
        try:
            tmp = df.copy()
            tmp[date_col] = pd.to_datetime(tmp[date_col], errors='coerce')
            tmp = tmp.dropna(subset=[date_col])
            if len(tmp) >= 3:
                # Normalize high-cardinality source columns to payment type categories
                if tmp[src].nunique() > 6:
                    tmp['_nguon_tt'] = tmp[src].apply(_normalize_payment_src)
                    src_col = '_nguon_tt'
                else:
                    src_col = src
                grp = tmp.groupby([tmp[date_col].dt.date, src_col])[amt].sum().reset_index()
                grp.columns = [date_col, src_col, amt]
                fig = px.bar(grp, x=date_col, y=amt, color=src_col,
                             text_auto='.3s', barmode='stack',
                             color_discrete_sequence=px.colors.qualitative.Set2)
                fig.update_traces(textposition='inside', textfont_size=10)
                fig.update_layout(
                    **_BAR_LAYOUT,
                    legend=dict(orientation='h', yanchor='bottom', y=1.02,
                                xanchor='left', x=0)
                )
                charts.append({
                    "title": "TPV DAILY THEO NGUỒN THANH TOÁN",
                    "chart_type": "bar",
                    "fig_json": fig.to_json()
                })
        except Exception:
            pass

    # Chart 1b: Donut — payment source distribution (aggregate)
    _SRC_COLORS = ['#3266ad', '#1D9E75', '#BA7517', '#E24B4A', '#73726c', '#9B59B6']
    if source_cols:
        src = source_cols[0]
        try:
            tmp2 = df.copy()
            if tmp2[src].nunique() > 6:
                tmp2['_nguon_tt'] = tmp2[src].apply(_normalize_payment_src)
                src2 = '_nguon_tt'
            else:
                src2 = src
            vc = tmp2[src2].value_counts().reset_index()
            vc.columns = [src2, 'count']
            total_src = int(vc['count'].sum())
            if len(vc) >= 2:
                colors = _SRC_COLORS[:len(vc)]
                fig = px.pie(vc, values='count', names=src2, hole=0.52,
                             color_discrete_sequence=colors)
                fig.update_traces(textinfo='none')
                fig.update_layout(**_DONUT_LAYOUT)
                top_row = vc.iloc[0]
                top_pct = top_row['count'] / total_src * 100
                fig.add_annotation(
                    text=f"<b>{top_pct:.1f}%</b><br>{str(top_row[src2])[:10]}",
                    x=0.5, y=0.5, xref="paper", yref="paper",
                    showarrow=False, align="center",
                    font=dict(size=13, color=colors[0])
                )
                legend_items = []
                max_cnt = int(vc['count'].max())
                for idx, (_, row) in enumerate(vc.iterrows()):
                    cnt = int(row['count'])
                    legend_items.append({
                        "color": colors[idx % len(colors)],
                        "code": str(row[src2]),
                        "desc": "",
                        "count": cnt,
                        "pct": f"{cnt / total_src * 100:.1f}%",
                        "bar_pct": cnt / max_cnt * 100,
                    })
                charts.append({
                    "title": "PHÂN BỔ NGUỒN THANH TOÁN",
                    "subtitle": f"Tổng GD: {total_src:,}",
                    "chart_type": "source",
                    "fig_json": fig.to_json(),
                    "legend_items": legend_items,
                })
        except Exception:
            pass

    # Chart 2: Donut — transaction status with center annotation + legend below
    _STATUS_COLORS = ['#4472C4', '#BFBFBF', '#ED7D31', '#FF4444']
    if status_cols:
        sc = status_cols[0]
        try:
            if count_cols:
                cnt_col = count_cols[0]
                grp = df.groupby(sc)[cnt_col].sum().reset_index()
                total = int(grp[cnt_col].sum())
                val_col = cnt_col
            else:
                vc = df[sc].value_counts().reset_index()
                vc.columns = [sc, 'count']
                grp = vc
                total = len(df)
                val_col = 'count'
            fig = px.pie(grp, values=val_col, names=sc,
                         hole=0.52,
                         color_discrete_sequence=_STATUS_COLORS)
            fig.update_traces(textinfo='none')
            fig.update_layout(**_DONUT_LAYOUT)
            ok_mask = grp[sc].astype(str).str.lower().str.contains(
                'thành công|thanh cong|success|true|completed|approved',
                regex=True, na=False)
            ok_rows = grp[ok_mask]
            if len(ok_rows) > 0:
                ok_cnt = int(ok_rows[val_col].sum())
                ok_pct = ok_cnt / total * 100
                fig.add_annotation(
                    text=f"<b>{ok_pct:.2f}%</b><br>thành công",
                    x=0.5, y=0.5, xref="paper", yref="paper",
                    showarrow=False, align="center",
                    font=dict(size=14, color="#4472C4")
                )
            legend_items = []
            for idx, (_, row) in enumerate(grp.iterrows()):
                cnt = int(row[val_col])
                pct = cnt / total * 100
                legend_items.append({
                    "color": _STATUS_COLORS[idx % len(_STATUS_COLORS)],
                    "label": str(row[sc]),
                    "count": cnt,
                    "pct": f"{pct:.2f}%",
                })
            charts.append({
                "title": "TỶ LỆ GD THEO TRẠNG THÁI",
                "subtitle": f"Tổng GD: {total:,}",
                "chart_type": "status",
                "fig_json": fig.to_json(),
                "legend_items": legend_items,
            })
        except Exception:
            pass

    # Chart 3: Donut — error code breakdown with progress-bar legend
    _ERR_COLORS = ['#E24B4A', '#4472C4', '#F0A500', '#9B59B6', '#9E9E9E',
                   '#3498DB', '#8E44AD']
    if error_cols:
        ec = error_cols[0]
        try:
            err_df = df
            if status_cols:
                sc = status_cols[0]
                fail_mask = df[sc].astype(str).str.lower().str.contains(
                    'thất bại|that bai|fail|error|lỗi|false|declined|rejected',
                    regex=True, na=False)
                if fail_mask.sum() >= 2:
                    err_df = df[fail_mask]
            vc = err_df[ec].dropna().astype(str).value_counts().head(10).reset_index()
            vc.columns = [ec, 'count']
            total_err = int(vc['count'].sum())
            if len(vc) >= 2:
                if len(vc) > 7:
                    top7 = vc.head(7).copy()
                    other_cnt = int(vc.iloc[7:]['count'].sum())
                    vc = pd.concat(
                        [top7, pd.DataFrame({ec: ['Khác'], 'count': [other_cnt]})],
                        ignore_index=True)
                colors = _ERR_COLORS[:len(vc)]
                fig = px.pie(vc, values='count', names=ec,
                             hole=0.45,
                             color_discrete_sequence=colors)
                fig.update_traces(textinfo='none')
                fig.update_layout(**_DONUT_LAYOUT)
                max_count = int(vc['count'].max())
                legend_items = []
                for idx, (_, row) in enumerate(vc.iterrows()):
                    code = str(row[ec])
                    if code.endswith('.0'):
                        code = code[:-2]
                    cnt = int(row['count'])
                    legend_items.append({
                        "color": colors[idx % len(colors)],
                        "code": code,
                        "desc": _ERROR_FULL.get(code, _ERROR_DEFAULT_FULL),
                        "count": cnt,
                        "pct": f"{cnt / total_err * 100:.0f}%",
                        "bar_pct": cnt / max_count * 100,
                    })
                charts.append({
                    "title": "PHÂN LOẠI LỖI GD",
                    "subtitle": f"Tổng GD lỗi: {total_err:,}",
                    "chart_type": "error",
                    "fig_json": fig.to_json(),
                    "legend_items": legend_items,
                })
        except Exception:
            pass

    # Chart 4: Bar — daily TPV (fallback when no stacked bar)
    if date_cols and money_cols and not any(c.get('chart_type') == 'bar' for c in charts):
        date_col, amt = date_cols[0], money_cols[0]
        try:
            tmp = df.copy()
            tmp[date_col] = pd.to_datetime(tmp[date_col], errors='coerce')
            tmp = tmp.dropna(subset=[date_col])
            if len(tmp) >= 3:
                daily = tmp.groupby(tmp[date_col].dt.date)[amt].sum().reset_index()
                daily.columns = [date_col, amt]
                fig = px.bar(daily, x=date_col, y=amt,
                             text_auto='.3s',
                             color_discrete_sequence=['#4472C4'])
                fig.update_traces(textposition='outside', textfont_size=10)
                fig.update_layout(**_BAR_LAYOUT)
                charts.append({
                    "title": "TPV DAILY",
                    "chart_type": "bar",
                    "fig_json": fig.to_json()
                })
        except Exception:
            pass

    # Chart 5: Pie — distribution by category (skip if source chart covers this)
    if cat_cols and money_cols and not source_cols:
        cat, amt = cat_cols[0], money_cols[0]
        grp = df.groupby(cat)[amt].sum().sort_values(ascending=False).reset_index()
        if df[cat].nunique() <= 10:
            fig = px.pie(grp, values=amt, names=cat, hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Set2)
            fig.update_traces(textinfo='percent+label', textfont_size=11)
            fig.update_layout(**_DONUT_LAYOUT)
            charts.append({
                "title": f"PHÂN BỔ THEO {cat.upper()}",
                "chart_type": "status",
                "fig_json": fig.to_json()
            })

    # Chart 6: Horizontal bar — top merchants
    if merch_cols and money_cols:
        merch, amt = merch_cols[0], money_cols[0]
        top = df.groupby(merch)[amt].sum().nlargest(10).reset_index()
        top = top.sort_values(amt)
        fig = px.bar(top, x=amt, y=merch, orientation='h',
                     color=amt, color_continuous_scale='Teal')
        fig.update_layout(**_BAR_LAYOUT, coloraxis_showscale=False)
        charts.append({
            "title": f"TOP 10 {merch.upper()}",
            "chart_type": "bar",
            "fig_json": fig.to_json()
        })

    return charts[:6]


# ─── KPI Metrics ──────────────────────────────────────────────────────────────

def generate_metrics(file_content: bytes, filename: str, status_col=None) -> dict:
    """
    Compute summary KPI metrics from tabular file data.
    Returns dict subset of: total_gd, total_tpv, total_stores, success_gd, error_gd.
    Missing/undetectable fields are excluded.
    """
    ext = filename.lower().rsplit(".", 1)[-1]
    try:
        if ext in ("xlsx", "xls"):
            df = pd.read_excel(BytesIO(file_content))
        elif ext == "csv":
            df = pd.read_csv(BytesIO(file_content))
        else:
            return {}
    except Exception:
        return {}

    if df is None or df.empty:
        return {}

    import unicodedata as _ud_m
    def _norm_m(s):
        return _ud_m.normalize('NFKC', str(s)).lower().strip()

    col_lower = {c: _norm_m(c) for c in df.columns}

    def _is_str_m(s):
        return pd.api.types.is_object_dtype(s) or pd.api.types.is_string_dtype(s)

    def _cm(c, kws):
        return any(k in col_lower[c] for k in kws)

    money_kw    = [_norm_m(k) for k in ['amount', 'tiền', 'doanh', 'revenue', 'value',
                   'giá trị', 'số tiền', 'tổng tiền', 'tpv', 'gmv', 'vnd']]
    count_kw    = [_norm_m(k) for k in ['count', 'giao dịch', 'sl_gd', 'txn_count',
                   'số lượng', 'cnt', 'num_txn']]
    status_kw_m = [_norm_m(k) for k in ['status', 'trạng thái', 'trạng thái gd', 'result',
                   'kết quả', 'state', 'tình trạng']]
    store_kw    = [_norm_m(k) for k in ['merchant', 'cửa hàng', 'store', 'shop',
                   'mid', 'merchant_id', 'store_id']]
    discount_kw = [_norm_m(k) for k in ['discount', 'giảm giá', 'khuyến mãi',
                   'discount_amount', 'promo', 'promotion', 'rebate', 'giảm']]
    refund_kw   = [_norm_m(k) for k in ['refund', 'hoàn tiền', 'hoàn_tiền',
                   'refund_amount', 'reversal', 'chargeback', 'hoàn trả']]

    num_cols      = df.select_dtypes(include='number').columns.tolist()
    money_cols    = ([c for c in num_cols if _cm(c, money_kw)]
                     or (num_cols[:1] if num_cols else []))
    count_cols    = [c for c in num_cols if c not in money_cols and _cm(c, count_kw)]

    _status_val_kw_m = [_norm_m(k) for k in ['thành công', 'thanh cong', 'thất bại',
                        'that bai', 'chưa hoàn tất', 'success', 'failed', 'fail',
                        'pending', 'declined', 'rejected', 'completed']]
    status_cols = [c for c in df.columns
                   if _cm(c, status_kw_m) and 2 <= df[c].nunique() <= 15]
    if not status_cols:
        for c in df.columns:
            if not _is_str_m(df[c]) or not (2 <= df[c].nunique() <= 15):
                continue
            sample = [_norm_m(v) for v in df[c].dropna().astype(str).tolist()[:200]]
            if any(any(k in v for k in _status_val_kw_m) for v in sample):
                status_cols.append(c)
                break
    store_cols    = [c for c in df.columns if _is_str_m(df[c]) and _cm(c, store_kw)]
    discount_cols = [c for c in num_cols if _cm(c, discount_kw)]
    refund_cols   = [c for c in num_cols if _cm(c, refund_kw)]
    if status_col and status_col in df.columns:
        status_cols = [status_col] + [c for c in status_cols if c != status_col]

    metrics = {}

    # Total transactions
    if count_cols:
        _total = int(df[count_cols[0]].sum())
        metrics['total_gd'] = _total if _total > 0 else len(df)
    else:
        metrics['total_gd'] = len(df)

    # Total TPV — formatted string
    if money_cols:
        tpv = float(df[money_cols[0]].sum())
        if tpv >= 1_000_000_000:
            metrics['total_tpv'] = f"{tpv / 1_000_000_000:.1f}B"
        elif tpv >= 1_000_000:
            metrics['total_tpv'] = f"{tpv / 1_000_000:.1f}M"
        else:
            metrics['total_tpv'] = f"{tpv:,.0f}"

    # Total active stores (distinct merchants)
    if store_cols:
        metrics['total_stores'] = int(df[store_cols[0]].nunique())

    # Success / error counts
    if status_cols:
        sc = status_cols[0]
        ok_mask = df[sc].astype(str).str.lower().str.contains(
            'thành công|thanh cong|success|true|đã thanh toán|completed|approved',
            regex=True, na=False)
        if count_cols:
            cnt = count_cols[0]
            s = int(df[ok_mask][cnt].sum())
            e = int(df[~ok_mask][cnt].sum())
            if s == 0 and e == 0:
                s = int(ok_mask.sum())
                e = int((~ok_mask).sum())
            metrics['success_gd'] = s
            metrics['error_gd']   = e
        else:
            metrics['success_gd'] = int(ok_mask.sum())
            metrics['error_gd']   = int((~ok_mask).sum())

    # Success rate
    total = metrics.get('total_gd', 0)
    if total > 0 and 'success_gd' in metrics:
        metrics['success_rate'] = round(metrics['success_gd'] / total * 100, 2)
        metrics['error_rate']   = round(metrics.get('error_gd', 0) / total * 100, 2)

    # Date range
    date_kw_m = [_norm_m(k) for k in ['date', 'ngày', 'thời gian', 'time', 'created']]
    date_cols_m = [c for c in df.columns if _cm(c, date_kw_m)]
    if date_cols_m:
        try:
            parsed = pd.to_datetime(df[date_cols_m[0]], errors='coerce').dropna()
            if len(parsed) > 0:
                d_min = parsed.min().strftime('%d/%m/%Y')
                d_max = parsed.max().strftime('%d/%m/%Y')
                metrics['date_range'] = f"{d_min} – {d_max}"
        except Exception:
            pass

    return metrics


# ─── URL Fetcher ──────────────────────────────────────────────────────────────

def fetch_url(url: str) -> str:
    """Fetch content from URL. Handles Google Sheets export."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}

        # Google Sheets → export as CSV
        if "docs.google.com/spreadsheets" in url:
            # Build export URL
            if "/edit" in url:
                base = url.split("/edit")[0]
            elif "/pub" in url:
                base = url.split("/pub")[0]
            else:
                base = url
            csv_url = base + "/export?format=csv"
            resp = requests.get(csv_url, headers=headers, timeout=15)
            resp.raise_for_status()
            df = pd.read_csv(BytesIO(resp.content))
            return _df_to_text(df)

        # Generic URL
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        content_type = resp.headers.get("content-type", "")

        if "pdf" in content_type:
            return analyze_file(resp.content, "downloaded.pdf")
        elif "excel" in content_type or "spreadsheet" in content_type:
            return analyze_file(resp.content, "downloaded.xlsx")

        # Plain text / HTML — strip tags roughly
        text = resp.text
        import re
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text[:10000]

    except Exception as e:
        return f"Lỗi khi fetch URL: {str(e)}"


# ─── BD Dashboard Generator ───────────────────────────────────────────────────

def generate_bd_dashboard(file_content: bytes, filename: str) -> str | None:
    """
    Auto-detect BD tracking columns and render a full dark-themed HTML dashboard.
    Returns HTML string, or None if data doesn't have enough BD structure.
    """
    import unicodedata

    try:
        ext = filename.lower().rsplit(".", 1)[-1]
        if ext in ("xlsx", "xls"):
            df = pd.read_excel(BytesIO(file_content))
        elif ext == "csv":
            df = pd.read_csv(BytesIO(file_content))
        else:
            return None
        if df.empty or len(df) < 2:
            return None
    except Exception:
        return None

    def norm(s: str) -> str:
        return unicodedata.normalize("NFKC", str(s)).lower().strip()

    col_norms = {c: norm(c) for c in df.columns}

    def find_col(*keywords):
        for c in df.columns:
            cn = col_norms[c]
            if any(kw in cn for kw in keywords):
                return c
        return None

    stage_col   = find_col("stage", "giai đo", "trạng th", "trang th", "pipeline", "trạng thái")
    cat_col     = find_col("category", "ngành", "nganh", "loại", "loai", "industry", "vertical", "nhóm")
    partner_col = find_col("partner", "merchant", " mc", "đối tác", "doi tac", "tên mc", "tên", "name", "công ty")
    reason_col  = find_col("reason", "lý do", "ly do", "drop reason", "note", "ghi chú")
    action_col  = find_col("next action", "action", "hành động", "next step", "tiếp theo", "việc cần")
    delay_col   = find_col("trễ", "tre", "delay", "overdue", "quá hạn", "số ngày")

    # ── KPIs ──────────────────────────────────────────────────────────────────
    n_total  = len(df)
    n_golive = n_drop = n_late = 0

    if stage_col:
        sv = df[stage_col].astype(str).apply(norm)
        n_golive = int(sv.str.contains(r"live|go.live|golive|đã live|da live").sum())
        n_drop   = int(sv.str.contains(r"drop|dropped|rớt|thoát|từ chối|tu choi").sum())

    if delay_col:
        try:
            dv = pd.to_numeric(df[delay_col], errors="coerce").fillna(0)
            n_late = int((dv > 0).sum())
        except Exception:
            pass
    elif stage_col:
        sv = df[stage_col].astype(str).apply(norm)
        n_late = int(sv.str.contains(r"trễ|tre|delay|overdue").sum())

    cr_rate   = round(n_golive / n_total * 100, 1) if n_total else 0
    drop_rate = round(n_drop   / n_total * 100, 1) if n_total else 0

    # ── Funnel ────────────────────────────────────────────────────────────────
    FUNNEL_STAGES = [
        (r"tìm kiếm|tiep can|approached|tiếp cận", "Tìm kiếm"),
        (r"process|đang xử|processing|in process", "Process"),
        (r"ký kết|ky ket|signed|contract|hợp đồng", "Ký kết"),
        (r"go.live|golive|live|đã live|da live",    "Go-live"),
        (r"drop|dropped|rớt|từ chối",               "Dropped"),
    ]
    funnel_data = []
    if stage_col:
        sv_raw = df[stage_col].astype(str).apply(norm)
        for pattern, label in FUNNEL_STAGES:
            cnt = int(sv_raw.str.contains(pattern).sum())
            if cnt > 0:
                funnel_data.append({"label": label, "count": cnt})
        if funnel_data:
            first = funnel_data[0]["count"]
            for f in funnel_data:
                f["pct"] = round(f["count"] / first * 100) if first else 0

    # ── Category donut ────────────────────────────────────────────────────────
    cat_data = []
    if cat_col:
        vc = df[cat_col].dropna().astype(str).value_counts().head(8)
        cat_data = [{"label": k, "count": int(v)} for k, v in vc.items()]
    elif not cat_col:
        for c in df.columns:
            if df[c].dtype == object and 2 <= df[c].nunique() <= 20 and c != stage_col:
                vc = df[c].dropna().astype(str).value_counts().head(8)
                cat_data = [{"label": k, "count": int(v)} for k, v in vc.items()]
                cat_col = c
                break

    # ── Drop reasons ──────────────────────────────────────────────────────────
    reason_data = []
    if reason_col:
        if stage_col:
            sv = df[stage_col].astype(str).apply(norm)
            drop_df = df[sv.str.contains(r"drop|dropped|rớt|từ chối")]
        else:
            drop_df = df
        vc = drop_df[reason_col].dropna().astype(str).value_counts().head(8)
        total_r = vc.sum()
        reason_data = [
            {"label": k, "count": int(v), "pct": round(int(v) / total_r * 100, 1) if total_r else 0}
            for k, v in vc.items()
        ]

    # ── Late / in-progress table rows ─────────────────────────────────────────
    late_rows = []
    if partner_col:
        try:
            if delay_col:
                dv = pd.to_numeric(df[delay_col], errors="coerce").fillna(0)
                tbl_df = df[dv > 0].copy()
                tbl_df["_delay_val"] = dv[dv > 0]
                tbl_df = tbl_df.sort_values("_delay_val", ascending=False).head(10)
            elif stage_col:
                sv = df[stage_col].astype(str).apply(norm)
                tbl_df = df[sv.str.contains(r"process|ký kết|ky ket|tìm kiếm|tim kiem")].head(8)
                tbl_df = tbl_df.copy()
                tbl_df["_delay_val"] = None
            else:
                tbl_df = df.head(8).copy()
                tbl_df["_delay_val"] = None

            for _, row in tbl_df.iterrows():
                r = {"partner": str(row.get(partner_col, ""))}
                r["stage"]    = str(row.get(stage_col,  "")) if stage_col  else ""
                r["category"] = str(row.get(cat_col,    "")) if cat_col    else ""
                r["action"]   = str(row.get(action_col, "")) if action_col else ""
                dval = row.get("_delay_val")
                r["delay"] = int(dval) if dval is not None and not pd.isna(dval) else None
                late_rows.append(r)
        except Exception:
            pass

    # Must have at least funnel or categories to justify a dashboard
    if not funnel_data and not cat_data and not reason_data:
        return None

    # ── Chart JSON for Plotly.js ──────────────────────────────────────────────
    PALETTE = ["#5B8AF7", "#9B7FE8", "#2ECC71", "#F39C12", "#E74C3C", "#17A589", "#F1C40F", "#EC407A"]
    STAGE_COLORS = {
        "Tìm kiếm": "#5B8AF7", "Process": "#5B8AF7",
        "Ký kết": "#9B7FE8", "Go-live": "#2ECC71", "Dropped": "#E74C3C",
    }

    funnel_json = json.dumps([{
        "type": "bar", "orientation": "h",
        "y": [f["label"] for f in funnel_data],
        "x": [f["count"] for f in funnel_data],
        "text": [f"{f['count']}  ({f['pct']}%)" for f in funnel_data],
        "textposition": "inside",
        "insidetextanchor": "start",
        "textfont": {"color": "#fff", "size": 12},
        "marker": {"color": [STAGE_COLORS.get(f["label"], "#5B8AF7") for f in funnel_data]},
        "hovertemplate": "%{y}: %{x}<extra></extra>",
    }])
    funnel_layout = json.dumps({
        "paper_bgcolor": "#1a1d2e", "plot_bgcolor": "#1a1d2e",
        "margin": {"l": 80, "r": 20, "t": 10, "b": 20},
        "font": {"color": "#cdd0de", "size": 12},
        "xaxis": {"showgrid": False, "zeroline": False, "color": "#9aa5c4", "showticklabels": False},
        "yaxis": {"color": "#cdd0de", "autorange": "reversed", "tickfont": {"size": 12}},
        "height": 210, "showlegend": False,
        "bargap": 0.35,
    })

    donut_json = json.dumps([{
        "type": "pie", "hole": 0.52,
        "labels": [c["label"] for c in cat_data],
        "values": [c["count"] for c in cat_data],
        "marker": {"colors": PALETTE[:len(cat_data)], "line": {"color": "#13151f", "width": 2}},
        "textinfo": "percent", "textfont": {"color": "#fff", "size": 10},
        "hovertemplate": "%{label}: %{value} (%{percent})<extra></extra>",
        "showlegend": True,
    }])
    donut_layout = json.dumps({
        "paper_bgcolor": "#1a1d2e", "plot_bgcolor": "#1a1d2e",
        "margin": {"l": 0, "r": 100, "t": 10, "b": 10},
        "font": {"color": "#cdd0de", "size": 10},
        "legend": {
            "x": 1.0, "y": 0.5, "xanchor": "left",
            "font": {"size": 10, "color": "#cdd0de"},
            "bgcolor": "rgba(0,0,0,0)",
        },
        "height": 210,
    })

    reason_json = json.dumps([{
        "type": "bar", "orientation": "h",
        "y": [r["label"] for r in reason_data],
        "x": [r["count"] for r in reason_data],
        "text": [f"{r['pct']}%" for r in reason_data],
        "textposition": "outside",
        "textfont": {"color": "#cdd0de", "size": 11},
        "marker": {"color": [
            "#E74C3C", "#F39C12", "#9B7FE8", "#17A589", "#5B8AF7", "#EC407A", "#F1C40F", "#2ECC71"
        ][:len(reason_data)]},
        "hovertemplate": "%{y}: %{x}<extra></extra>",
    }])
    reason_layout = json.dumps({
        "paper_bgcolor": "#1a1d2e", "plot_bgcolor": "#1a1d2e",
        "margin": {"l": 170, "r": 60, "t": 10, "b": 20},
        "font": {"color": "#cdd0de", "size": 11},
        "xaxis": {"showgrid": False, "zeroline": False, "color": "#9aa5c4", "showticklabels": False},
        "yaxis": {"color": "#cdd0de", "autorange": "reversed", "tickfont": {"size": 11}},
        "height": 210, "showlegend": False,
        "bargap": 0.35,
    })

    # ── KPI cards HTML ────────────────────────────────────────────────────────
    def _kpi(label, value, sub, val_color, badge, badge_bg, badge_fg):
        return f"""<div class="kpi-card">
  <div class="kpi-label">{label}</div>
  <div class="kpi-value" style="color:{val_color}">{value}</div>
  <div class="kpi-sub">{sub}</div>
  <span class="kpi-badge" style="background:{badge_bg};color:{badge_fg}">{badge}</span>
</div>"""

    kpi_html = (
        _kpi("Approached",  n_total,    "Tổng đối tác",        "#5B8AF7",
             f"{cr_rate}% KPI",    "#2ECC7120", "#2ECC71")
        + _kpi("Go-live", n_golive, "Đã live", "#2ECC71",
               f"{round(n_golive/n_total*100,1) if n_total else 0}% KPI", "#2ECC7120", "#2ECC71")
        + _kpi("CR Rate", f"{cr_rate}%", "Tỷ lệ chuyển đổi", "#F39C12",
               "Cần cải thiện" if cr_rate < 20 else "On track",
               "#F39C1220", "#F39C12")
        + _kpi("Drop Rate", f"{drop_rate}%", "Tỷ lệ rớt",
               "#E74C3C" if drop_rate > 15 else "#2ECC71",
               "In range", "#2ECC7120", "#2ECC71")
        + _kpi("Trễ", n_late, "Deal cần xử lý", "#F39C12",
               "Hôm nay", "#E74C3C20", "#E74C3C")
    )

    # ── Table HTML ────────────────────────────────────────────────────────────
    table_html = ""
    if late_rows:
        rows_html = ""
        for r in late_rows:
            dval = r.get("delay")
            delay_disp  = f"{dval} ngày" if dval is not None else "–"
            delay_color = "#E74C3C" if isinstance(dval, int) and dval > 5 else "#F39C12"
            stage = r.get("stage", "")
            sc = STAGE_COLORS.get(stage, "#9aa5c4")
            rows_html += f"""<tr>
  <td>{r.get('partner','')}</td>
  <td><span class="badge" style="background:{sc}25;color:{sc}">{stage}</span></td>
  <td>{r.get('category','')}</td>
  <td>{r.get('action','')}</td>
  <td style="color:{delay_color};font-weight:600">{delay_disp}</td>
</tr>"""
        count = len(late_rows)
        title = f"DEAL TRỄ / ĐANG XỬ LÝ" if delay_col else "DANH SÁCH ĐỐI TÁC"
        table_html = f"""<div class="panel" style="margin-top:10px">
  <div class="panel-title">{title} <span style="color:#E74C3C">({count})</span></div>
  <table class="dtable">
    <thead><tr>
      <th>PARTNER</th><th>STAGE</th><th>CATEGORY</th><th>NEXT ACTION</th><th>NGÀY TRỄ</th>
    </tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
</div>"""

    # ── 3-panel section ───────────────────────────────────────────────────────
    panel_l = panel_c = panel_r = ""

    if funnel_data:
        panel_l = '<div class="panel"><div class="panel-title">CONVERSION FUNNEL</div><div id="ch-funnel"></div></div>'
    else:
        panel_l = f'<div class="panel"><div class="panel-title">TỔNG QUAN</div><div style="color:#9aa5c4;padding:16px 0;font-size:13px">{n_total:,} dòng · {len(df.columns)} cột</div></div>'

    panel_c = f'<div class="panel"><div class="panel-title">PHÂN BỔ {norm(cat_col).upper() if cat_col else "NGÀNH"}</div><div id="ch-donut"></div></div>' if cat_data else \
              f'<div class="panel"><div class="panel-title">PHÂN BỔ</div><div style="color:#9aa5c4;padding:16px 0;font-size:13px">Không phát hiện cột danh mục.</div></div>'

    panel_r = '<div class="panel"><div class="panel-title">LÝ DO DROP</div><div id="ch-reason"></div></div>' if reason_data else \
              f'<div class="panel"><div class="panel-title">THỐNG KÊ STAGE</div><div id="ch-reason"></div></div>'

    # If no reason data, show stage distribution as fallback bar
    if not reason_data and stage_col:
        sv2 = df[stage_col].astype(str).value_counts().head(8)
        reason_data_fb = [{"label": k, "count": int(v), "pct": round(int(v)/len(df)*100,1)} for k, v in sv2.items()]
        reason_json = json.dumps([{
            "type": "bar", "orientation": "h",
            "y": [r["label"] for r in reason_data_fb],
            "x": [r["count"] for r in reason_data_fb],
            "text": [f"{r['pct']}%" for r in reason_data_fb],
            "textposition": "outside",
            "textfont": {"color": "#cdd0de", "size": 11},
            "marker": {"color": PALETTE[:len(reason_data_fb)]},
        }])

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#13151f;color:#cdd0de;font-family:'Segoe UI',sans-serif;font-size:13px;padding:12px}}
.dash-title{{font-size:14px;font-weight:600;color:#e0e4f0;margin-bottom:12px;display:flex;align-items:center;gap:8px;letter-spacing:.4px}}
.kpi-row{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px;margin-bottom:12px}}
.kpi-card{{background:#1a1d2e;border:1px solid #2a2d3e;border-radius:10px;padding:14px}}
.kpi-label{{font-size:10px;color:#9aa5c4;text-transform:uppercase;letter-spacing:.8px;margin-bottom:4px}}
.kpi-value{{font-size:28px;font-weight:700;line-height:1.1;margin-bottom:3px}}
.kpi-sub{{font-size:10px;color:#9aa5c4;margin-bottom:7px}}
.kpi-badge{{display:inline-block;font-size:10px;font-weight:600;padding:2px 8px;border-radius:4px;letter-spacing:.3px}}
.panels{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}
.panel{{background:#1a1d2e;border:1px solid #2a2d3e;border-radius:10px;padding:14px}}
.panel-title{{font-size:10px;font-weight:700;color:#9aa5c4;letter-spacing:1.2px;text-transform:uppercase;margin-bottom:8px}}
.dtable{{width:100%;border-collapse:collapse;font-size:12px}}
.dtable th{{text-align:left;color:#9aa5c4;font-size:10px;letter-spacing:.8px;text-transform:uppercase;padding:6px 8px;border-bottom:1px solid #2a2d3e}}
.dtable td{{padding:8px;border-bottom:1px solid #1e2030;color:#cdd0de}}
.dtable tr:hover td{{background:#1e2030}}
.badge{{display:inline-block;font-size:10px;font-weight:600;padding:2px 8px;border-radius:4px}}
</style>
</head>
<body>
<div class="dash-title">
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#5B8AF7" stroke-width="2">
    <rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/>
    <rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>
  </svg>
  BD Intelligence Dashboard — {filename}
</div>
<div class="kpi-row">{kpi_html}</div>
<div class="panels">{panel_l}{panel_c}{panel_r}</div>
{table_html}
<script>
var CFG={{displayModeBar:false,responsive:true}};
if(document.getElementById('ch-funnel'))
  Plotly.newPlot('ch-funnel',{funnel_json},{funnel_layout},CFG);
if(document.getElementById('ch-donut'))
  Plotly.newPlot('ch-donut',{donut_json},{donut_layout},CFG);
if(document.getElementById('ch-reason'))
  Plotly.newPlot('ch-reason',{reason_json},{reason_layout},CFG);
</script>
</body></html>"""
    return html
