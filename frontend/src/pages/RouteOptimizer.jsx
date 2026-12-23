import { useState } from "react";
import { Route, Truck } from "lucide-react";
import { optimizeApi } from "../api/orders";

const DTC_OPTIONS = [
  { id:"DTC001", name:"Kho Hà Nội"    },
  { id:"DTC002", name:"Kho Đà Nẵng"   },
  { id:"DTC003", name:"Kho TP. HCM"   },
  { id:"DTC004", name:"Kho Hải Phòng" },
  { id:"DTC005", name:"Kho Cần Thơ"   },
  { id:"DTC006", name:"Kho Vinh"      },
  { id:"DTC007", name:"Kho Vũng Tàu"  },
  { id:"DTC008", name:"Kho Thái Nguyên"},
  { id:"DTC009", name:"Kho Hội An"    },
  { id:"DTC010", name:"Kho Huế"       },
];

const fmt    = (n) => new Intl.NumberFormat("vi-VN").format(n) + " đ";
const fmtNum = (n) => new Intl.NumberFormat("vi-VN").format(n);

export default function RouteOptimizer() {
  const [from,   setFrom]   = useState("");
  const [to,     setTo]     = useState("");
  const [weight, setWeight] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error,  setError]  = useState("");

  const search = () => {
    if (!from || !to || !weight) { setError("Vui lòng điền đầy đủ thông tin"); return; }
    if (!(Number(weight) > 0)) { setError("Khối lượng phải lớn hơn 0"); return; }
    if (from === to) { setError("Điểm xuất phát và điểm đích không được trùng nhau"); return; }
    setError(""); setResult(null); setLoading(true);
    optimizeApi.route(from, to, parseFloat(weight))
      .then(r => setResult(r.data))
      .catch(e => setError(typeof e.response?.data?.detail === "string" ? e.response.data.detail : "Không tìm thấy lộ trình phù hợp"))
      .finally(() => setLoading(false));
  };

  return (
    <div>
      <h1 style={{ fontSize:22, fontWeight:700, color:"#1a1f2e", marginBottom:"1.5rem" }}>
        Tối ưu lộ trình
      </h1>

      {/* Input form */}
      <div style={{ background:"#fff", borderRadius:12, padding:"1.5rem",
        boxShadow:"0 1px 4px rgba(0,0,0,0.07)", marginBottom:"1.5rem" }}>
        <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr 1fr auto", gap:14, alignItems:"end" }}>

          <div>
            <label style={{ fontSize:12, color:"#6b7280", display:"block", marginBottom:6 }}>
              Điểm xuất phát
            </label>
            <select value={from} disabled={loading} onChange={e => { setResult(null); setError(""); setFrom(e.target.value); if (e.target.value === to) setTo(""); }} style={{
              width:"100%", padding:"9px 12px", borderRadius:8, fontSize:14,
              border:"1px solid #e5e7eb", outline:"none", background:"#fff", color:"#1a1f2e",
            }}>
              <option value="">-- Chọn kho --</option>
              {DTC_OPTIONS.map(d => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ fontSize:12, color:"#6b7280", display:"block", marginBottom:6 }}>
              Điểm đích
            </label>
            <select value={to} disabled={loading} onChange={e => { setResult(null); setError(""); setTo(e.target.value); }} style={{
              width:"100%", padding:"9px 12px", borderRadius:8, fontSize:14,
              border:"1px solid #e5e7eb", outline:"none", background:"#fff", color:"#1a1f2e",
            }}>
              <option value="">-- Chọn kho --</option>
              {DTC_OPTIONS.filter(d => d.id !== from).map(d => (
                <option key={d.id} value={d.id}>{d.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ fontSize:12, color:"#6b7280", display:"block", marginBottom:6 }}>
              Khối lượng (kg)
            </label>
            <input type="number" min="0.1" step="0.1" value={weight}
              disabled={loading} onChange={e => { setResult(null); setError(""); setWeight(e.target.value); }}
              placeholder="VD: 5.0"
              style={{
                width:"100%", padding:"9px 12px", borderRadius:8, fontSize:14,
                border:"1px solid #e5e7eb", outline:"none", boxSizing:"border-box",
              }} />
          </div>

          <button onClick={search} disabled={loading} style={{
            display:"flex", alignItems:"center", gap:8,
            background:"#4f9cf9", color:"#fff", border:"none",
            borderRadius:8, padding:"9px 20px", fontSize:14,
            fontWeight:600, cursor:"pointer", whiteSpace:"nowrap",
          }}>
            <Route size={16} />
            {loading ? "Đang tính..." : "Tìm lộ trình"}
          </button>
        </div>

        {error && (
          <div style={{ marginTop:12, color:"#ef4444", fontSize:13,
            background:"#fee2e2", borderRadius:8, padding:"8px 12px" }}>
            {error}
          </div>
        )}
      </div>

      {/* Result */}
      {result && (
        <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:16 }}>

          {/* Path visualization */}
          <div style={{ background:"#fff", borderRadius:12, padding:"1.5rem",
            boxShadow:"0 1px 4px rgba(0,0,0,0.07)" }}>
            <h2 style={{ fontSize:15, fontWeight:600, color:"#1a1f2e", marginBottom:"1.25rem" }}>
              Lộ trình đề xuất
            </h2>

            {/* Stats row */}
            <div style={{ display:"grid", gridTemplateColumns:"1fr 1fr", gap:10, marginBottom:"1.25rem" }}>
              <div style={{ background:"#eff6ff", borderRadius:8, padding:"10px 14px" }}>
                <div style={{ fontSize:11, color:"#6b7280" }}>Khoảng cách ước tính</div>
                <div style={{ fontSize:18, fontWeight:700, color:"#2563eb" }}>
                  {fmtNum(result.total_km)} km
                </div>
              </div>
              <div style={{ background:"#f0fdf4", borderRadius:8, padding:"10px 14px" }}>
                <div style={{ fontSize:11, color:"#6b7280" }}>Phí vận chuyển ước tính</div>
                <div style={{ fontSize:18, fontWeight:700, color:"#16a34a" }}>
                  {fmt(result.estimated_cod)}
                </div>
              </div>
            </div>

            {result.fewest_hops && (
              <p style={{fontSize:13, lineHeight:1.6, color:"#475569", marginBottom:18}}>
                Tuyến ít chặng nhất có {result.fewest_hops.path.length - 1} chặng,
                dài {fmtNum(result.fewest_hops.total_km)} km. {result.saved_km > 0
                  ? "Tuyến đề xuất ngắn hơn " + fmtNum(result.saved_km) + " km."
                  : "Hai phương án dài bằng nhau."}
              </p>
            )}

            {/* Timeline path */}
            <div style={{ display:"flex", flexDirection:"column", gap:0 }}>
              {result.path_names.map((name, i) => (
                <div key={i} style={{ display:"flex", gap:14, alignItems:"flex-start" }}>
                  <div style={{ display:"flex", flexDirection:"column", alignItems:"center" }}>
                    <div style={{
                      width:32, height:32, borderRadius:"50%",
                      background: i === 0 ? "#4f9cf9"
                        : i === result.path_names.length - 1 ? "#22c55e" : "#e5e7eb",
                      display:"flex", alignItems:"center", justifyContent:"center",
                      flexShrink:0, color:"#fff", fontWeight:700, fontSize:13,
                    }}>
                      {i === 0 ? "A" : i === result.path_names.length - 1 ? "B" : i}
                    </div>
                    {i < result.path_names.length - 1 && (
                      <div style={{ width:2, height:32, background:"#e5e7eb" }} />
                    )}
                  </div>
                  <div style={{ paddingTop:6, paddingBottom: i < result.path_names.length - 1 ? 0 : 0 }}>
                    <div style={{ fontSize:14, fontWeight:600, color:"#1a1f2e" }}>{name}</div>
                    <div style={{ fontSize:12, color:"#8892a4" }}>{result.path[i]}</div>
                    {result.segments?.[i] && (
                      <div style={{fontSize:13, color:"#475569", marginTop:6}}>
                        {fmtNum(result.segments[i].km)} km đến kho tiếp theo
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Available vehicles */}
          <div style={{ background:"#fff", borderRadius:12, padding:"1.5rem",
            boxShadow:"0 1px 4px rgba(0,0,0,0.07)" }}>
            <h2 style={{ fontSize:15, fontWeight:600, color:"#1a1f2e", marginBottom:"1.25rem" }}>
              Xe đang hoạt động
              <span style={{ fontSize:13, color:"#8892a4", fontWeight:400, marginLeft:8 }}>
                (tải trọng ≥ {weight} kg)
              </span>
            </h2>

            {result.available_vehicles.length === 0 ? (
              <div style={{ textAlign:"center", color:"#8892a4", padding:"2rem" }}>
                Không có phương tiện phù hợp
              </div>
            ) : (
              <div style={{ display:"flex", flexDirection:"column", gap:10 }}>
                {result.available_vehicles.map(v => (
                  <div key={v.bien_so} style={{
                    display:"flex", alignItems:"center", gap:12,
                    padding:"10px 14px", borderRadius:8, border:"1px solid #e5e7eb",
                  }}>
                    <div style={{
                      width:36, height:36, borderRadius:8, background:"#eff6ff",
                      display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0,
                    }}>
                      <Truck size={18} color="#4f9cf9" />
                    </div>
                    <div style={{ flex:1 }}>
                      <div style={{ fontWeight:600, fontSize:14, color:"#1a1f2e" }}>{v.bien_so}</div>
                      <div style={{ fontSize:12, color:"#8892a4" }}>{v.loai_pt}</div>
                    </div>
                    <div style={{ textAlign:"right" }}>
                      <div style={{ fontSize:12, color:"#6b7280" }}>Tải trọng</div>
                      <div style={{ fontWeight:600, color:"#22c55e", fontSize:14 }}>
                        {fmtNum(v.trong_tai)} kg
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
