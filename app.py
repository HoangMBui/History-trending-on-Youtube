from pathlib import Path

import altair as alt
import joblib
import pandas as pd
import streamlit as st

from utils import TEN_CO_KENH, chia_co_kenh, du_doan, viet_so

THU_MUC = Path(__file__).parent
XANH = "#257de0"
# Ghi 1000 thành 1K, 1000000 thành 1M trên trục biểu đồ
NHAN_TRUC = (
    "datum.value >= 1e6 ? datum.value / 1e6 + 'M' : "
    "datum.value >= 1e3 ? datum.value / 1e3 + 'K' : datum.value"
)

st.set_page_config(page_title="Lượt xem video lịch sử", layout="wide")


# ---------- Đọc dữ liệu và mô hình ----------
@st.cache_data
def load_data():
    df = pd.read_csv(THU_MUC / "data" / "clean_data.csv")
    df["link"] = "https://www.youtube.com/watch?v=" + df["video_id"]
    return df


@st.cache_data
def load_sai_so():
    return pd.read_csv(THU_MUC / "data" / "sai_so.csv").set_index("co_kenh")


@st.cache_resource
def load_model():
    return joblib.load(THU_MUC / "model.pkl")


df = load_data()
sai_so = load_sai_so()
model = load_model()


# ---------- Các hàm vẽ ----------
def ve_diem(du_lieu):
    return alt.Chart(du_lieu).mark_circle(size=45, opacity=0.3, color=XANH).encode(
        x=alt.X("channel_subscribers:Q", scale=alt.Scale(type="log"), title="Số người đăng ký (thang log)",
                axis=alt.Axis(labelExpr=NHAN_TRUC, tickCount=6)),
        y=alt.Y("views:Q", scale=alt.Scale(type="symlog"), title="Lượt xem (thang log)",
                axis=alt.Axis(labelExpr=NHAN_TRUC, values=[0, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8])),
        tooltip=[
            alt.Tooltip("title", title="Tiêu đề"),
            alt.Tooltip("channel", title="Kênh"),
            alt.Tooltip("channel_subscribers", title="Người đăng ký", format=","),
            alt.Tooltip("views", title="Lượt xem", format=","),
        ],
    ).properties(height=380)


