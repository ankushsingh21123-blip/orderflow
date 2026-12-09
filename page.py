PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OrderFlow</title>
<script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
<style>
body{font-family:system-ui,sans-serif;max-width:820px;margin:22px auto;padding:0 14px;background:#f4f6f9;color:#1a2230}
h1{margin:0 0 2px;font-size:22px}small{color:#5b6b80}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001}
input,select{padding:7px;border:1px solid #cfd8e3;border-radius:7px;box-sizing:border-box;font:inherit;margin:3px 0}
.row{display:flex;gap:6px;flex-wrap:wrap}.row>*{flex:1;min-width:90px}
button{padding:8px 12px;border:0;border-radius:7px;background:#3b5bdb;color:#fff;cursor:pointer}
button.alt{background:#e2e8f0;color:#1a2230}table{width:100%;border-collapse:collapse;font-size:14px}
td,th{padding:5px 6px;border-bottom:1px solid #eef2f6;text-align:left}th{color:#5b6b80;font-weight:500}
.kpis{display:flex;gap:10px;flex-wrap:wrap}.kpi{background:#f2f5f9;border-radius:9px;padding:9px 12px;min-width:110px}
.kpi b{display:block;font-size:18px}.kpi span{color:#5b6b80;font-size:12px}.err{color:#b3261e;min-height:1.2em}
</style></head><body>
<div id="root"></div>
<script type="text/babel">
const {useEffect, useState} = React;
const api = async (u, m, b) => {
  const r = await fetch(u, {method: m || 'GET', headers: {'Content-Type': 'application/json'}, body: b ? JSON.stringify(b) : undefined});
  const j = await r.json();
  if (!r.ok) throw new Error(j.error);
  return j;
};
function App(){
  const [orders, setOrders] = useState([]);
  const [summary, setSummary] = useState({counts:{}, orders:0, revenue:0});
  const [err, setErr] = useState('');
  const [form, setForm] = useState({customer:'', item:'', qty:1, unit_price:0});
  const load = async () => {
    try { setOrders((await api('/api/orders')).orders); setSummary(await api('/api/summary')); } catch(e){ setErr(e.message); }
  };
  useEffect(() => { load(); }, []);
  const set = k => e => setForm({...form, [k]: e.target.value});
  const create = async () => {
    setErr('');
    try { await api('/api/orders','POST',{customer:form.customer,item:form.item,qty:+form.qty,unit_price:+form.unit_price});
          setForm({customer:'',item:'',qty:1,unit_price:0}); load(); } catch(e){ setErr(e.message); }
  };
  const advance = async (o) => {
    setErr('');
    try { await api('/api/orders/'+o.id+'/status','POST',{status:o.next_status}); load(); } catch(e){ setErr(e.message); }
  };
  return (
    <div>
      <h1>OrderFlow</h1>
      <small>Order management module for an ERP-style app. React front end, Flask REST API, synthetic demo, AI-assisted project.</small>
      <div className="card">
        <div className="kpis">
          {['new','packed','shipped'].map(s => <div className="kpi" key={s}><b>{summary.counts[s]||0}</b><span>{s}</span></div>)}
          <div className="kpi"><b>{summary.orders}</b><span>orders</span></div>
          <div className="kpi"><b>Rs {summary.revenue}</b><span>value</span></div>
        </div>
      </div>
      <div className="card">
        <b>New order</b>
        <div className="row">
          <input placeholder="Customer" value={form.customer} onChange={set('customer')}/>
          <input placeholder="Item" value={form.item} onChange={set('item')}/>
          <input type="number" min="1" placeholder="Qty" value={form.qty} onChange={set('qty')}/>
          <input type="number" min="0" step="0.5" placeholder="Unit price" value={form.unit_price} onChange={set('unit_price')}/>
        </div>
        <button onClick={create}>Create order</button>
        <div className="err">{err}</div>
      </div>
      <div className="card">
        <b>Orders</b>
        <table><thead><tr><th>#</th><th>Customer</th><th>Item</th><th>Qty</th><th>Total</th><th>Status</th><th></th></tr></thead>
        <tbody>
          {orders.map(o => (
            <tr key={o.id}>
              <td>{o.id}</td><td>{o.customer}</td><td>{o.item}</td><td>{o.qty}</td><td>{o.total}</td><td>{o.status}</td>
              <td>{o.next_status ? <button className="alt" onClick={() => advance(o)}>mark {o.next_status}</button> : '-'}</td>
            </tr>
          ))}
        </tbody></table>
      </div>
    </div>
  );
}
ReactDOM.createRoot(document.getElementById('root')).render(<App/>);
</script></body></html>"""
