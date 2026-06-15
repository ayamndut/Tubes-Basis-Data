# Import library
import streamlit as st
import pandas as pd
import plotly.express as px
from config import *

# Setup halaman
st.set_page_config(page_title="Restaurant Orders Dashboard", layout="wide")

# Color palette profesional
COLORS = {
    'primary': '#2E86AB',
    'secondary': '#A23B72', 
    'success': '#28A745',
    'warning': '#F18F01',
    'danger': '#C73E1D',
    'info': '#17A2B8',
    'palette': ['#2E86AB', '#A23B72', '#28A745', '#F18F01', '#C73E1D', '#17A2B8', '#6C757D', '#563D7C']
}

CHART_TEMPLATE = 'plotly_white'

# Load semua data
df_customers = pd.DataFrame(view_customers(), columns=[
    'customer_id', 'customer_name', 'email', 'phone', 'total_spending'
])

df_categories = pd.DataFrame(view_categories(), columns=[
    'category_id', 'category_name', 'total_qty', 'order_date'
])

df_payment = pd.DataFrame(view_payment_methods(), columns=[
    'payment_id', 'method_name', 'revenue', 'order_date'
])

df_tables = pd.DataFrame(view_tables(), columns=[
    'table_id', 'table_number', 'capacity', 'location', 'status'
])

df_table_usage = pd.DataFrame(view_table_usage(), columns=[
    'table_id', 'table_number', 'capacity', 'times_used', 'order_date'
])

df_menu = pd.DataFrame(view_menu(), columns=[
    'menu_id', 'item_name', 'unit_price', 'member_only', 'category_name', 'total_ordered', 'order_date'
])

df_orders = pd.DataFrame(view_orders(), columns=[
    'order_id', 'customer_id', 'guest_name', 'service_type', 'table_id', 
    'payment_id', 'order_status', 'order_time', 'method_name', 'table_number', 
    'customer_name', 'order_date'
])

df_details = pd.DataFrame(view_order_details(), columns=[
    'order_detail_id', 'order_id', 'menu_id', 'quantity', 'total_price',
    'request_note', 'item_name', 'unit_price', 'order_date'
])

df_reservations = pd.DataFrame(view_reservations(), columns=[
    'reservation_id', 'customer_id', 'table_id', 'reservation_date',
    'check_in', 'check_out', 'party_size', 'status', 'special_request',
    'table_number', 'capacity', 'customer_name'
])

df_reviews = pd.DataFrame(view_reviews(), columns=[
    'review_id', 'order_id', 'rating', 'comment', 'review_date', 'customer_name'
])

# Format tanggal
for df in [df_categories, df_payment, df_table_usage, df_menu, df_orders, df_details]:
    if 'order_date' in df.columns and not df.empty:
        df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')

if not df_reservations.empty:
    df_reservations['reservation_date'] = pd.to_datetime(df_reservations['reservation_date'], errors='coerce')

if not df_reviews.empty:
    df_reviews['review_date'] = pd.to_datetime(df_reviews['review_date'], errors='coerce')

# HELPER FUNCTIONS

def format_rupiah(value):
    """Format uang dalam Rupiah dengan satuan Juta"""
    if value >= 1_000_000:
        juta = value / 1_000_000
        return f"Rp {juta:,.1f} Juta".replace(",", ".")
    elif value >= 1_000:
        ribu = value / 1_000
        return f"Rp {ribu:,.1f} Ribu".replace(",", ".")
    else:
        return f"Rp {value:,.0f}".replace(",", ".")

def filter_by_date_sidebar(df, date_col, key_prefix):
    """Filter tanggal di sidebar dengan tombol reset"""
    if df.empty or date_col not in df.columns:
        return df
    
    min_date = df[date_col].min().date()
    max_date = df[date_col].max().date()
    
    st.sidebar.markdown("**Filter Tanggal**")
    
    # Inisialisasi session state jika belum ada
    if f"date_{key_prefix}" not in st.session_state:
        st.session_state[f"date_{key_prefix}"] = (min_date, max_date)
    
    # Tombol reset
    if st.sidebar.button("Reset Tanggal", key=f"reset_{key_prefix}"):
        st.session_state[f"date_{key_prefix}"] = (min_date, max_date)
        st.rerun()
    
    date_range = st.sidebar.date_input(
        "Rentang Waktu",
        min_value=min_date,
        max_value=max_date,
        key=f"date_{key_prefix}"
    )
    
    if len(date_range) == 2:
        start, end = date_range
        return df[(df[date_col].dt.date >= start) & (df[date_col].dt.date <= end)]
    return df

def download_csv(df, filename, label):
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(label=label, data=csv, file_name=filename, mime='text/csv')

# CHART FUNCTIONS

def create_bar_chart_colored(data, x, y, title='', horizontal=False):
    """Bar chart dengan warna berbeda per kategori"""
    if horizontal:
        fig = px.bar(data, y=x, x=y, orientation='h', color=x,
                     color_discrete_sequence=COLORS['palette'], template=CHART_TEMPLATE)
        fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    else:
        fig = px.bar(data, x=x, y=y, color=x,
                     color_discrete_sequence=COLORS['palette'], template=CHART_TEMPLATE)
    fig.update_layout(showlegend=False, margin=dict(l=20, r=20, t=40, b=20),
                      title=dict(text=title, x=0.5, font=dict(size=14)))
    return fig

def create_bar_chart(data, x, y, title='', horizontal=False, color=None):
    """Bar chart dengan satu warna"""
    if horizontal:
        fig = px.bar(data, y=x, x=y, orientation='h',
                     color_discrete_sequence=[color or COLORS['primary']], template=CHART_TEMPLATE)
        fig.update_layout(yaxis={'categoryorder': 'total ascending'})
    else:
        fig = px.bar(data, x=x, y=y,
                     color_discrete_sequence=[color or COLORS['primary']], template=CHART_TEMPLATE)
    fig.update_layout(showlegend=False, margin=dict(l=20, r=20, t=40, b=20),
                      title=dict(text=title, x=0.5, font=dict(size=14)))
    return fig

def create_pie_chart(values, names, title='', max_slices=6):
    """Donut chart"""
    df = pd.DataFrame({'names': names, 'values': values}).sort_values('values', ascending=False)
    if len(df) > max_slices:
        top = df.head(max_slices - 1)
        others = pd.DataFrame({'names': ['Lainnya'], 'values': [df.iloc[max_slices-1:]['values'].sum()]})
        df = pd.concat([top, others])
    
    fig = px.pie(df, values='values', names='names', hole=0.4,
                 color_discrete_sequence=COLORS['palette'], template=CHART_TEMPLATE)
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20),
                      title=dict(text=title, x=0.5, font=dict(size=14)),
                      legend=dict(orientation='h', yanchor='bottom', y=-0.2, xanchor='center', x=0.5))
    fig.update_traces(textposition='inside', textinfo='percent+label')
    return fig

def create_line_chart(x, y, title='', fill=False):
    """Line/Area chart"""
    if fill:
        fig = px.area(x=x, y=y, template=CHART_TEMPLATE, color_discrete_sequence=[COLORS['primary']])
    else:
        fig = px.line(x=x, y=y, markers=True, template=CHART_TEMPLATE, color_discrete_sequence=[COLORS['primary']])
    fig.update_layout(showlegend=False, margin=dict(l=20, r=20, t=40, b=20),
                      title=dict(text=title, x=0.5, font=dict(size=14)), xaxis_title='', yaxis_title='')
    return fig