def ve_cot(bang, cot_x, thu_tu, ten_x, ten_y):
    nen = alt.Chart(bang).encode(
        x=alt.X(f"{cot_x}:N", sort=thu_tu, title=ten_x, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("ty_le:Q", title=ten_y),
        tooltip=[
            alt.Tooltip(cot_x, title=ten_x),
            alt.Tooltip("ty_le", title=ten_y, format=".1f"),
            alt.Tooltip("so_video", title="Số video", format=","),
        ],
    )
    cot = nen.mark_bar(color=XANH, size=38, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
    so = nen.mark_text(dy=-8, color="gray").encode(text=alt.Text("ty_le:Q", format=".0f"))
    return (cot + so).properties(height=320)


# ---------- Thanh bên: nhập thông tin ----------
with st.sidebar:
    st.header("Video của bạn")
    tieu_de = st.text_input("Tiêu đề", "Why Did Rome Really Fall?", max_chars=100)
    subs = st.number_input("Số người đăng ký", 1, 23_000_000, 1000, step=100)
    so_video = st.number_input("Số video kênh đã đăng", 1, 2500, 20)
    so_phut = st.slider("Độ dài (phút)", 3, 60, 10)
    so_ngay = st.slider("Số ngày sau khi đăng", 7, 365, 30)

co_kenh = str(chia_co_kenh(pd.Series([subs]))[0])

st.title("Video lịch sử của bạn có thể được bao nhiêu lượt xem?")
st.caption(f"Dựa trên {viet_so(len(df))} video của {df['channel'].nunique()} kênh, dữ liệu YouTube ngày 23/12/2026")

tab_doan, tab_y_tuong, tab_kham_pha, tab_mo_hinh = st.tabs(
    ["Dự đoán", "Video bứt phá", "Khám phá dữ liệu", "Về mô hình"]
)

# ---------- Tab 1 ----------
with tab_doan:
    if not tieu_de.strip():
        st.warning("Hãy nhập tiêu đề ở thanh bên.")
    else:
        ket_qua = du_doan(model, subs, so_video, so_phut, so_ngay, tieu_de)
        thap = ket_qua * sai_so.loc[co_kenh, "he_so_thap"]
        cao = ket_qua * sai_so.loc[co_kenh, "he_so_cao"]

        c1, c2, c3 = st.columns(3)
        c1.metric("Lượt xem dự đoán", viet_so(ket_qua))
        c2.metric("Mức thấp", viet_so(thap))
        c3.metric("Mức cao", viet_so(cao))
        st.write(
            f"Với kênh cỡ **{co_kenh}** người đăng ký, khoảng 8 trên 10 video trong dữ liệu "
            "nằm giữa mức thấp và mức cao."
        )
        if sai_so.loc[co_kenh, "r2"] < 0.3:
            st.info(
                "Ở cỡ kênh này, mô hình chỉ cho biết mức thường gặp. "
                "Nó không phân biệt được video nào sẽ nổi, vì chưa biết chủ đề, ảnh bìa và nội dung."
            )

# ---------- Tab 2 ----------
with tab_y_tuong:
    st.subheader("Video vượt xa mức thường của chính kênh đó")
    c1, c2 = st.columns([2, 1])
    chon = c1.multiselect("Cỡ kênh", TEN_CO_KENH, default=[co_kenh])
    it_nhat = c2.slider("Ít nhất gấp mấy lần", 2, 20, 3)

    but_pha = df.loc[
        df["co_kenh"].isin(chon) & (df["views_so_voi_kenh"] >= it_nhat)
    ].sort_values("views_so_voi_kenh", ascending=False)

    st.write(f"Tìm thấy **{viet_so(len(but_pha))}** video")
    st.dataframe(
        but_pha[["link", "title", "views_so_voi_kenh", "views", "duration_min", "channel"]],
        hide_index=True,
        column_config={
            "title": st.column_config.TextColumn("Tiêu đề", width="medium"),
            "channel": "Kênh",
            "views": st.column_config.NumberColumn("Lượt xem", format="localized"),
            "views_so_voi_kenh": st.column_config.NumberColumn("Gấp mức thường", format="%.1f lần"),
            "duration_min": st.column_config.NumberColumn("Phút", format="%.0f"),
            "link": st.column_config.LinkColumn("Mở", display_text="Xem"),
        },
    )
    st.caption("Chỉ tính kênh có từ 5 video trong dữ liệu.")

# ---------- Tab 3 ----------
with tab_kham_pha:
    st.subheader("Kênh càng lớn, lượt xem càng cao")
    st.altair_chart(ve_diem(df[["title", "channel", "channel_subscribers", "views"]]))

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Kênh nhỏ vẫn vượt được số người đăng ký")
        bang = df.groupby("co_kenh")["views_tren_sub"].agg(
            ty_le=lambda s: (s > 1).mean() * 100, so_video="size").reset_index()
        st.altair_chart(ve_cot(bang, "co_kenh", TEN_CO_KENH, "Số người đăng ký", "% video vượt số người đăng ký"))
    with c2:
        st.subheader("Video 3–5 phút ít bứt phá nhất")
        bang = df.dropna(subset=["views_so_voi_kenh"]).groupby("nhom_phut")["views_so_voi_kenh"].agg(
            ty_le=lambda s: (s >= 3).mean() * 100, so_video="size").reset_index()
        st.altair_chart(ve_cot(bang, "nhom_phut", ["3–5", "5–8", "8–12", "12–20", "20–60"],
                               "Độ dài (phút)", "% video gấp 3 lần mức thường"))
    trung_vi_nho = df.loc[df["co_kenh"] == "≤100", "views"].median()
    st.caption(
        f"Kênh từ 100 người đăng ký trở xuống có trung vị chỉ {viet_so(trung_vi_nho)} lượt xem, nên dễ vượt mốc. "
        "Các biểu đồ cho thấy mối liên quan, chưa chứng minh nguyên nhân."
    )

    with st.expander("Xem bảng dữ liệu"):
        st.dataframe(df, hide_index=True)

# ---------- Tab 4 ----------
with tab_mo_hinh:
    st.subheader("Hồi quy tuyến tính với 6 biến")
    st.write(
        "Số người đăng ký, số ngày đã đăng, số video của kênh, độ dài video, "
        "độ dài tiêu đề và tiêu đề có dấu hỏi hay không."
    )
    st.write(
        "R² tính chung thì cao vì kênh lớn và kênh nhỏ khác nhau rất xa. "
        "Khi chỉ so các kênh cùng cỡ, R² thấp hơn nhiều:"
    )
    st.dataframe(
        sai_so.reset_index(), hide_index=True,
        column_config={
            "co_kenh": "Cỡ kênh", "so_video": "Số video", "so_kenh": "Số kênh",
            "r2": st.column_config.NumberColumn("R²", format="%.2f"),
            "he_so_thap": st.column_config.NumberColumn("Mức thấp", format="× %.2f"),
            "he_so_cao": st.column_config.NumberColumn("Mức cao", format="× %.2f"),
        },
    )
    st.caption("Mỗi video được dự đoán bởi mô hình chưa từng thấy kênh của nó.")
