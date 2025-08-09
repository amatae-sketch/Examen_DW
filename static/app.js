const API = "/api/retos";
const form = document.getElementById("form-reto");
const lista = document.getElementById("lista");
const vacio = document.getElementById("vacio");
const fCat = document.getElementById("f-cat");
const fDif = document.getElementById("f-dif");
const btnFiltrar = document.getElementById("btn-filtrar");
const btnLimpiar = document.getElementById("btn-limpiar");

async function fetchRetos(params={}) {
  const qs = new URLSearchParams(params).toString();
  const res = await fetch(`${API}${qs ? `?${qs}` : ""}`);
  return res.json();
}

function badgeEstado(estado){
  const map = { "completado":"ok", "en proceso":"warn", "pendiente":"bad" };
  const cls = map[estado] || "";
  return `<span class="badge ${cls}">${estado}</span>`;
}

function badgeDif(d){ return `<span class="badge">${d}</span>` }
function badgeCat(c){ return `<span class="badge">${c}</span>` }

function render(retos){
  lista.innerHTML = "";
  vacio.style.display = retos.length ? "none":"block";

  // llenar select de categorías dinámicamente
  const cats = [...new Set(retos.map(r=>r.categoria))].sort();
  fCat.innerHTML = `<option value="">Todas las categorías</option>` + cats.map(c=>`<option>${c}</option>`).join("");

  retos.forEach(r=>{
    const el = document.createElement("div");
    el.className = "item";
    el.innerHTML = `
      <div style="display:flex;justify-content:space-between;gap:10px;align-items:center;">
        <strong>${r.titulo}</strong>
        <div class="badges">${badgeCat(r.categoria)}${badgeDif(r.dificultad)}${badgeEstado(r.estado)}</div>
      </div>
      <div class="muted">${r.descripcion}</div>
      <div class="actions">
        <button data-action="estado" data-id="${r.id}" data-to="pendiente">A Pendiente</button>
        <button data-action="estado" data-id="${r.id}" data-to="en proceso">A En proceso</button>
        <button data-action="estado" data-id="${r.id}" data-to="completado">A Completado</button>
        <button data-action="delete" data-id="${r.id}" class="ghost">Eliminar</button>
      </div>`;
    lista.appendChild(el);
  });
}

async function cargar(params){
  const datos = await fetchRetos(params);
  render(datos);
}

form.addEventListener("submit", async (e)=>{
  e.preventDefault();
  const fd = new FormData(form);
  const payload = Object.fromEntries(fd.entries());
  const res = await fetch(API, {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify(payload)
  });
  if(!res.ok){
    const err = await res.json().catch(()=>({error:"Error"}));
    alert(err.error || "Error");
    return;
  }
  form.reset();
  await cargar();
});

lista.addEventListener("click", async (e)=>{
  const btn = e.target.closest("button");
  if(!btn) return;
  const id = btn.dataset.id;
  if(btn.dataset.action === "delete"){
    if(!confirm("¿Eliminar este reto?")) return;
    const res = await fetch(`${API}/${id}`, {method:"DELETE"});
    if(res.ok) cargar();
  }
  if(btn.dataset.action === "estado"){
    const to = btn.dataset.to;
    const res = await fetch(`${API}/${id}`, {
      method:"PATCH",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({estado: to})
    });
    if(res.ok) cargar();
  }
});

btnFiltrar.addEventListener("click", ()=>{
  const params = {};
  if(fCat.value) params.categoria = fCat.value;
  if(fDif.value) params.dificultad = fDif.value;
  cargar(params);
});

btnLimpiar.addEventListener("click", ()=>{
  fCat.value = ""; fDif.value = "";
  cargar();
});

cargar();