# DASHBOARD ANALITIK (Memusatkan semua visualisasi)
def tampilkan_dashboard():
    st.title("📊 Dashboard Analitik (Pusat Visualisasi)")
    st.caption("Ringkasan performa restoran - Semua grafik terpusat di sini")
    
    st.sidebar.markdown("**Filter Tanggal**")
    
    if not df_orders.empty:
        min_date = df_orders['order_date'].min().date()
        max_date = df_orders['order_date'].max().date()
        
        if 'dashboard_date' not in st.session_state:
            st.session_state['dashboard_date'] = (min_date, max_date)
        
        if st.sidebar.button("Reset Tanggal", key="reset_dashboard"):
            st.session_state['dashboard_date'] = (min_date, max_date)
            st.rerun()
        
        date_range = st.sidebar.date_input(
            "Rentang Waktu",
            min_value=min_date,
            max_value=max_date,
            key="dashboard_date"
        )
        
        if len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date, end_date = min_date, max_date
    else:
        start_date, end_date = None, None
    
    # Filter data berdasarkan tanggal
    if start_date and end_date:
        df_orders_filtered = df_orders[(df_orders['order_date'].dt.date >= start_date) & 
                                        (df_orders['order_date'].dt.date <= end_date)]
        df_details_filtered = df_details[(df_details['order_date'].dt.date >= start_date) & 
                                          (df_details['order_date'].dt.date <= end_date)]
        df_menu_filtered = df_menu[(df_menu['order_date'].dt.date >= start_date) & 
                                    (df_menu['order_date'].dt.date <= end_date)]
        df_categories_filtered = df_categories[(df_categories['order_date'].dt.date >= start_date) & 
                                                (df_categories['order_date'].dt.date <= end_date)]
        df_payment_filtered = df_payment[(df_payment['order_date'].dt.date >= start_date) & 
                                          (df_payment['order_date'].dt.date <= end_date)]
    else:
        df_orders_filtered = df_orders
        df_details_filtered = df_details
        df_menu_filtered = df_menu
        df_categories_filtered = df_categories
        df_payment_filtered = df_payment
    
    # Hitung metrics
    total_revenue = df_details_filtered['total_price'].sum() if not df_details_filtered.empty else 0
    total_orders = len(df_orders_filtered)
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    # ===== METRICS =====
    st.markdown("### 📈 Ringkasan Statistik")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Order", f"{total_orders:,}")
    with col2:
        st.metric("Total Revenue", format_rupiah(total_revenue))
    with col3:
        st.metric("Rata-rata/Order", format_rupiah(avg_order_value))
    with col4:
        st.metric("Total Reservasi", f"{len(df_reservations):,}")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Customer", f"{len(df_customers):,}")
    with col2:
        st.metric("Total Menu", f"{df_menu['menu_id'].nunique():,}")
    with col3:
        st.metric("Total Meja", f"{len(df_tables):,}")
    with col4:
        avg_rating = df_reviews['rating'].mean() if not df_reviews.empty else 0
        st.metric("Rating", f"{avg_rating:.1f}/5")
    
    st.markdown("---")
    
    # ===== TAB VISUALISASI =====
    tabs = st.tabs(["Overview", "Penjualan", "Kategori & Menu", "Pembayaran", "Meja & Layanan", "Customer"])
    
    # TAB 1: OVERVIEW
    with tabs[0]:
        st.markdown("### Visualisasi Utama")
        col1, col2 = st.columns(2)
        
        with col1:
            if not df_menu_filtered.empty:
                top_menu = df_menu_filtered.groupby('item_name')['total_ordered'].sum().sort_values(ascending=False).head(5).reset_index()
                top_menu.columns = ['Menu', 'Terjual']
                fig = create_bar_chart(top_menu, 'Menu', 'Terjual', 'Top 5 Menu Terlaris', horizontal=True, color=COLORS['primary'])
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if not df_details_filtered.empty:
                daily = df_details_filtered.groupby(df_details_filtered['order_date'].dt.date)['total_price'].sum()
                fig = create_line_chart(daily.index, daily.values, 'Trend Pendapatan Harian', fill=True)
                st.plotly_chart(fig, use_container_width=True)
    
    # TAB 2: PENJUALAN
    with tabs[1]:
        st.markdown("### Analisis Penjualan")
        col1, col2 = st.columns(2)
        
        with col1:
            if not df_orders_filtered.empty:
                hourly = df_orders_filtered.groupby(df_orders_filtered['order_time'].dt.hour).size()
                fig = create_bar_chart(pd.DataFrame({'Jam': hourly.index, 'Order': hourly.values}), 
                                     'Jam', 'Order', 'Order per Jam', color=COLORS['success'])
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if not df_details_filtered.empty:
                weekly = df_details_filtered.groupby(df_details_filtered['order_date'].dt.date)['total_price'].sum().tail(7)
                fig = create_bar_chart(pd.DataFrame({'Tanggal': weekly.index, 'Revenue': weekly.values}), 
                                     'Tanggal', 'Revenue', 'Revenue 7 Hari Terakhir', color=COLORS['warning'])
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("**Ranking Item Menu by Revenue**")
        if not df_details_filtered.empty:
            revenue_by_item = df_details_filtered.groupby('item_name')['total_price'].sum().sort_values(ascending=False).head(10).reset_index()
            revenue_by_item.columns = ['Item', 'Revenue']
            fig = create_bar_chart_colored(revenue_by_item, 'Item', 'Revenue', 'Top 10 Revenue by Menu', horizontal=True)
            st.plotly_chart(fig, use_container_width=True)
    
    # TAB 3: KATEGORI & MENU
    with tabs[2]:
        st.markdown("### Analisis Kategori & Menu")
        col1, col2 = st.columns(2)
        
        with col1:
            if not df_categories_filtered.empty:
                cat_summary = df_categories_filtered.groupby('category_name')['total_qty'].sum().reset_index()
                cat_summary.columns = ['Kategori', 'Terjual']
                fig = create_bar_chart_colored(cat_summary.sort_values('Terjual', ascending=True), 
                                             'Kategori', 'Terjual', 'Penjualan per Kategori', horizontal=True)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if not df_categories_filtered.empty:
                cat_summary = df_categories_filtered.groupby('category_name')['total_qty'].sum().reset_index()
                cat_summary.columns = ['Kategori', 'Terjual']
                fig = create_pie_chart(cat_summary['Terjual'].values, cat_summary['Kategori'].values, 'Proporsi Kategori')
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("**Member Only vs Regular Menu**")
        if not df_menu_filtered.empty:
            member_only = df_menu_filtered[df_menu_filtered['member_only'] == 1]['total_ordered'].sum()
            regular = df_menu_filtered[df_menu_filtered['member_only'] == 0]['total_ordered'].sum()
            fig = create_pie_chart([regular, member_only], ['Regular', 'Member Only'], 'Proporsi Penjualan Menu')
            st.plotly_chart(fig, use_container_width=True)
    
    # TAB 4: PEMBAYARAN
    with tabs[3]:
        st.markdown("### Analisis Metode Pembayaran")
        col1, col2 = st.columns(2)
        
        with col1:
            if not df_payment_filtered.empty:
                pay_summary = df_payment_filtered.groupby('method_name')['revenue'].sum().reset_index()
                pay_summary.columns = ['Metode', 'Revenue']
                fig = create_bar_chart_colored(pay_summary.sort_values('Revenue', ascending=True), 
                                             'Metode', 'Revenue', 'Revenue per Metode', horizontal=True)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if not df_payment_filtered.empty:
                pay_summary = df_payment_filtered.groupby('method_name')['revenue'].sum().reset_index()
                pay_summary.columns = ['Metode', 'Revenue']
                fig = create_pie_chart(pay_summary['Revenue'].values, pay_summary['Metode'].values, 'Proporsi Revenue Pembayaran')
                st.plotly_chart(fig, use_container_width=True)
    
    # TAB 5: MEJA & LAYANAN
    with tabs[4]:
        st.markdown("### Analisis Meja & Tipe Layanan")
        col1, col2 = st.columns(2)
        
        with col1:
            if not df_orders_filtered.empty:
                service = df_orders_filtered['service_type'].value_counts()
                fig = create_pie_chart(service.values, service.index, 'Distribusi Tipe Layanan')
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if not df_orders_filtered.empty:
                status_count = df_orders_filtered['order_status'].value_counts()
                fig = create_pie_chart(status_count.values, status_count.index, 'Distribusi Status Order')
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("**Frekuensi Penggunaan Meja**")
        if not df_table_usage.empty:
            usage_summary = df_table_usage.groupby(['table_number'])['times_used'].sum().reset_index().sort_values('times_used', ascending=False).head(10)
            usage_summary['Meja'] = 'Meja ' + usage_summary['table_number'].astype(str)
            fig = create_bar_chart(usage_summary, 'Meja', 'times_used', 'Top 10 Meja Paling Sering Digunakan', horizontal=True, color=COLORS['info'])
            st.plotly_chart(fig, use_container_width=True)
    
    # TAB 6: CUSTOMER
    with tabs[5]:
        st.markdown("### Analisis Customer")
        
        if not df_customers.empty and not df_orders_filtered.empty:
            # Join untuk hitung spending
            spending_data = df_orders_filtered.merge(df_details_filtered[['order_id', 'total_price']], on='order_id', how='left')
            spending_by_customer = spending_data.groupby('customer_id')['total_price'].sum().reset_index()
            spending_by_customer.columns = ['customer_id', 'filtered_spending']
            df_cust = df_customers.merge(spending_by_customer, on='customer_id', how='left')
            df_cust['filtered_spending'] = pd.to_numeric(df_cust['filtered_spending'], errors='coerce').fillna(0)
            
            col1, col2 = st.columns(2)
            
            with col1:
                top10 = df_cust.nlargest(10, 'filtered_spending')[['customer_name', 'filtered_spending']].copy()
                top10.columns = ['Customer', 'Spending']
                top10 = top10[top10['Spending'] > 0]
                
                if not top10.empty:
                    fig = create_bar_chart(top10, 'Customer', 'Spending', 'Top 10 Customer (Spending)', horizontal=True, color=COLORS['success'])
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                bins = [0, 100000, 500000, 1000000, 5000000, float('inf')]
                labels = ['< 100rb', '100rb-500rb', '500rb-1jt', '1jt-5jt', '> 5jt']
                df_cust['kategori'] = pd.cut(df_cust['filtered_spending'], bins=bins, labels=labels)
                kategori_count = df_cust['kategori'].value_counts().reindex(labels).fillna(0)
                
                fig = px.bar(x=kategori_count.index, y=kategori_count.values,
                            title='Distribusi Spending Customer',
                            color_discrete_sequence=[COLORS['primary']],
                            template=CHART_TEMPLATE)
                fig.update_layout(xaxis_title='Kategori Spending', yaxis_title='Jumlah Customer',
                                 margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Belum ada data customer atau order dalam rentang waktu ini.")

# CUSTOMERS
def tampilkan_customers():
    st.title("Data Customers")
    st.caption("Daftar pelanggan (Visualisasi ada di Dashboard Analitik)")
    
    # Filter tanggal berdasarkan orders
    st.sidebar.markdown("**Filter Tanggal**")
    if not df_orders.empty:
        min_date = df_orders['order_date'].min().date()
        max_date = df_orders['order_date'].max().date()
        
        if 'customers_date' not in st.session_state:
            st.session_state['customers_date'] = (min_date, max_date)
        
        if st.sidebar.button("Reset Tanggal", key="reset_customers_date"):
            st.session_state['customers_date'] = (min_date, max_date)
            st.rerun()
        
        date_range = st.sidebar.date_input(
            "Rentang Waktu",
            min_value=min_date,
            max_value=max_date,
            key="customers_date"
        )
        if len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date, end_date = min_date, max_date
        
        # Hitung spending per customer dalam rentang tanggal
        orders_filtered = df_orders[(df_orders['order_date'].dt.date >= start_date) & 
                                    (df_orders['order_date'].dt.date <= end_date)]
        details_filtered = df_details[(df_details['order_date'].dt.date >= start_date) & 
                                      (df_details['order_date'].dt.date <= end_date)]
        
        # Join untuk hitung spending
        spending_data = orders_filtered.merge(details_filtered[['order_id', 'total_price']], on='order_id', how='left')
        spending_by_customer = spending_data.groupby('customer_id')['total_price'].sum().reset_index()
        spending_by_customer.columns = ['customer_id', 'filtered_spending']
        
        # Gabung dengan data customer
        df_cust = df_customers.merge(spending_by_customer, on='customer_id', how='left')
        df_cust['filtered_spending'] = pd.to_numeric(df_cust['filtered_spending'], errors='coerce').fillna(0)
    else:
        df_cust = df_customers.copy()
        df_cust['filtered_spending'] = 0.0
    
    df_cust['total_spending'] = pd.to_numeric(df_cust['total_spending'], errors='coerce').fillna(0)
    df_cust['filtered_spending'] = pd.to_numeric(df_cust['filtered_spending'], errors='coerce').fillna(0)
    
    # Metrics berdasarkan filter
    col1, col2, col3 = st.columns(3)
    with col1:
        active_customers = len(df_cust[df_cust['filtered_spending'] > 0])
        st.metric("Customer Aktif", f"{active_customers:,}")
    with col2:
        st.metric("Total Spending", format_rupiah(df_cust['filtered_spending'].sum()))
    with col3:
        avg = df_cust[df_cust['filtered_spending'] > 0]['filtered_spending'].mean() if active_customers > 0 else 0
        st.metric("Rata-rata Spending", format_rupiah(avg))
    
    st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    # Filter pencarian
    search = st.text_input("Cari customer (nama/email/telepon)")
    filtered = df_cust.copy()
    if search:
        filtered = filtered[
            filtered['customer_name'].str.contains(search, case=False, na=False) |
            filtered['email'].str.contains(search, case=False, na=False) |
            filtered['phone'].str.contains(search, case=False, na=False)
        ]
    
    # Tabel
    st.subheader("Daftar Customer")
    display = filtered[['customer_id', 'customer_name', 'email', 'phone', 'filtered_spending']].copy()
    display.columns = ['ID', 'Nama', 'Email', 'Telepon', 'Total Spending']
    display['Total Spending'] = display['Total Spending'].apply(format_rupiah)
    st.dataframe(display, use_container_width=True, hide_index=True)
    download_csv(filtered, 'customers.csv', 'Download CSV')
    
    st.markdown("---")
    
    # ===== EDIT/DELETE SECTION =====
    st.subheader("🔧 Edit atau Hapus Customer")
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        with st.expander("✏️ Edit Customer"):
            customer_ids = [int(x) for x in filtered['customer_id'].unique()]
            if customer_ids:
                selected_customer_id = st.selectbox("Pilih Customer untuk diedit", customer_ids, format_func=lambda x: f"ID {x}")
                customer_data = df_customers[df_customers['customer_id'] == selected_customer_id].iloc[0]
                
                with st.form("form_edit_customer"):
                    nama_edit = st.text_input("Nama Lengkap", value=customer_data['customer_name'])
                    email_edit = st.text_input("Email", value=customer_data['email'] if pd.notna(customer_data['email']) else "")
                    phone_edit = st.text_input("Telepon", value=customer_data['phone'] if pd.notna(customer_data['phone']) else "")
                    
                    if st.form_submit_button("💾 Simpan Perubahan"):
                        if update_customer(selected_customer_id, nama_edit, email_edit, phone_edit):
                            st.success("✅ Customer berhasil diupdate")
                            st.rerun()
                        else:
                            st.error("❌ Gagal update customer")
            else:
                st.info("Tidak ada customer yang bisa diedit")
    
    with col_e2:
        with st.expander("🗑️ Hapus Customer"):
            customer_ids = [int(x) for x in filtered['customer_id'].unique()]
            if customer_ids:
                selected_customer_id_del = st.selectbox("Pilih Customer untuk dihapus", customer_ids, format_func=lambda x: f"ID {x}", key="cust_delete")
                customer_data_del = df_customers[df_customers['customer_id'] == selected_customer_id_del].iloc[0]
                
                st.warning(f"⚠️ Yakin ingin menghapus customer: **{customer_data_del['customer_name']}**?")
                
                if st.button("🗑️ Hapus Sekarang", key="btn_delete_customer"):
                    if delete_customer(selected_customer_id_del):
                        st.success("✅ Customer berhasil dihapus")
                        st.rerun()
                    else:
                        st.error("❌ Gagal hapus customer")
            else:
                st.info("Tidak ada customer yang bisa dihapus")

# CATEGORIES

def tampilkan_categories():
    st.title("Kategori Menu")
    st.caption("Daftar kategori menu (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_categories.copy(), 'order_date', 'categories')
    
    cat_summary = filtered.groupby('category_name')['total_qty'].sum().reset_index()
    cat_summary = cat_summary.sort_values('total_qty', ascending=False)
    cat_summary.columns = ['Kategori', 'Terjual']
    
    # Metrics
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Kategori", f"{len(cat_summary):,}")
    with col2:
        st.metric("Total Item Terjual", f"{cat_summary['Terjual'].sum():,}")
    
    st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    st.subheader("Tabel Kategori")
    st.dataframe(cat_summary, use_container_width=True, hide_index=True)
    download_csv(cat_summary, 'categories.csv', 'Download CSV')
    
    st.markdown("---")
    st.subheader("🔧 Edit atau Hapus Kategori")
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        with st.expander("✏️ Edit Kategori"):
            cat_ids = df_categories['category_id'].unique()
            if len(cat_ids) > 0:
                selected_cat_id = st.selectbox("Pilih Kategori untuk diedit", cat_ids, format_func=lambda x: f"ID {x}")
                cat_data = df_categories[df_categories['category_id'] == selected_cat_id].iloc[0]
                
                with st.form("form_edit_category"):
                    cat_name_edit = st.text_input("Nama Kategori", value=cat_data['category_name'])
                    
                    if st.form_submit_button("💾 Simpan Perubahan"):
                        if update_category(selected_cat_id, cat_name_edit):
                            st.success("✅ Kategori berhasil diupdate")
                            st.rerun()
                        else:
                            st.error("❌ Gagal update kategori")
            else:
                st.info("Tidak ada kategori yang bisa diedit")
    
    with col_e2:
        with st.expander("🗑️ Hapus Kategori"):
            cat_ids = df_categories['category_id'].unique()
            if len(cat_ids) > 0:
                selected_cat_id_del = st.selectbox("Pilih Kategori untuk dihapus", cat_ids, format_func=lambda x: f"ID {x}", key="cat_delete")
                cat_data_del = df_categories[df_categories['category_id'] == selected_cat_id_del].iloc[0]
                
                st.warning(f"⚠️ Yakin ingin menghapus kategori: **{cat_data_del['category_name']}**?")
                
                if st.button("🗑️ Hapus Sekarang", key="btn_delete_category"):
                    if delete_category(selected_cat_id_del):
                        st.success("✅ Kategori berhasil dihapus")
                        st.rerun()
                    else:
                        st.error("❌ Gagal hapus kategori")
            else:
                st.info("Tidak ada kategori yang bisa dihapus")

# PAYMENT METHODS

def tampilkan_payment():
    st.title("Metode Pembayaran")
    st.caption("Daftar metode pembayaran (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_payment.copy(), 'order_date', 'payment')
    
    pay_summary = filtered.groupby('method_name')['revenue'].sum().reset_index()
    pay_summary = pay_summary.sort_values('revenue', ascending=False)
    pay_summary.columns = ['Metode', 'Revenue']
    
    # Metrics dinamis
    cols = st.columns(len(pay_summary) if len(pay_summary) <= 5 else 5)
    for i, (_, row) in enumerate(pay_summary.head(5).iterrows()):
        with cols[i]:
            st.metric(row['Metode'], format_rupiah(row['Revenue']))
    
    st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    st.subheader("Tabel Metode Pembayaran")
    pay_summary['Revenue'] = pay_summary['Revenue'].apply(format_rupiah)
    st.dataframe(pay_summary, use_container_width=True, hide_index=True)
    
    download_csv(pay_summary, 'payment_methods.csv', 'Download CSV')
    
    st.markdown("---")
    st.subheader("🔧 Edit atau Hapus Metode Pembayaran")
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        with st.expander("✏️ Edit Metode Pembayaran"):
            if not df_payment.empty:
                pay_ids = df_payment['payment_id'].unique()
                if len(pay_ids) > 0:
                    selected_pay_id = st.selectbox("Pilih Metode untuk diedit", pay_ids, format_func=lambda x: f"ID {x}")
                    pay_data = df_payment[df_payment['payment_id'] == selected_pay_id].iloc[0]
                    
                    with st.form("form_edit_payment"):
                        pay_name_edit = st.text_input("Nama Metode Pembayaran", value=pay_data['method_name'])
                        
                        if st.form_submit_button("💾 Simpan Perubahan"):
                            if update_payment_method(selected_pay_id, pay_name_edit):
                                st.success("✅ Metode pembayaran berhasil diupdate")
                                st.rerun()
                            else:
                                st.error("❌ Gagal update metode pembayaran")
                else:
                    st.info("Tidak ada metode pembayaran yang bisa diedit")
    
    with col_e2:
        with st.expander("🗑️ Hapus Metode Pembayaran"):
            if not df_payment.empty:
                pay_ids = df_payment['payment_id'].unique()
                if len(pay_ids) > 0:
                    selected_pay_id_del = st.selectbox("Pilih Metode untuk dihapus", pay_ids, format_func=lambda x: f"ID {x}", key="pay_delete")
                    pay_data_del = df_payment[df_payment['payment_id'] == selected_pay_id_del].iloc[0]
                    
                    st.warning(f"⚠️ Yakin ingin menghapus: **{pay_data_del['method_name']}**?")
                    
                    if st.button("🗑️ Hapus Sekarang", key="btn_delete_payment"):
                        if delete_payment_method(selected_pay_id_del):
                            st.success("✅ Metode pembayaran berhasil dihapus")
                            st.rerun()
                        else:
                            st.error("❌ Gagal hapus metode pembayaran")
                else:
                    st.info("Tidak ada metode pembayaran yang bisa dihapus")

# TABLES

def tampilkan_tables():
    st.title("Data Meja")
    st.caption("Informasi meja restoran (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_table_usage.copy(), 'order_date', 'tables')
    usage_summary = filtered.groupby(['table_number', 'capacity'])['times_used'].sum().reset_index()
    usage_summary['Meja'] = 'Meja ' + usage_summary['table_number'].astype(str)
    usage_summary = usage_summary.rename(columns={'times_used': 'Penggunaan'})
    
    # Metrics - berdasarkan data yang sudah difilter
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Meja", f"{len(df_tables):,}")
    with col2:
        st.metric("Total Kapasitas", f"{df_tables['capacity'].sum():,} orang")
    with col3:
        if not usage_summary.empty:
            top_meja = usage_summary.loc[usage_summary['Penggunaan'].idxmax(), 'table_number']
            st.metric("Meja Terfavorit", f"Meja {top_meja}")
    
    st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    st.subheader("Info Meja")
    st.dataframe(df_tables[['table_number', 'capacity', 'location', 'status']], use_container_width=True, hide_index=True)
    
    download_csv(df_tables, 'tables.csv', 'Download CSV')
    
    st.markdown("---")
    st.subheader("🔧 Edit atau Hapus Meja")
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        with st.expander("✏️ Edit Meja"):
            if not df_tables.empty:
                table_ids = df_tables['table_id'].unique()
                if len(table_ids) > 0:
                    selected_table_id = st.selectbox("Pilih Meja untuk diedit", table_ids, format_func=lambda x: f"ID {x}")
                    table_data = df_tables[df_tables['table_id'] == selected_table_id].iloc[0]
                    
                    with st.form("form_edit_table"):
                        table_num_edit = st.text_input("Nomor Meja", value=table_data['table_number'])
                        capacity_edit = st.number_input("Kapasitas", value=int(table_data['capacity']), min_value=1)
                        location_edit = st.text_input("Lokasi", value=table_data['location'])
                        status_opts = ['Available', 'Occupied', 'Reserved', 'Maintenance']
                        status_edit = st.selectbox("Status", status_opts, index=status_opts.index(table_data['status']))
                        
                        if st.form_submit_button("💾 Simpan Perubahan"):
                            if update_table(selected_table_id, table_num_edit, capacity_edit, location_edit, status_edit):
                                st.success("✅ Meja berhasil diupdate")
                                st.rerun()
                            else:
                                st.error("❌ Gagal update meja")
                else:
                    st.info("Tidak ada meja yang bisa diedit")
    
    with col_e2:
        with st.expander("🗑️ Hapus Meja"):
            if not df_tables.empty:
                table_ids = df_tables['table_id'].unique()
                if len(table_ids) > 0:
                    selected_table_id_del = st.selectbox("Pilih Meja untuk dihapus", table_ids, format_func=lambda x: f"ID {x}", key="table_delete")
                    table_data_del = df_tables[df_tables['table_id'] == selected_table_id_del].iloc[0]
                    
                    st.warning(f"⚠️ Yakin ingin menghapus: **Meja {table_data_del['table_number']}**?")
                    
                    if st.button("🗑️ Hapus Sekarang", key="btn_delete_table"):
                        if delete_table(selected_table_id_del):
                            st.success("✅ Meja berhasil dihapus")
                            st.rerun()
                        else:
                            st.error("❌ Gagal hapus meja")
                else:
                    st.info("Tidak ada meja yang bisa dihapus")

# MENU

def tampilkan_menu():
    st.title("Data Menu")
    st.caption("Daftar menu restoran (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_menu.copy(), 'order_date', 'menu')
    
    # Filter tambahan
    st.sidebar.markdown("**Filter Akses Menu**")
    menu_filter = st.sidebar.selectbox(
        "Tampilkan Menu", 
        ["Semua Menu", "Menu Paket (Member Only)", "Menu Reguler (Semua)"], 
        key="menu_type"
    )
    
    if menu_filter == "Menu Paket (Member Only)":
        filtered = filtered[filtered['member_only'] == 1]
    elif menu_filter == "Menu Reguler (Semua)":
        filtered = filtered[filtered['member_only'] == 0]
    
    # Filter harga
    if not filtered.empty:
        filtered['unit_price'] = pd.to_numeric(filtered['unit_price'], errors='coerce')
        min_p, max_p = float(filtered['unit_price'].min()), float(filtered['unit_price'].max())
        if min_p < max_p:
            price_range = st.sidebar.slider("Rentang Harga", min_p, max_p, (min_p, max_p), key="price_range")
            filtered = filtered[filtered['unit_price'].between(*price_range)]
    
    menu_summary = filtered.groupby(['menu_id', 'item_name', 'unit_price', 'category_name', 'member_only']).agg({
        'total_ordered': 'sum'
    }).reset_index().sort_values('total_ordered', ascending=False)
    
    # Hitung jumlah menu
    paket_count = len(menu_summary[menu_summary['member_only'] == 1])  # Menu paket (member only)
    reguler_count = len(menu_summary[menu_summary['member_only'] == 0])  # Menu reguler
    total_menu_member = paket_count + reguler_count  # Member bisa akses semua
    total_menu_guest = reguler_count  # Guest hanya reguler
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Menu", f"{len(menu_summary):,}")
    with col2:
        st.metric("Akses Member", f"{total_menu_member} menu")
    with col3:
        st.metric("Akses Guest", f"{total_menu_guest} menu")
    with col4:
        st.metric("Total Terjual", f"{menu_summary['total_ordered'].sum():,.0f}")
    
    # Info akses
    st.info(f"Member dapat mengakses semua {total_menu_member} menu (termasuk {paket_count} paket). Guest hanya dapat mengakses {total_menu_guest} menu reguler.")
    
    st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    # Tabel
    st.subheader("Daftar Menu")
    display = menu_summary[['item_name', 'unit_price', 'category_name', 'member_only', 'total_ordered']].copy()
    display.columns = ['Menu', 'Harga', 'Kategori', 'Akses', 'Terjual']
    display['Harga'] = display['Harga'].apply(format_rupiah)
    display['Akses'] = display['Akses'].map({1: 'Member Only', 0: 'Semua'})
    st.dataframe(display, use_container_width=True, hide_index=True)
    download_csv(menu_summary, 'menu.csv', 'Download CSV')
    
    st.markdown("---")
    st.subheader("🔧 Edit atau Hapus Menu")
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        with st.expander("✏️ Edit Menu"):
            if not menu_summary.empty:
                menu_ids = menu_summary['menu_id'].unique()
                if len(menu_ids) > 0:
                    selected_menu_id = st.selectbox("Pilih Menu untuk diedit", menu_ids, format_func=lambda x: f"ID {x}")
                    menu_data = menu_summary[menu_summary['menu_id'] == selected_menu_id].iloc[0]
                    
                    with st.form("form_edit_menu"):
                        item_name_edit = st.text_input("Nama Menu", value=menu_data['item_name'])
                        category_edit = st.selectbox("Kategori", df_categories['category_name'].unique(), index=list(df_categories['category_name'].unique()).index(menu_data['category_name']))
                        category_id_edit = df_categories[df_categories['category_name'] == category_edit]['category_id'].iloc[0]
                        price_edit = st.number_input("Harga", value=float(menu_data['unit_price']), min_value=0.0)
                        member_edit = st.checkbox("Member Only", value=bool(menu_data['member_only']))
                        desc_edit = st.text_input("Deskripsi", value="")
                        
                        if st.form_submit_button("💾 Simpan Perubahan"):
                            if update_menu(selected_menu_id, item_name_edit, category_id_edit, desc_edit, price_edit, 1 if member_edit else 0):
                                st.success("✅ Menu berhasil diupdate")
                                st.rerun()
                            else:
                                st.error("❌ Gagal update menu")
                else:
                    st.info("Tidak ada menu yang bisa diedit")
    
    with col_e2:
        with st.expander("🗑️ Hapus Menu"):
            if not menu_summary.empty:
                menu_ids = menu_summary['menu_id'].unique()
                if len(menu_ids) > 0:
                    selected_menu_id_del = st.selectbox("Pilih Menu untuk dihapus", menu_ids, format_func=lambda x: f"ID {x}", key="menu_delete")
                    menu_data_del = menu_summary[menu_summary['menu_id'] == selected_menu_id_del].iloc[0]
                    
                    st.warning(f"⚠️ Yakin ingin menghapus: **{menu_data_del['item_name']}**?")
                    
                    if st.button("🗑️ Hapus Sekarang", key="btn_delete_menu"):
                        if delete_menu(selected_menu_id_del):
                            st.success("✅ Menu berhasil dihapus")
                            st.rerun()
                        else:
                            st.error("❌ Gagal hapus menu")
                else:
                    st.info("Tidak ada menu yang bisa dihapus")

# ORDERS

def tampilkan_orders():
    st.title("Data Orders")
    st.caption("Riwayat pesanan (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_orders.copy(), 'order_date', 'orders')
    
    # Metrics
    completed = len(filtered[filtered['order_status'] == 'Completed'])
    cancelled = len(filtered[filtered['order_status'] == 'Cancelled'])
    dine_in = len(filtered[filtered['service_type'] == 'Dine In'])
    take_away = len(filtered[filtered['service_type'] == 'Take Away'])
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Order", f"{len(filtered):,}")
    with col2:
        st.metric("Completed", f"{completed:,}")
    with col3:
        st.metric("Cancelled", f"{cancelled:,}")
    with col4:
        st.metric("Dine In", f"{dine_in:,}")
    with col5:
        st.metric("Take Away", f"{take_away:,}")
    
    st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    # Tabel
    st.subheader("Daftar Orders")
    display = filtered[['order_id', 'customer_name', 'guest_name', 'service_type', 'order_status', 'method_name', 'order_time']].copy()
    display['Nama'] = display.apply(lambda r: r['customer_name'] if pd.notna(r['customer_name']) and r['customer_name'] != '' else r['guest_name'], axis=1)
    display['Tipe'] = display.apply(lambda r: 'Member' if pd.notna(r['customer_name']) and r['customer_name'] != '' else 'Guest', axis=1)
    display = display[['order_id', 'Nama', 'Tipe', 'service_type', 'order_status', 'method_name', 'order_time']]
    display.columns = ['ID', 'Nama', 'Tipe Pelanggan', 'Layanan', 'Status', 'Pembayaran', 'Waktu']
    st.dataframe(display, use_container_width=True, hide_index=True)
    download_csv(filtered, 'orders.csv', 'Download CSV')
    
    st.markdown("---")
    st.subheader("🔧 Edit atau Hapus Order")
    
    col_e1, col_e2 = st.columns(2)
    
    with col_e1:
        with st.expander("✏️ Edit Status Order"):
            if not filtered.empty:
                order_ids = filtered['order_id'].unique()
                if len(order_ids) > 0:
                    selected_order_id = st.selectbox("Pilih Order untuk diedit status", order_ids, format_func=lambda x: f"ID {x}")
                    order_data = filtered[filtered['order_id'] == selected_order_id].iloc[0]
                    
                    with st.form("form_edit_order"):
                        status_opts = ['Pending', 'Preparing', 'Ready', 'Completed', 'Cancelled']
                        current_status_idx = status_opts.index(order_data['order_status']) if order_data['order_status'] in status_opts else 0
                        status_edit = st.selectbox("Status Order", status_opts, index=current_status_idx)
                        
                        if st.form_submit_button("💾 Simpan Status"):
                            if update_order(selected_order_id, status_edit):
                                st.success("✅ Status order berhasil diupdate")
                                st.rerun()
                            else:
                                st.error("❌ Gagal update status order")
                else:
                    st.info("Tidak ada order yang bisa diedit")
    
    with col_e2:
        with st.expander("🗑️ Hapus Order"):
            if not filtered.empty:
                order_ids = filtered['order_id'].unique()
                if len(order_ids) > 0:
                    selected_order_id_del = st.selectbox("Pilih Order untuk dihapus", order_ids, format_func=lambda x: f"ID {x}", key="order_delete")
                    order_data_del = filtered[filtered['order_id'] == selected_order_id_del].iloc[0]
                    
                    st.warning(f"⚠️ Yakin ingin menghapus Order ID **{selected_order_id_del}** (Status: {order_data_del['order_status']})?")
                    
                    if st.button("🗑️ Hapus Sekarang", key="btn_delete_order"):
                        if delete_order(selected_order_id_del):
                            st.success("✅ Order berhasil dihapus")
                            st.rerun()
                        else:
                            st.error("❌ Gagal hapus order")

# ORDER DETAILS

def tampilkan_details():
    st.title("Order Details")
    st.caption("Detail item per pesanan (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_details.copy(), 'order_date', 'details')
    
    if not filtered.empty:
        total_qty = int(filtered['quantity'].sum())
        total_revenue = filtered['total_price'].sum()
        avg_per_order = filtered.groupby('order_id')['total_price'].sum().mean()
        total_transaksi = filtered['order_id'].nunique()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Item Order", f"{total_qty:,}")
        with col2:
            st.metric("Total Revenue", format_rupiah(total_revenue))
        with col3:
            st.metric("Avg per Order", format_rupiah(avg_per_order))
        with col4:
            st.metric("Total Transaksi", f"{total_transaksi:,}")
        
        st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    # Tabel
    st.subheader("Detail Pesanan")
    if not filtered.empty:
        display = filtered[['order_id', 'item_name', 'quantity', 'unit_price', 'total_price', 'request_note']].copy()
        display['subtotal'] = display['quantity'] * pd.to_numeric(display['unit_price'], errors='coerce')
        display = display[['order_id', 'item_name', 'quantity', 'unit_price', 'subtotal', 'request_note']]
        display.columns = ['Order ID', 'Menu', 'Qty', 'Harga Satuan', 'Total', 'Request']
        display['Harga Satuan'] = display['Harga Satuan'].apply(format_rupiah)
        display['Total'] = display['Total'].apply(format_rupiah)
        st.dataframe(display, use_container_width=True, hide_index=True)
    download_csv(filtered, 'order_details.csv', 'Download CSV')
    
    if not filtered.empty:
        st.markdown("---")
        st.subheader("🔧 Hapus Item dari Order")
        
        with st.expander("🗑️ Hapus Order Detail"):
            if not filtered.empty:
                detail_ids = filtered['order_detail_id'].unique()
                if len(detail_ids) > 0:
                    selected_detail_id = st.selectbox("Pilih item untuk dihapus", detail_ids, format_func=lambda x: f"ID {x}")
                    detail_data = filtered[filtered['order_detail_id'] == selected_detail_id].iloc[0]
                    
                    st.warning(f"⚠️ Yakin ingin menghapus item: **{detail_data['item_name']}** (Qty: {detail_data['quantity']}) dari Order ID **{detail_data['order_id']}**?")
                    
                    if st.button("🗑️ Hapus Item", key="btn_delete_detail"):
                        if delete_order_detail(selected_detail_id):
                            st.success("✅ Item berhasil dihapus dari order")
                            st.rerun()
                        else:
                            st.error("❌ Gagal hapus item")

# RESERVATIONS

def tampilkan_reservations():
    st.title("Reservations")
    st.caption("Daftar reservasi (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_reservations.copy(), 'reservation_date', 'reservations')
    
    if not filtered.empty:
        def extract_hour(val):
            try:
                if pd.isna(val): return 0
                val_str = str(val)
                time_part = val_str.split(' ')[-1] if 'days' in val_str else val_str
                return int(time_part.split(':')[0])
            except: return 0
        
        filtered['check_in_hour'] = filtered['check_in'].apply(extract_hour)
        
        table_counts = filtered['table_number'].value_counts()
        top_table = table_counts.idxmax()
        top_hour = filtered['check_in_hour'].value_counts().idxmax()
        avg_party = filtered['party_size'].mean()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Reservasi", f"{len(filtered):,}")
        with col2:
            st.metric("Meja Favorit", f"Meja {top_table}")
        with col3:
            st.metric("Jam Populer", f"{top_hour}:00")
        with col4:
            st.metric("Avg Party Size", f"{avg_party:.1f} orang")
        
        st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    # Tabel
    st.subheader("Daftar Reservasi")
    if not filtered.empty:
        display = filtered[['reservation_id', 'customer_name', 'table_number', 'reservation_date', 
                           'check_in', 'check_out', 'party_size', 'status']].copy()
        # Format check_in dan check_out sebagai jam detail (HH:MM:SS)
        def format_time(val):
            try:
                if pd.isna(val): return '-'
                val_str = str(val)
                if 'days' in val_str:
                    time_part = val_str.split(' ')[-1]
                else:
                    time_part = val_str
                return time_part
            except:
                return '-'
        display['check_in'] = display['check_in'].apply(format_time)
        display['check_out'] = display['check_out'].apply(format_time)
        display.columns = ['ID', 'Customer', 'Meja', 'Tanggal', 'Check-in', 'Check-out', 'Party', 'Status']
        st.dataframe(display, use_container_width=True, hide_index=True)
    download_csv(filtered, 'reservations.csv', 'Download CSV')
    
    if not filtered.empty:
        st.markdown("---")
        st.subheader("🔧 Edit atau Hapus Reservasi")
        
        col_e1, col_e2 = st.columns(2)
        
        with col_e1:
            with st.expander("✏️ Edit Reservasi"):
                if not filtered.empty:
                    res_ids = filtered['reservation_id'].unique()
                    if len(res_ids) > 0:
                        selected_res_id = st.selectbox("Pilih Reservasi untuk diedit", res_ids, format_func=lambda x: f"ID {x}")
                        res_data = filtered[filtered['reservation_id'] == selected_res_id].iloc[0]
                        
                        with st.form("form_edit_reservasi"):
                            party_edit = st.number_input("Party Size", value=int(res_data['party_size']), min_value=1)
                            status_opts = ['Pending', 'Confirmed', 'Cancelled', 'Completed']
                            status_idx = status_opts.index(res_data['status']) if res_data['status'] in status_opts else 0
                            status_edit = st.selectbox("Status Reservasi", status_opts, index=status_idx)
                            
                            if st.form_submit_button("💾 Simpan Perubahan"):
                                if update_reservation(selected_res_id, status=status_edit, party_size=party_edit):
                                    st.success("✅ Reservasi berhasil diupdate")
                                    st.rerun()
                                else:
                                    st.error("❌ Gagal update reservasi")
                    else:
                        st.info("Tidak ada reservasi yang bisa diedit")
        
        with col_e2:
            with st.expander("🗑️ Hapus Reservasi"):
                if not filtered.empty:
                    res_ids = filtered['reservation_id'].unique()
                    if len(res_ids) > 0:
                        selected_res_id_del = st.selectbox("Pilih Reservasi untuk dihapus", res_ids, format_func=lambda x: f"ID {x}", key="res_delete")
                        res_data_del = filtered[filtered['reservation_id'] == selected_res_id_del].iloc[0]
                        
                        st.warning(f"⚠️ Yakin ingin menghapus Reservasi ID **{selected_res_id_del}** ({res_data_del['reservation_date']})?")
                        
                        if st.button("🗑️ Hapus Sekarang", key="btn_delete_reservasi"):
                            if delete_reservation(selected_res_id_del):
                                st.success("✅ Reservasi berhasil dihapus")
                                st.rerun()
                            else:
                                st.error("❌ Gagal hapus reservasi")
                    else:
                        st.info("Tidak ada reservasi yang bisa dihapus")

# REVIEWS

def tampilkan_reviews():
    st.title("Reviews")
    st.caption("Ulasan dari pelanggan (Visualisasi ada di Dashboard Analitik)")
    
    filtered = filter_by_date_sidebar(df_reviews.copy(), 'review_date', 'reviews')
    
    if not filtered.empty:
        avg_rating = filtered['rating'].mean()
        total_reviews = len(filtered)
        rating_counts = filtered['rating'].value_counts().sort_index()
        most_common = rating_counts.idxmax()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Review", f"{total_reviews:,}")
        with col2:
            st.metric("Rata-rata Rating", f"{avg_rating:.2f}/5")
        with col3:
            st.metric("Rating Terbanyak", f"{most_common} Bintang")
        
        st.info("📊 Untuk visualisasi grafik, lihat **Dashboard Analitik**")
    
    # Tabel
    st.subheader("Daftar Review")
    if not filtered.empty:
        display = filtered[['review_id', 'order_id', 'customer_name', 'rating', 'comment', 'review_date']].copy()
        display.columns = ['ID', 'Order ID', 'Customer', 'Rating', 'Komentar', 'Tanggal']
        st.dataframe(display, use_container_width=True, hide_index=True)
    download_csv(filtered, 'reviews.csv', 'Download CSV')
    
    if not filtered.empty:
        st.markdown("---")
        st.subheader("🔧 Edit atau Hapus Review")
        
        col_e1, col_e2 = st.columns(2)
        
        with col_e1:
            with st.expander("✏️ Edit Review"):
                if not filtered.empty:
                    review_ids = filtered['review_id'].unique()
                    if len(review_ids) > 0:
                        selected_review_id = st.selectbox("Pilih Review untuk diedit", review_ids, format_func=lambda x: f"ID {x}")
                        review_data = filtered[filtered['review_id'] == selected_review_id].iloc[0]
                        
                        with st.form("form_edit_review"):
                            rating_edit = st.slider("Rating", 1, 5, int(review_data['rating']))
                            comment_edit = st.text_area("Komentar", value=review_data['comment'] if pd.notna(review_data['comment']) else "")
                            
                            if st.form_submit_button("💾 Simpan Perubahan"):
                                if update_review(selected_review_id, rating_edit, comment_edit):
                                    st.success("✅ Review berhasil diupdate")
                                    st.rerun()
                                else:
                                    st.error("❌ Gagal update review")
                    else:
                        st.info("Tidak ada review yang bisa diedit")
        
        with col_e2:
            with st.expander("🗑️ Hapus Review"):
                if not filtered.empty:
                    review_ids = filtered['review_id'].unique()
                    if len(review_ids) > 0:
                        selected_review_id_del = st.selectbox("Pilih Review untuk dihapus", review_ids, format_func=lambda x: f"ID {x}", key="review_delete")
                        review_data_del = filtered[filtered['review_id'] == selected_review_id_del].iloc[0]
                        
                        st.warning(f"⚠️ Yakin ingin menghapus Review ID **{selected_review_id_del}** dari {review_data_del['customer_name']}?")
                        
                        if st.button("🗑️ Hapus Sekarang", key="btn_delete_review"):
                            if delete_review_new(selected_review_id_del):
                                st.success("✅ Review berhasil dihapus")
                                st.rerun()
                            else:
                                st.error("❌ Gagal hapus review")

# CUSTOM VIEW

def tampilkan_custom():
    st.title("Custom View")
    st.caption("Pilih tabel, kolom, dan gabungkan data sesuai kebutuhan")
    
    st.sidebar.markdown("**Filter Tanggal**")
    if not df_orders.empty:
        min_date = df_orders['order_date'].min().date()
        max_date = df_orders['order_date'].max().date()
        
        if 'custom_date' not in st.session_state:
            st.session_state['custom_date'] = (min_date, max_date)
        
        if st.sidebar.button("Reset Tanggal", key="reset_custom"):
            st.session_state['custom_date'] = (min_date, max_date)
            st.rerun()
        
        date_range = st.sidebar.date_input(
            "Rentang Waktu",
            min_value=min_date,
            max_value=max_date,
            key="custom_date"
        )
        if len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date, end_date = min_date, max_date
    else:
        start_date, end_date = None, None
    
    # Mode: Tabel Terpisah atau Gabungan
    mode = st.radio("Mode Tampilan", ["Tabel Terpisah", "Gabungkan Tabel"], horizontal=True)
    
    # Daftar semua tabel
    tabel_info = {
        "Customers": {"df": df_customers, "date_col": None, "key": "customer_id"},
        "Categories": {"df": df_categories, "date_col": "order_date", "key": "category_id"},
        "Payment Methods": {"df": df_payment, "date_col": "order_date", "key": "payment_id"},
        "Tables": {"df": df_tables, "date_col": None, "key": "table_id"},
        "Menu": {"df": df_menu, "date_col": "order_date", "key": "menu_id"},
        "Orders": {"df": df_orders, "date_col": "order_date", "key": "order_id"},
        "Order Details": {"df": df_details, "date_col": "order_date", "key": "order_detail_id"},
        "Reservations": {"df": df_reservations, "date_col": "reservation_date", "key": "reservation_id"},
        "Reviews": {"df": df_reviews, "date_col": "review_date", "key": "review_id"}
    }
    
    if mode == "Tabel Terpisah":
        # Mode tabel terpisah (seperti sebelumnya)
        selected_tables = st.multiselect(
            "Pilih Tabel",
            options=list(tabel_info.keys()),
            default=[],
            placeholder="Pilih satu atau lebih tabel..."
        )
        
        if not selected_tables:
            st.info("Silakan pilih minimal satu tabel.")
            return
        
        st.markdown("---")
        
        for tabel_name in selected_tables:
            info = tabel_info[tabel_name]
            df = info["df"].copy()
            date_col = info["date_col"]
            
            if date_col and start_date and end_date and date_col in df.columns:
                df = df[(df[date_col].dt.date >= start_date) & (df[date_col].dt.date <= end_date)]
            
            with st.expander(f"Tabel: {tabel_name}", expanded=True):
                all_columns = list(df.columns)
                selected_columns = st.multiselect(
                    f"Pilih Kolom",
                    options=all_columns,
                    default=all_columns,
                    key=f"cols_{tabel_name}"
                )
                
                if selected_columns:
                    df_display = df[selected_columns]
                    st.metric("Total Baris", f"{len(df_display):,}")
                    st.dataframe(df_display, use_container_width=True, hide_index=True)
                    
                    csv = df_display.to_csv(index=False).encode('utf-8')
                    st.download_button(f"Download CSV", csv, f"{tabel_name}.csv", key=f"dl_{tabel_name}")
    
    else:
        # Mode gabungkan tabel
        st.markdown("### Gabungkan Tabel")
        st.info("Pilih tabel yang ingin digabungkan. Tabel akan di-join berdasarkan kolom yang sesuai.")
        
        # Pilihan join yang tersedia
        join_options = {
            "Orders + Customers": {
                "tables": ["Orders", "Customers"],
                "description": "Data order dengan info customer",
                "join": lambda: df_orders.merge(df_customers[['customer_id', 'email', 'phone']], on='customer_id', how='left')
            },
            "Orders + Order Details + Menu": {
                "tables": ["Orders", "Order Details", "Menu"],
                "description": "Detail order lengkap dengan info menu",
                "join": lambda: df_orders.merge(
                    df_details, on='order_id', how='left', suffixes=('', '_det')
                ).merge(
                    df_menu[['menu_id', 'item_name', 'unit_price', 'category_name']].drop_duplicates(), 
                    on='menu_id', how='left', suffixes=('', '_menu')
                )
            },
            "Orders + Payment Methods": {
                "tables": ["Orders", "Payment Methods"],
                "description": "Data order dengan metode pembayaran",
                "join": lambda: df_orders.merge(
                    df_payment[['payment_id', 'method_name']].drop_duplicates(), 
                    on='payment_id', how='left'
                )
            },
            "Reservations + Customers + Tables": {
                "tables": ["Reservations", "Customers", "Tables"],
                "description": "Reservasi dengan info customer dan meja",
                "join": lambda: df_reservations.merge(
                    df_customers[['customer_id', 'email', 'phone']], on='customer_id', how='left'
                ).merge(
                    df_tables[['table_id', 'location', 'status']], on='table_id', how='left'
                )
            },
            "Reviews + Orders + Customers": {
                "tables": ["Reviews", "Orders", "Customers"],
                "description": "Review dengan info order dan customer",
                "join": lambda: df_reviews.merge(
                    df_orders[['order_id', 'customer_id', 'order_date', 'service_type']], 
                    on='order_id', how='left'
                ).merge(
                    df_customers[['customer_id', 'email', 'phone']], on='customer_id', how='left'
                )
            },
            "Menu + Categories": {
                "tables": ["Menu", "Categories"],
                "description": "Menu dengan info kategori",
                "join": lambda: df_menu.merge(
                    df_categories[['category_id', 'category_name']].drop_duplicates(),
                    on='category_name', how='left'
                )
            },
            "Full Order Report": {
                "tables": ["Orders", "Customers", "Order Details", "Menu", "Payment Methods"],
                "description": "Laporan order lengkap (semua informasi)",
                "join": lambda: df_orders.merge(
                    df_customers[['customer_id', 'email', 'phone']], on='customer_id', how='left'
                ).merge(
                    df_details[['order_id', 'menu_id', 'quantity', 'total_price', 'request_note']], 
                    on='order_id', how='left'
                ).merge(
                    df_menu[['menu_id', 'item_name', 'category_name']].drop_duplicates(),
                    on='menu_id', how='left'
                )
            }
        }
        
        selected_join = st.selectbox(
            "Pilih Kombinasi Tabel",
            options=list(join_options.keys()),
            format_func=lambda x: f"{x} - {join_options[x]['description']}"
        )
        
        if selected_join:
            join_info = join_options[selected_join]
            
            st.caption(f"Tabel yang digabungkan: {', '.join(join_info['tables'])}")
            
            try:
                df_joined = join_info["join"]()
                
                # Filter tanggal jika ada
                date_cols = ['order_date', 'reservation_date', 'review_date']
                for dc in date_cols:
                    if dc in df_joined.columns:
                        df_joined[dc] = pd.to_datetime(df_joined[dc], errors='coerce')
                        if start_date and end_date:
                            df_joined = df_joined[(df_joined[dc].dt.date >= start_date) & (df_joined[dc].dt.date <= end_date)]
                        break
                
                # Pilih kolom
                all_cols = list(df_joined.columns)
                selected_cols = st.multiselect(
                    "Pilih Kolom yang Ditampilkan",
                    options=all_cols,
                    default=all_cols[:15] if len(all_cols) > 15 else all_cols,
                    key="join_cols"
                )
                
                if selected_cols:
                    df_display = df_joined[selected_cols].copy()
                    
                    # Search
                    search = st.text_input("Cari data", key="join_search")
                    if search:
                        mask = df_display.apply(lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1)
                        df_display = df_display[mask]
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Total Baris", f"{len(df_display):,}")
                    with col2:
                        st.metric("Total Kolom", f"{len(selected_cols):,}")
                    
                    st.dataframe(df_display, use_container_width=True, hide_index=True)
                    
                    csv = df_display.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        "Download Hasil Gabungan (CSV)",
                        csv,
                        f"{selected_join.lower().replace(' ', '_')}.csv",
                        key="dl_joined"
                    )
            except Exception as e:
                st.error(f"Error menggabungkan tabel: {str(e)}")

# INPUT DATA KASIR (Menggantikan MANAGE DATA)
def tampilkan_input_kasir():
    st.title("Input Data Kasir & Reservasi")
    st.caption("Sistem pencatatan transaksi order dan reservasi meja")
    
    tabs = st.tabs(["📝 Input Order", "📅 Input Reservasi", "👥 Buat Member Baru"])
    
    # ===== TAB 1: INPUT ORDER =====
    with tabs[0]:
        st.subheader("Form Input Order (Kasir)")
        st.info("Isi form di bawah untuk mencatat transaksi order pelanggan")
        
        # Initialize session state
        if 'order_menu_items' not in st.session_state:
            st.session_state['order_menu_items'] = []
        
        # ===== BAGIAN 1: DATA PELANGGAN & PEMBAYARAN (OUTSIDE FORM) =====
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📋 Data Pelanggan")
            tipe_pelanggan = st.radio("Tipe Pelanggan", ["Member", "Bukan Member"], key="tipe_order")
            
            customer_id = None
            guest_name = None
            
            if tipe_pelanggan == "Member":
                customers_list = get_customers_list()
                if customers_list:
                    search_member = st.text_input("🔍 Cari Member", placeholder="Ketik nama atau ID member")
                    
                    # Filter customers berdasarkan pencarian
                    filtered_customers = [c for c in customers_list if 
                                         search_member.lower() in c[1].lower() or 
                                         search_member in str(c[0])]
                    
                    if filtered_customers:
                        cust_options = [f"{c[1]} (ID: {c[0]})" for c in filtered_customers]
                        pilih_cust = st.selectbox("Pilih dari hasil pencarian", cust_options, key="cust_select")
                        customer_id = [c[0] for c in filtered_customers if f"{c[1]} (ID: {c[0]})" == pilih_cust][0]
                    else:
                        if search_member:
                            st.warning("Member tidak ditemukan")
                else:
                    st.warning("Belum ada member. Buat member baru di tab 'Buat Member Baru'")
            else:
                guest_name = st.text_input("Nama Tamu", placeholder="Contoh: Tamu Umum", key="guest_order")
            
            st.markdown("### 💳 Pembayaran & Layanan")
            payment_list = get_payment_methods_list()
            if payment_list:
                pay_dict = {p[1]: p[0] for p in payment_list}
                payment_method = st.selectbox("Metode Pembayaran", list(pay_dict.keys()), key="payment_order")
                payment_id = pay_dict[payment_method]
            else:
                st.error("Data metode pembayaran tidak tersedia")
                payment_id = None
            
            service_type = st.selectbox("Tipe Layanan", ["Dine In", "Take Away"], key="service_order")
            
            table_id = None
            if service_type == "Dine In":
                st.markdown("### 🪑 Pilih Meja")
                tables_list = get_tables_list()
                if tables_list:
                    table_dict = {f"Meja {t[1]} - Kapasitas {t[2]} ({t[3]})": t[0] for t in tables_list}
                    pilih_table = st.selectbox("Pilih Meja", list(table_dict.keys()), key="table_order")
                    table_id = table_dict[pilih_table]
                else:
                    st.error("Data meja tidak tersedia")
        
        with col2:
            st.markdown("### 🍽️ Daftar Menu yang Dipesan")
            
            menu_list = get_menu_list()
            if menu_list:
                # Display menu items yang sudah dipilih
                if st.session_state['order_menu_items']:
                    st.caption(f"✓ {len(st.session_state['order_menu_items'])} menu dipilih")
                    for i, item in enumerate(st.session_state['order_menu_items']):
                        col_item1, col_item2, col_item3 = st.columns([2, 1, 0.3])
                        with col_item1:
                            st.write(f"• {item['name']} ({item['qty']}x)")
                        with col_item2:
                            st.write(f"{format_rupiah(item['price'] * item['qty'])}")
                        with col_item3:
                            if st.button("✕", key=f"rm_menu_{i}", help="Hapus"):
                                st.session_state['order_menu_items'].pop(i)
                                st.rerun()
                else:
                    st.info("Belum ada menu dipilih")
                
                st.markdown("---")
                
                # Tambah menu baru (OUTSIDE FORM - pake button biasa)
                st.markdown("**➕ Tambah Menu Baru**")
                menu_options = [m[1] for m in menu_list]
                pilih_menu_name = st.selectbox("Pilih Menu", menu_options, key="menu_select_new")
                
                # Cari menu_id dan harga
                selected_menu_id = [m[0] for m in menu_list if m[1] == pilih_menu_name][0]
                selected_menu_price = [m[2] for m in menu_list if m[1] == pilih_menu_name][0]
                
                qty_new = st.number_input("Jumlah", min_value=1, value=1, key="new_qty")
                request_note_new = st.text_input("Catatan (opsional)", placeholder="Tanpa gula, extra pedas", key="new_note")
                
                # BUTTON OUTSIDE FORM - ini yang penting!
                if st.button("➕ Tambah ke Pesanan", key="btn_add_menu", use_container_width=True):
                    st.session_state['order_menu_items'].append({
                        'menu_id': selected_menu_id,
                        'name': pilih_menu_name,
                        'price': selected_menu_price,
                        'qty': qty_new,
                        'note': request_note_new
                    })
                    st.rerun()
                
                # Hitung total dari session state
                total_from_state = sum(item['qty'] * item['price'] for item in st.session_state['order_menu_items'])
                
                st.markdown("---")
                col_t1, col_t2 = st.columns(2)
                with col_t1:
                    st.metric("Total Order", format_rupiah(total_from_state))
                with col_t2:
                    st.metric("Items", f"{len(st.session_state['order_menu_items'])} menu")
            else:
                st.error("Data menu tidak tersedia")
        
        st.markdown("---")
        
        # ===== BAGIAN 2: FORM SUBMIT (DALAM FORM) =====
        with st.form("form_input_order", clear_on_submit=True):
            submit_order = st.form_submit_button("🔐 Simpan Order", use_container_width=True)
            
            if submit_order:
                # Convert session state ke order_items
                order_items = [{'menu_id': item['menu_id'], 'quantity': item['qty'], 
                               'request_note': item['note'], 'unit_price': item['price']} 
                              for item in st.session_state['order_menu_items']]
                
                # Validasi
                if tipe_pelanggan == "Member" and not customer_id:
                    st.error("⚠️ Cari dan pilih member terlebih dahulu")
                elif tipe_pelanggan == "Bukan Member" and not guest_name:
                    st.error("⚠️ Nama tamu harus diisi untuk order bukan member")
                elif service_type == "Dine In" and not table_id:
                    st.error("⚠️ Pilih meja untuk Dine In")
                elif not order_items:
                    st.error("⚠️ Minimal ada 1 menu yang dipesan")
                elif not payment_id:
                    st.error("⚠️ Pilih metode pembayaran")
                else:
                    # Insert order ke database
                    order_id = insert_order_with_details(customer_id, guest_name, service_type, table_id, payment_id, order_items)
                    
                    if order_id:
                        # Update status meja jika ada
                        if table_id and service_type == "Dine In":
                            update_table_status(table_id, "Occupied")
                        
                        # Clear session state
                        st.session_state['order_menu_items'] = []
                        
                        st.success(f"✅ Order berhasil disimpan! (Order ID: {order_id})")
                        st.balloons()
                    else:
                        st.error("❌ Terjadi kesalahan saat menyimpan order")
            
            if submit_order:
                # Convert session state ke order_items
                order_items = [{'menu_id': item['menu_id'], 'quantity': item['qty'], 
                               'request_note': item['note'], 'unit_price': item['price']} 
                              for item in st.session_state['order_menu_items']]
                
                # Validasi
                if tipe_pelanggan == "Member" and not customer_id:
                    st.error("⚠️ Cari dan pilih member terlebih dahulu")
                elif tipe_pelanggan == "Bukan Member" and not guest_name:
                    st.error("⚠️ Nama tamu harus diisi untuk order bukan member")
                elif service_type == "Dine In" and not table_id:
                    st.error("⚠️ Pilih meja untuk Dine In")
                elif not order_items:
                    st.error("⚠️ Minimal ada 1 menu yang dipesan")
                elif not payment_id:
                    st.error("⚠️ Pilih metode pembayaran")
                else:
                    # Insert order ke database
                    order_id = insert_order_with_details(customer_id, guest_name, service_type, table_id, payment_id, order_items)
                    
                    if order_id:
                        # Update status meja jika ada
                        if table_id and service_type == "Dine In":
                            update_table_status(table_id, "Occupied")
                        
                        # Clear session state
                        st.session_state['order_menu_items'] = []
                        
                        st.success(f"✅ Order berhasil disimpan! (Order ID: {order_id})")
                        st.balloons()
                    else:
                        st.error("❌ Terjadi kesalahan saat menyimpan order")
    
    # ===== TAB 2: INPUT RESERVASI =====
    with tabs[1]:
        st.subheader("Form Input Reservasi")
        st.info("Isi form di bawah untuk mencatat reservasi meja pelanggan")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 👥 Data Pelanggan")
            tipe_res = st.radio("Jenis Reservasi", ["Member", "Guest"], key="tipe_res", horizontal=True)
            
            customer_id = None
            guest_name = None
            guest_phone = None
            
            if tipe_res == "Member":
                customers_list = get_customers_list()
                if customers_list:
                    search_member_res = st.text_input("🔍 Cari Member", placeholder="Ketik nama atau ID member", key="search_member_res")
                    
                    # Filter customers berdasarkan pencarian
                    filtered_customers_res = [c for c in customers_list if 
                                              search_member_res.lower() in c[1].lower() or 
                                              search_member_res in str(c[0])]
                    
                    if filtered_customers_res:
                        cust_options_res = [f"{c[1]} (ID: {c[0]})" for c in filtered_customers_res]
                        pilih_cust_res = st.selectbox("Pilih dari hasil pencarian", cust_options_res, key="cust_res_select")
                        customer_id = [c[0] for c in filtered_customers_res if f"{c[1]} (ID: {c[0]})" == pilih_cust_res][0]
                    else:
                        if search_member_res:
                            st.warning("Member tidak ditemukan")
                else:
                    st.warning("Belum ada member. Buat member baru di tab 'Buat Member Baru'")
            else:
                guest_name = st.text_input("Nama Tamu", placeholder="Contoh: Budi Santoso", key="guest_name_res")
                guest_phone = st.text_input("No. Telepon Tamu", placeholder="Contoh: 081234567890", key="guest_phone_res")
            
            st.markdown("### 🪑 Pilih Meja")
            tables_list = get_tables_list()
            if tables_list:
                table_dict = {f"Meja {t[1]} - Kapasitas {t[2]} ({t[3]})": t[0] for t in tables_list}
                pilih_table = st.selectbox("Pilih Meja", list(table_dict.keys()), key="table_res_select")
                table_id = table_dict[pilih_table]
            else:
                st.error("Data meja tidak tersedia")
                table_id = None
        
        with col2:
            st.markdown("### 📅 Jadwal Reservasi")
            reservation_date = st.date_input("Tanggal Reservasi", key="res_date")
            check_in = st.time_input("Jam Check-in", value=pd.to_datetime("12:00").time(), key="res_checkin")
            check_out = st.time_input("Jam Check-out", value=pd.to_datetime("14:00").time(), key="res_checkout")
            
            st.markdown("### 📝 Detail Reservasi")
            party_size = st.number_input("Jumlah Tamu", min_value=1, value=2, key="res_party")
            special_request = st.text_area("Permintaan Khusus (opsional)", placeholder="Contoh: Kue ulang tahun, dekorasi bunga", height=80, key="res_request")
        
        st.markdown("---")
        
        # Form submit (ONLY submit button inside form)
        with st.form("form_input_reservasi", clear_on_submit=True):
            submit_res = st.form_submit_button("🔐 Simpan Reservasi", use_container_width=True)
            
            if submit_res:
                if tipe_res == "Member" and not customer_id:
                    st.error("⚠️ Cari dan pilih member terlebih dahulu")
                elif tipe_res == "Guest" and not guest_name:
                    st.error("⚠️ Nama tamu harus diisi")
                elif not table_id:
                    st.error("⚠️ Pilih meja")
                else:
                    success = insert_reservation(customer_id, table_id, reservation_date, check_in, check_out, party_size, special_request)
                    
                    if success:
                        st.success(f"✅ Reservasi berhasil disimpan untuk {reservation_date}!")
                        st.balloons()
                    else:
                        st.error("❌ Terjadi kesalahan saat menyimpan reservasi")
    
    # ===== TAB 3: BUAT MEMBER BARU =====
    with tabs[2]:
        st.subheader("Form Buat Member Baru")
        st.info("Buat customer member baru yang dapat melakukan reservasi dan menikmati akses menu khusus")
        
        col1, col2 = st.columns(2)
        
        with col1:
            nama = st.text_input("Nama Lengkap", placeholder="Contoh: John Doe", key="member_name")
            email = st.text_input("Email", placeholder="Contoh: john@email.com", key="member_email")
        
        with col2:
            phone = st.text_input("No. Telepon (opsional)", placeholder="Contoh: 081234567890", key="member_phone")
        
        st.markdown("---")
        
        with st.form("form_buat_member", clear_on_submit=True):
            submit_member = st.form_submit_button("✅ Daftar Member Baru", use_container_width=True)
            
            if submit_member:
                if not nama:
                    st.error("⚠️ Nama lengkap harus diisi")
                elif not email:
                    st.error("⚠️ Email harus diisi")
                else:
                    customer_id = add_customer_cashier(nama, email, phone if phone else "")
                    
                    if customer_id:
                        st.success(f"✅ Member baru '{nama}' berhasil dibuat! (Member ID: {customer_id})")
                        st.balloons()
                    else:
                        st.error("❌ Terjadi kesalahan saat membuat member baru")
        
        # Tampilkan daftar member
        st.markdown("---")
        st.subheader("Daftar Member Terdaftar")
        customers_list = get_customers_list()
        if customers_list:
            df_members = pd.DataFrame(customers_list, columns=['ID', 'Nama'])
            st.dataframe(df_members, use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada member terdaftar")


# SIDEBAR NAVIGATION|]{}
st.sidebar.title("Restaurant Dashboard")
st.sidebar.markdown("---")

halaman = st.sidebar.radio(
    "Navigasi",
    options=[
        "Dashboard",
        "Customers",
        "Categories", 
        "Payment Methods",
        "Tables",
        "Menu",
        "Orders",
        "Order Details",
        "Reservations",
        "Reviews",
        "Custom",
        "Input Data Kasir"
    ],
    index=0
)

st.sidebar.markdown("---")

# Render halaman
if halaman == "Dashboard":
    tampilkan_dashboard()
elif halaman == "Customers":
    tampilkan_customers()
elif halaman == "Categories":
    tampilkan_categories()
elif halaman == "Payment Methods":
    tampilkan_payment()
elif halaman == "Tables":
    tampilkan_tables()
elif halaman == "Menu":
    tampilkan_menu()
elif halaman == "Orders":
    tampilkan_orders()
elif halaman == "Order Details":
    tampilkan_details()
elif halaman == "Reservations":
    tampilkan_reservations()
elif halaman == "Reviews":
    tampilkan_reviews()
elif halaman == "Custom":
    tampilkan_custom()
elif halaman == "Input Data Kasir":
    tampilkan_input_kasir()

st.sidebar.caption("© 2025 Restaurant Order Management")
