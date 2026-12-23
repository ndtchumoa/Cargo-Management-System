import { useEffect, useState } from "react";
import { invoicesApi, assignmentsApi } from "../api/orders";

const money = value => value.toLocaleString("vi-VN") + " đ";
const payment = { "Da thanh toan": "Đã thanh toán", "Chua thanh toan": "Chưa thanh toán" };

function Records({ title, load, columns, rowId }) {
  const [rows, setRows] = useState(null);
  const [search, setSearch] = useState("");
  useEffect(() => {
    let active = true;
    load().then(res => { if (active) setRows(res.data); })
      .catch(() => { if (active) setRows(false); });
    return () => { active = false; };
  }, [load]);

  if (rows === false) return <p role="alert">Không tải được dữ liệu. Hãy kiểm tra kết nối API.</p>;
  if (!rows) return <p>Đang tải…</p>;
  const visible = rows.filter(row => columns.some(([, get]) =>
    String(get(row)).toLowerCase().includes(search.trim().toLowerCase())));
  return (
    <section>
      <h1 style={{fontSize:22,marginBottom:20}}>{title}</h1>
      <div style={{background:"white",padding:20,borderRadius:12,overflowX:"auto"}}>
        <input type="search" aria-label={"Tìm trong " + title} placeholder="Tìm trong bảng"
          value={search} onChange={event => setSearch(event.target.value)}
          style={{padding:10,border:"1px solid #cbd5e1",borderRadius:8,marginRight:12}} />
        <span aria-live="polite">{visible.length} / {rows.length}</span>
        <table style={{width:"100%",fontSize:14,borderCollapse:"collapse",marginTop:16}}>
          <thead><tr>{columns.map(([label]) =>
            <th key={label} style={{padding:12,textAlign:"left",background:"#f4f6f9"}}>{label}</th>)}</tr></thead>
          <tbody>{visible.map(row => <tr key={row[rowId]} style={{borderTop:"1px solid #e5e7eb"}}>
            {columns.map(([label,get]) => <td key={label} style={{padding:12}}>{get(row)}</td>)}
          </tr>)}</tbody>
        </table>
        {!visible.length && <p style={{padding:12}}>Không có kết quả.</p>}
      </div>
    </section>
  );
}

export function Invoices() {
  return <Records title="Hóa đơn" load={invoicesApi.getAll} rowId="ID_HD" columns={[
    ["Mã hóa đơn", r => r.ID_HD], ["Ngày lập", r => new Date(r.THOI_GIAN_TAO).toLocaleDateString("vi-VN")],
    ["Số đơn", r => r.so_don_hang], ["Giá trị hàng", r => money(r.tong_gia_tri_hang)],
    ["Phí ước tính", r => money(r.tong_cod)], ["Tổng phải thu", r => money(r.tong_tien_phai_thu)],
    ["Trạng thái", r => payment[r.TRANG_THAI] || r.TRANG_THAI],
  ]} />;
}

export function Operations() {
  return <Records title="Phân công vận chuyển" load={assignmentsApi.getAll} rowId="ID_PC" columns={[
    ["Mã", r => r.ID_PC], ["Ca làm", r => r.CA_LAM], ["Chặng đường", r => r.ten_chang],
    ["Nhân viên", r => r.ten_nv], ["Biển số", r => r.BIEN_SO], ["Loại xe", r => r.loai_pt],
  ]} />;
}
