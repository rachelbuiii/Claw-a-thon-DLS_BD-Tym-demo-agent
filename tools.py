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
