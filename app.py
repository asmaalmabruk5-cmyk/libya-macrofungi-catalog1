
import streamlit as st
import pandas as pd

st.set_page_config(page_title="كتالوج فطريات ليبيا (تجريبي)", layout="wide")

# بيانات تجريبية أولية (بدون إحداثيات) ليعمل التطبيق فورًا حتى لو لم تضعي رابطًا
DEFAULT_ROWS = [
    {
        "Specimen_Code": "JA-2025-001",
        "Scientific_Name": "Agaricus sp.",
        "Locality": "البيضاء - الجبل الأخضر",
        "Event_Date": "2025-11-19",
        "Spore_Print": "نعم (بني داكن)",
        "Drive_Folder_Link": "",
        "Notes": "عينة مرجعية للتدريب - الإحداثيات محفوظة",
    },
    {
        "Specimen_Code": "JA-2026-002",
        "Scientific_Name": "Omphalotus olearius",
        "Locality": "البيضاء - الجبل الأخضر",
        "Event_Date": "2026",
        "Spore_Print": "يُحدّد",
        "Drive_Folder_Link": "",
        "Notes": "فطر سام - الإحداثيات محفوظة",
    },
    {
        "Specimen_Code": "JA-2025-003",
        "Scientific_Name": "Scleroderma sp.",
        "Locality": "شحات - الخراشيف",
        "Event_Date": "2026-10-02",
        "Spore_Print": "غير متاح",
        "Drive_Folder_Link": "",
        "Notes": "موثق على Zenodo - الإحداثيات محفوظة",
    },
]

def to_csv_export_url(url: str) -> str:
    url = url.strip()
    if "/edit" in url:
        return url.split("/edit")[0] + "/export?format=csv"
    return url

@st.cache_data
def load_data(sheet_url: str) -> pd.DataFrame:
    if sheet_url.strip():
        csv_url = to_csv_export_url(sheet_url)
        df = pd.read_csv(csv_url)
    else:
        df = pd.DataFrame(DEFAULT_ROWS)

    # إخفاء أي عمود إحداثيات تلقائيًا
    hidden = [c for c in df.columns if any(k in c.lower() for k in ["coord", "gps", "lat", "lon", "إحداث"])]
    return df.drop(columns=hidden, errors="ignore")

st.title("🍄 كتالوج فطريات ليبيا — نسخة تدريبية (بدون ملفات في GitHub)")

sheet_url = st.text_input(
    "رابط Google Sheets (اختياري — مشاركة: أي شخص لديه الرابط عارض)",
    placeholder="https://docs.google.com/spreadsheets/d/.../edit",
)

try:
    df = load_data(sheet_url)
except Exception as e:
    st.error(f"تعذر قراءة الرابط، تم عرض البيانات التجريبية: {e}")
    df = pd.DataFrame(DEFAULT_ROWS)

# فلاتر بسيطة
locs = ["الكل"] + sorted(df["Locality"].dropna().astype(str).unique().tolist()) if "Locality" in df.columns else ["الكل"]
selected_loc = st.sidebar.selectbox("المنطقة", locs)
query = st.sidebar.text_input("بحث بالاسم العلمي أو الكود")

view_df = df.copy()
if selected_loc != "الكل" and "Locality" in view_df.columns:
    view_df = view_df[view_df["Locality"].astype(str) == selected_loc]
if query.strip():
    mask = view_df.apply(lambda r: query.lower() in " ".join(r.astype(str)).lower(), axis=1)
    view_df = view_df[mask]

st.caption(f"عدد السجلات: {len(view_df)}")
st.dataframe(view_df, use_container_width=True, hide_index=True)

if not view_df.empty and "Specimen_Code" in view_df.columns:
    code = st.selectbox("اختاري عينة لفتح مجلد صورها على Drive", view_df["Specimen_Code"].astype(str).tolist())
    row = view_df[view_df["Specimen_Code"].astype(str) == code].iloc[0]
    link = str(row.get("Drive_Folder_Link", "")).strip()
    if link.startswith("http"):
        st.link_button("📂 فتح مجلد الصور في Google Drive", link)
    else:
        st.info("أضيفي رابط مجلد Drive في عمود Drive_Folder_Link داخل الجدول لتفعيل الزر.")
