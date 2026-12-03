import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Activity, AlertCircle, AlertTriangle, ArrowDownRight, ArrowRight,
  ArrowUpRight, BarChart3, Bell, BookOpen, Bot, BriefcaseBusiness,
  Check, CheckCircle2, ChevronDown, ChevronRight, ClipboardCheck,
  Clock3, Command, Download, Eye, FileCheck2, FileText, Filter,
  FolderOpen, Gauge, HeartPulse, HelpCircle, Home, LayoutDashboard,
  LockKeyhole, LogOut, Menu, MessageSquareText, MoreHorizontal,
  PanelLeftClose, PanelLeftOpen, Plus, RefreshCw, Search, Settings,
  Shield, ShieldAlert, ShieldCheck, Sparkles, TrendingUp, Upload,
  UserRound, Users, Wallet, X, Zap, Car, BrainCircuit, ScrollText
} from "lucide-react";
import {
  Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, Legend,
  Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis
} from "recharts";
import { apiFetch } from "./lib/api";
import HumanReviewPanel from "./HumanReviewPanel";
import { supabase } from "./lib/supabase";
import "./App.css";
import DiscoverClaimPilot from "./DiscoverClaimPilot";

const NAV = [
  { title: "EXPLORE", items: [
    { id: "discover", label: "Discover ClaimPilot", icon: Sparkles },
  ]},
  { title: "WORKSPACE", items: [
    { id: "overview", label: "Overview", icon: LayoutDashboard },
    { id: "claims", label: "Claims", icon: ClipboardCheck },
    { id: "documents", label: "Documents", icon: FolderOpen },
  ]},
  { title: "INTELLIGENCE", items: [
    { id: "risk", label: "Risk intelligence", icon: Gauge },
    { id: "ai", label: "AI review", icon: BrainCircuit },
    { id: "agent", label: "AI Agent", icon: Bot },
    { id: "analytics", label: "Analytics", icon: BarChart3 },
  ]},
  { title: "GOVERNANCE", items: [
    { id: "review", label: "Review center", icon: Users },
    { id: "audit", label: "Audit & compliance", icon: ScrollText },
    { id: "resources", label: "Insurance resources", icon: BookOpen },
    { id: "settings", label: "Settings", icon: Settings },
  ]}
];

const NAV_LABELS = Object.fromEntries(NAV.flatMap(g => g.items.map(i => [i.id, i.label])));
const COLORS = ["#345c48", "#b79b60", "#8b9d8c", "#c47d68", "#718ba0"];
const money = value => new Intl.NumberFormat("en-IN", {
  style: "currency", currency: "INR", minimumFractionDigits: 2, maximumFractionDigits: 2
}).format(Number(value || 0));
const compactMoney = value => {
  const n = Number(value || 0);
  if (n >= 10000000) return `â‚¹${(n / 10000000).toFixed(1)}Cr`;
  if (n >= 100000) return `â‚¹${(n / 100000).toFixed(1)}L`;
  if (n >= 1000) return `â‚¹${(n / 1000).toFixed(0)}K`;
  return money(n);
};
const pretty = value => String(value || "unassessed")
  .replaceAll("_", " ").replace(/\b\w/g, c => c.toUpperCase());
const dateLabel = value => {
  if (!value) return "â€”";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? String(value) : d.toLocaleDateString("en-IN", {
    day: "2-digit", month: "short", year: "numeric"
  });
};
const initials = value => String(value || "User").split(/[\s@._-]+/)
  .filter(Boolean).slice(0, 2).map(x => x[0]?.toUpperCase()).join("");
const riskColor = risk => ({
  low: "green", medium: "gold", high: "orange", critical: "red"
}[String(risk || "").toLowerCase()] || "neutral");
const statusColor = status => {
  const s = String(status || "").toLowerCase();
  if (["approved", "completed", "processed", "closed"].includes(s)) return "green";
  if (["flagged", "rejected", "critical", "escalated"].includes(s)) return "red";
  if (["pending_review", "under_review", "processing", "submitted"].includes(s)) return "gold";
  return "neutral";
};
const normalizeClaim = c => ({
  ...c,
  id: c.id,
  claimNumber: c.claim_number || c.claimNumber || `Claim #${c.id}`,
  name: c.claimant_name || c.name || "Unknown claimant",
  type: c.insurance_type || c.type || "unknown",
  amount: Number(c.claimed_amount || c.amount || 0),
  risk: String(c.risk_level || c.risk || "unassessed").toLowerCase(),
  riskScore: Number(c.risk_score \u00A9 c.riskScore \u00A9 0),
  status: c.status || "submitted",
  date: c.created_at || c.incident_date || c.date,
  policyNumber: c.policy_number || "â€”"
});

function Status({ children, tone }) {
  return <span className={`status status-${tone || statusColor(children)}`}>
    <i />{pretty(children)}
  </span>;
}

function Button({ children, kind = "secondary", icon: Icon, onClick, disabled, type = "button" }) {
  return <button type={type} className={`btn btn-${kind}`} onClick={onClick} disabled={disabled}>
    {Icon && <Icon size={15} />}{children}
  </button>;
}

function SectionHeading({ eyebrow, title, description, action }) {
  return <div className="section-heading reveal">
    <div><span className="eyebrow">{eyebrow}</span><h1>{title}</h1>
      {description && <p>{description}</p>}</div>
    {action}
  </div>;
}

function Metric({ icon: Icon, label, value, note, accent = "forest" }) {
  return <article className="metric-card reveal">
    <div className={`metric-icon ${accent}`}><Icon size={18} /></div>
    <div className="metric-label">{label}</div>
    <div className="metric-value">{value}</div>
    <div className="metric-note">{note}</div>
    <span className="metric-watermark"><Icon size={66} /></span>
  </article>;
}

function Empty({ icon: Icon = FileText, title, text, action }) {
  return <div className="empty-state">
    <div className="empty-symbol"><Icon size={24} /></div>
    <h3>{title}</h3><p>{text}</p>{action}
  </div>;
}

function ClaimTable({ claims, onOpen, compact = false }) {
  if (!claims.length) return <Empty title="No claims to display"
    text="Claims created in your workspace will appear here." icon={ClipboardCheck} />;
  return <div className="table-wrap"><table className="claims-table">
    <thead><tr>
      <th>CLAIM REFERENCE</th><th>CLAIMANT</th><th>TYPE</th>
      <th>CLAIM AMOUNT</th><th>RISK</th><th>STATUS</th><th></th>
    </tr></thead>
    <tbody>{(compact ? claims.slice(0, 6) : claims).map(c => <tr key={c.id}>
      <td><button className="claim-ref" onClick={() => onOpen(c)}>{c.claimNumber}</button>
        <small>{dateLabel(c.date)}</small></td>
      <td className="claimant-cell">{c.name}</td>
      <td><span className="type-chip">{c.type === "motor" ? <Car size={13}/> : <HeartPulse size={13}/>}
        {pretty(c.type)}</span></td>
      <td className="money-cell">{money(c.amount)}</td>
      <td><Status tone={riskColor(c.risk)}>{c.risk}</Status></td>
      <td><Status>{c.status}</Status></td>
      <td><button className="icon-action" aria-label="Open claim" onClick={() => onOpen(c)}><ChevronRight size={17}/></button></td>
    </tr>)}</tbody>
  </table></div>;
}

function AuthScreen({ onDiscover }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault(); setBusy(true); setError(""); setMessage("");
    try {
      if (mode === "login") {
        const { error: authError } = await supabase.auth.signInWithPassword({ email, password });
        if (authError) throw authError;
      } else {
        const { data, error: authError } = await supabase.auth.signUp({ email, password });
        if (authError) throw authError;
        if (!data.session) setMessage("Check your email to confirm your account, then return here to sign in.");
        else setMessage("Account created. Opening your workspaceâ€¦");
      }
    } catch (err) { setError(err.message || "Authentication failed."); }
    finally { setBusy(false); }
  }

  return <main className="auth-screen">
    <section className="auth-hero">
      <div className="auth-hero-shade" />
      <div className="auth-brand"><span className="brand-mark"><ShieldCheck size={23}/></span>
        <span>ClaimPilot<small>INTELLIGENCE WORKSPACE</small></span></div>
      <div className="auth-hero-copy">
        <span className="eyebrow light">CLARITY IN EVERY CLAIM</span>
        <h1>Better insight.<br/><em>Fairer outcomes.</em></h1>
        <p>Bringing evidence, explainable intelligence and human judgement together to make every claim review more informed.</p>
        <div className="hero-rule"><span/><span/><span/></div>
        <small>EXPLAINABLE INTELLIGENCE Â· HUMAN-LED DECISIONS</small>
      </div>
      <div className="auth-hero-bottom"><span>01 â€” TRUST THROUGH TRANSPARENCY</span><span>CLAIMPILOT / INDIA</span></div>
    </section>
    <section className="auth-form-side">
      <div className="auth-form-box" id="auth-form">
        <button type="button" onClick={onDiscover} style={{border:0,background:"transparent",padding:0,marginBottom:24,color:"#456b50",cursor:"pointer",fontWeight:600}}>Ã¢â€ Â Back to Discover</button>
        <span className="eyebrow">YOUR WORKSPACE AWAITS</span>
        <h2>{mode === "login" ? "Welcome back." : "Create your account."}</h2>
        <p className="auth-description">{mode === "login" ? "Sign in to continue your investigations." : "Set up your ClaimPilot workspace access."}</p>
        <form onSubmit={submit} className="auth-form">
          <label>Email address<input type="email" required autoComplete="email" placeholder="you@company.com" value={email} onChange={e => setEmail(e.target.value)}/></label>
          <label>Password<input type="password" required minLength={6} autoComplete={mode === "login" ? "current-password" : "new-password"} placeholder="Enter your password" value={password} onChange={e => setPassword(e.target.value)}/></label>
          {error && <div className="form-message error"><AlertCircle size={15}/>{error}</div>}
          {message && <div className="form-message success"><CheckCircle2 size={15}/>{message}</div>}
          <button className="btn btn-primary auth-submit" disabled={busy}>{busy ? "Please waitâ€¦" : mode === "login" ? "Sign in to ClaimPilot" : "Create account"}<ArrowRight size={16}/></button>
        </form>
        <div className="auth-switch">{mode === "login" ? "New to ClaimPilot?" : "Already have an account?"}
          <button onClick={() => {setMode(mode === "login" ? "signup" : "login");setError("");setMessage("");}}>
            {mode === "login" ? "Create an account" : "Sign in"}
          </button></div>
        <div className="auth-assurance"><ShieldCheck size={16}/><span>Secure access Â· Your workspace data remains protected</span></div>
      </div>
      <footer className="auth-footer">Â© 2026 ClaimPilot <span>EXPLAINABLE INTELLIGENCE</span></footer>
    </section>
  </main>;
}

async function fetchAllPages(path, collectionKey) {
  const pageSize = 200;
  let offset = 0;
  let total = null;
  const records = [];

  while (total === null || offset < total) {
    const separator = path.includes("?") ? "&" : "?";
    const response = await apiFetch(
      `${path}${separator}limit=${pageSize}&offset=${offset}`
    );

    const page = Array.isArray(response)
      ? response
      : (response?.[collectionKey] || response?.items || []);

    if (!Array.isArray(page)) {
      throw new Error(`Unexpected paginated response from ${path}`);
    }

    records.push(...page);

    if (Array.isArray(response)) {
      if (page.length < pageSize) break;
      offset += page.length;
      continue;
    }

    total = Number.isFinite(Number(response?.total))
      ? Number(response.total)
      : records.length;

    if (!page.length || records.length >= total) break;
    offset += page.length;
  }

  return records;
}

function App() {
  const [session, setSession] = useState(null);
  const [authReady, setAuthReady] = useState(false);
  const [showLogin, setShowLogin] = useState(false);
  const [active, setActive] = useState("discover");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [claims, setClaims] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [reviewQueue, setReviewQueue] = useState([]);
  const [, setMetrics] = useState({});
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [typeFilter, setTypeFilter] = useState("all");
  const [selected, setSelected] = useState(null);
  const [modal, setModal] = useState("");
  const [notice, setNotice] = useState(null);
  const [busyAction, setBusyAction] = useState("");
  const [uploadClaimId, setUploadClaimId] = useState("");
  const [uploadFile, setUploadFile] = useState(null);
  const [claimForm, setClaimForm] = useState({
    claimant_name: "", insurance_type: "motor", policy_number: "",
    incident_date: "", claimed_amount: "", description: ""
  });
  const [lastUpdated, setLastUpdated] = useState(null);
  const [activity, setActivity] = useState([]);

  const user = session?.user;
  const displayName = user?.user_metadata?.full_name || user?.user_metadata?.name || user?.email?.split("@")[0] || "Investigator";

  const noticeTimer = useRef(null);

  const notify = useCallback((message, type = "success") => {
    setNotice({ message, type });

    if (noticeTimer.current) {
      window.clearTimeout(noticeTimer.current);
    }

    noticeTimer.current = window.setTimeout(() => {
      setNotice(null);
      noticeTimer.current = null;
    }, 3800);
  }, []);

  useEffect(() => {
    return () => {
      if (noticeTimer.current) {
        window.clearTimeout(noticeTimer.current);
      }
    };
  }, []);

  const record = useCallback((label, detail) => {
    setActivity(old => [{ id: `${Date.now()}-${Math.random()}`, label, detail, at: new Date().toISOString() }, ...old].slice(0, 30));
  }, []);

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session);
      setAuthReady(true);
    }).catch(() => setAuthReady(true));
    const { data } = supabase.auth.onAuthStateChange((_event, next) => setSession(next));
    return () => data.subscription.unsubscribe();
  }, []);

  const loadData = useCallback(async (quiet = false) => {
    if (!session) { setClaims([]); setDocuments([]); setLoading(false); return; }
    if (quiet) setRefreshing(true); else setLoading(true);
    try {
      const [allClaims, allDocuments, queueResult, dashboardResult] = await Promise.all([
        fetchAllPages("/api/claims/", "claims"),
        fetchAllPages("/api/documents/", "documents"),
        fetchAllPages("/api/reviews/queue", "items"),
        apiFetch("/api/dashboard").catch(() => null)
      ]);

      setClaims(allClaims.map(normalizeClaim));
      setDocuments(allDocuments);
      setReviewQueue(Array.isArray(queueResult) ? queueResult : []);

      if (dashboardResult) {
        setMetrics(dashboardResult);
      } else {
        setMetrics({});
      }
      setLastUpdated(new Date());
    } catch (err) {
      notify(err.message || "Could not load workspace data.", "error");
    } finally {
      setLoading(false); setRefreshing(false);
    }
  }, [session, notify]);

  // oxlint-disable-next-line react/set-state-in-effect -- Loads authenticated workspace data.
  useEffect(() => { if (authReady && session) loadData(); }, [authReady, session, loadData]);
  useEffect(() => {
    if (!session) return;
    const timer = window.setInterval(() => loadData(true), 30000);
    return () => window.clearInterval(timer);
  }, [session, loadData]);

  const totals = useMemo(() => {
    const total = claims.length;
    const pending = claims.filter(c => ["submitted", "pending_review", "under_review", "processing"].includes(String(c.status).toLowerCase())).length;
    const flagged = claims.filter(c => ["high", "critical"].includes(c.risk)).length;
    const reviewed = claims.filter(c => ["completed", "approved", "processed", "closed"].includes(String(c.status).toLowerCase())).length;
    const exposure = claims.reduce((sum, c) => sum + c.amount, 0);
    return { total, pending, flagged, reviewed, exposure };
  }, [claims]);

  const riskData = useMemo(() => ["low", "medium", "high", "critical", "unassessed"]
    .map(name => ({ name: pretty(name), value: claims.filter(c => c.risk === name).length }))
    .filter(x => x.value > 0), [claims]);

  const typeData = useMemo(() => [
    { name: "Motor", claims: claims.filter(c => c.type === "motor").length, amount: claims.filter(c => c.type === "motor").reduce((s,c) => s+c.amount,0) },
    { name: "Health", claims: claims.filter(c => c.type === "health").length, amount: claims.filter(c => c.type === "health").reduce((s,c) => s+c.amount,0) }
  ], [claims]);

  const trendData = useMemo(() => {
    const map = new Map();
    claims.forEach(c => {
      const d = new Date(c.date || "");
      if (Number.isNaN(d.getTime())) return;
      const key = `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}`;
      const label = d.toLocaleDateString("en-IN", { month: "short", year: "2-digit" });
      if (!map.has(key)) map.set(key, { key, month: label, claims: 0, amount: 0 });
      const row = map.get(key); row.claims++; row.amount += c.amount;
    });
    return [...map.values()].sort((a,b) => a.key.localeCompare(b.key)).slice(-8);
  }, [claims]);

  const filteredClaims = useMemo(() => claims.filter(c => {
    const q = search.toLowerCase();
    const matchesSearch = !q || [c.claimNumber,c.name,c.type,c.status,c.policyNumber].join(" ").toLowerCase().includes(q);
    return matchesSearch && (statusFilter === "all" || c.status === statusFilter) && (typeFilter === "all" || c.type === typeFilter);
  }), [claims, search, statusFilter, typeFilter]);

  async function openClaim(claim) {
    setSelected({ ...claim, detailLoading: true });
    try {
      const detail = await apiFetch(`/api/claims/${claim.id}`);
      const full = { ...claim, ...detail, ...normalizeClaim({ ...claim, ...detail }) };
      setSelected(full);
    } catch (err) {
      setSelected(claim);
      notify(err.message || "Could not open claim details.", "error");
    }
  }

  async function createClaim(e) {
    e.preventDefault(); setBusyAction("create");
    try {
      const payload = {
        ...claimForm,
        claimed_amount: Number(claimForm.claimed_amount)
      };
      if (!payload.incident_date) delete payload.incident_date;
      if (!payload.policy_number) delete payload.policy_number;
      if (!payload.description) delete payload.description;
      const result = await apiFetch("/api/claims/", { method: "POST", body: JSON.stringify(payload) });
      setModal(""); setClaimForm({ claimant_name:"",insurance_type:"motor",policy_number:"",incident_date:"",claimed_amount:"",description:"" });
      record("Claim created", result.claim_number || "New claim registered");
      notify("Claim successfully created.");
      await loadData(true);
    } catch (err) { notify(err.message || "Claim creation failed.", "error"); }
    finally { setBusyAction(""); }
  }

  async function analyzeClaim() {
    if (!selected) return;
    setBusyAction("analyze");
    try {
      const result = await apiFetch(`/api/claims/${selected.id}/analyze`, { method: "POST" });
      setSelected(old => ({ ...old, analysis: result, risk_score: result.risk_score \u00A9 old.risk_score, risk_level: result.risk_level \u00A9 old.risk_level }));
      record("Rule assessment completed", selected.claimNumber);
      notify("Deterministic assessment completed.");
      await loadData(true);
    } catch (err) { notify(err.message || "Assessment failed.", "error"); }
    finally { setBusyAction(""); }
  }

  async function runReview() {
    if (!selected) return;
    setBusyAction("review");
    try {
      const result = await apiFetch(`/api/ai/claims/${selected.id}/review`, { method: "POST" });
      setSelected(old => ({ ...old, aiReview: result }));
      record("AI review generated", selected.claimNumber);
      notify("Investigator review generated.");
    } catch (err) { notify(err.message || "AI review unavailable.", "error"); }
    finally { setBusyAction(""); }
  }

  async function runSimilarity() {
    if (!selected) return;
    setBusyAction("similarity");
    try {
      const result = await apiFetch(`/api/semantic/claims/${selected.id}/similarity?top_k=5`);
      setSelected(old => ({ ...old, semantic: result }));
      record("Similar-claim search completed", selected.claimNumber);
      notify("Similar-claim context retrieved.");
    } catch (err) { notify(err.message || "Similarity search failed.", "error"); }
    finally { setBusyAction(""); }
  }

  async function runAgent() {
    if (!selected) return;
    if (selected.type !== "motor") { notify("Agent investigation is currently available for motor claims only.", "error"); return; }
    setBusyAction("agent");
    try {
      const result = await apiFetch(`/api/agentic/claims/${selected.id}/investigate`, { method: "POST" });
      setSelected(old => ({ ...old, agent: result }));
      record("Agent investigation completed", selected.claimNumber);
      notify("Investigation context generated.");
    } catch (err) { notify(err.message || "Agent investigation failed.", "error"); }
    finally { setBusyAction(""); }
  }

  async function uploadDocument(e) {
    e.preventDefault();
    if (!uploadFile || !uploadClaimId) { notify("Choose a claim and a document first.", "error"); return; }
    setBusyAction("upload");
    try {
      const form = new FormData();
      form.append("file", uploadFile);
      form.append("claim_id", String(uploadClaimId));
      const result = await apiFetch("/api/documents/upload", { method: "POST", body: form });
      setDocuments(old => [result, ...old]);
      record("Document uploaded", uploadFile.name);
      setUploadFile(null);
      notify("Document uploaded successfully.");
      e.target.reset();
    } catch (err) { notify(err.message || "Document upload failed.", "error"); }
    finally { setBusyAction(""); }
  }

  async function logout() {
    await supabase.auth.signOut();
    setSelected(null); setClaims([]); setDocuments([]); setActive("discover"); setShowLogin(false);
  }

  function go(id) {
    setActive(id); setSidebarOpen(false); setSelected(null);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  useEffect(() => {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });
    document.querySelectorAll(".reveal:not(.is-visible)").forEach(el => observer.observe(el));
    return () => observer.disconnect();
  }, [active, claims, loading]);

  if (!authReady) return <div className="boot-screen"><div className="boot-mark"><ShieldCheck size={28}/></div><span>Preparing your workspace</span></div>;
  if (!session) return showLogin
    ? <AuthScreen onDiscover={() => setShowLogin(false)} />
    : <DiscoverClaimPilot publicView onNavigate={() => setShowLogin(true)} />;

  const currentDocs = selected ? documents.filter(d => String(d.claim_id) === String(selected.id)) : documents;

  return <div className={`app-shell ${collapsed ? "is-collapsed" : ""}`}>
    {sidebarOpen && <button className="mobile-scrim" onClick={() => setSidebarOpen(false)} aria-label="Close menu"/>}
    <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
      <div className="sidebar-brand">
        <span className="brand-mark"><ShieldCheck size={22}/></span>
        {!collapsed && <span>ClaimPilot<small>INTELLIGENCE WORKSPACE</small></span>}
        <button className="sidebar-collapse" onClick={() => setCollapsed(!collapsed)} title="Collapse navigation">
          {collapsed ? <PanelLeftOpen size={17}/> : <PanelLeftClose size={17}/>}
        </button>
        <button className="sidebar-mobile-close" onClick={() => setSidebarOpen(false)}><X size={18}/></button>
      </div>

      <nav className="sidebar-nav" aria-label="Primary navigation">
        {NAV.map(group => <div className="nav-group" key={group.title}>
          {!collapsed && <div className="nav-group-title">{group.title}</div>}
          {group.items.map(item => {
            const Icon = item.icon;
            return <button key={item.id} title={collapsed ? item.label : ""} onClick={() => go(item.id)}
              className={`nav-link ${active === item.id ? "active" : ""}`}>
              <Icon size={18}/>{!collapsed && <span>{item.label}</span>}
              {active === item.id && <i/>}
            </button>;
          })}
        </div>)}
      </nav>
      <div className="sidebar-bottom">
        <div className="sidebar-human-note"><ShieldCheck size={16}/>{!collapsed && <span>Human-led decisions<br/><small>Intelligence supports review</small></span>}</div>
        <div className="sidebar-profile">
          <span className="avatar">{initials(displayName)}</span>
          {!collapsed && <div className="profile-copy"><strong>{displayName}</strong><small>{user?.email}</small></div>}
          <button title="Sign out" onClick={logout}><LogOut size={16}/></button>
        </div>
      </div>
    </aside>

    <main className="main-area">
      <header className="topbar">
        <div className="topbar-left">
          <button className="hamburger" onClick={() => setSidebarOpen(true)} aria-label="Open navigation"><Menu size={21}/></button>
          <div className="breadcrumb"><span>ClaimPilot</span><ChevronRight size={14}/><strong>{NAV_LABELS[active]}</strong></div>
        </div>
        <div className="topbar-right">
          <span className="last-updated">{lastUpdated ? `Updated ${lastUpdated.toLocaleTimeString("en-IN",{hour:"2-digit",minute:"2-digit"})}` : "Workspace"}</span>
          <button className="top-icon" onClick={() => loadData(true)} title="Refresh data"><RefreshCw size={16} className={refreshing ? "spin" : ""}/></button>
          <span className="top-avatar">{initials(displayName)}</span>
        </div>
      </header>

      <div className="page-content">
        {active === "discover" && <DiscoverClaimPilot onNavigate={go} />}
        {active === "overview" && <>
          <SectionHeading eyebrow="YOUR CLAIMS AT A GLANCE" title="A clearer view of every claim."
            description="An evidence-led workspace for understanding claims, identifying risk signals and supporting fair review."
            action={<Button kind="primary" icon={Plus} onClick={() => setModal("new-claim")}>New claim</Button>}/>
          <div className="metric-grid">
            <Metric icon={ClipboardCheck} label="Total claims" value={totals.total.toLocaleString("en-IN")} note="Claims in this workspace"/>
            <Metric icon={Clock3} label="Awaiting review" value={totals.pending.toLocaleString("en-IN")} note="Based on current claim statuses" accent="gold"/>
            <Metric icon={ShieldAlert} label="Elevated risk signals" value={totals.flagged.toLocaleString("en-IN")} note="High and critical rule classifications" accent="rose"/>
            <Metric icon={Wallet} label="Total claimed exposure" value={compactMoney(totals.exposure)} note="Sum of submitted claim amounts" accent="blue"/>
          </div>
          <div className="overview-grid">
            <section className="panel chart-panel reveal">
              <div className="panel-head"><div><span className="eyebrow">CLAIM ACTIVITY</span><h2>Claims over time</h2><p>Grouped by recorded claim date</p></div><span className="panel-mark"><TrendingUp size={18}/></span></div>
              {trendData.length ? <div className="chart-area"><ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trendData} margin={{top:12,right:10,left:-18,bottom:0}}>
                  <defs><linearGradient id="claimFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#52775d" stopOpacity={0.25}/><stop offset="95%" stopColor="#52775d" stopOpacity={0.01}/></linearGradient></defs>
                  <CartesianGrid stroke="#e9ede5" vertical={false} strokeDasharray="3 5"/>
                  <XAxis dataKey="month" tickLine={false} axisLine={false} tick={{fill:"#8b9589",fontSize:10}}/>
                  <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{fill:"#8b9589",fontSize:10}}/>
                  <Tooltip contentStyle={{border:"1px solid #e7ebe3",borderRadius:8,fontSize:11}}/>
                  <Area type="monotone" dataKey="claims" name="Claims" stroke="#456b50" strokeWidth={2.5} fill="url(#claimFill)" activeDot={{r:5}}/>
                </AreaChart>
              </ResponsiveContainer></div> : <Empty icon={TrendingUp} title="Claim trend will appear here" text="Once claims have recorded dates, this chart will show the actual monthly volume."/>}
            </section>
            <section className="panel risk-panel reveal">
              <div className="panel-head"><div><span className="eyebrow">RISK DISTRIBUTION</span><h2>Risk signals</h2><p>Current claim classifications</p></div></div>
              {riskData.length ? <><div className="donut-wrap"><ResponsiveContainer width="100%" height={190}>
                <PieChart><Pie data={riskData} dataKey="value" nameKey="name" innerRadius={57} outerRadius={82} paddingAngle={3} stroke="none">
                  {riskData.map((entry,i) => <Cell key={entry.name} fill={COLORS[i % COLORS.length]}/>)}</Pie>
                  <Tooltip contentStyle={{borderRadius:8,fontSize:11}}/></PieChart>
              </ResponsiveContainer><div className="donut-center"><strong>{totals.total}</strong><span>CLAIMS</span></div></div>
              <div className="legend-list">{riskData.map((r,i) => <div key={r.name}><span><i style={{background:COLORS[i%COLORS.length]}}/>{r.name}</span><strong>{r.value}</strong></div>)}</div></> :
              <Empty icon={Gauge} title="No risk data yet" text="Risk distribution appears after claims are assessed."/>}
            </section>
          </div>
          <div className="overview-grid second-grid">
            <section className="panel chart-panel reveal">
              <div className="panel-head"><div><span className="eyebrow">PORTFOLIO MIX</span><h2>Insurance categories</h2><p>Claims and amounts by insurance type</p></div></div>
              {totals.total ? <div className="chart-area short"><ResponsiveContainer width="100%" height="100%">
                <BarChart data={typeData} barSize={42} margin={{top:12,right:10,left:-10,bottom:0}}>
                  <CartesianGrid stroke="#e9ede5" vertical={false} strokeDasharray="3 5"/>
                  <XAxis dataKey="name" tickLine={false} axisLine={false} tick={{fill:"#8b9589",fontSize:11}}/>
                  <YAxis allowDecimals={false} tickLine={false} axisLine={false} tick={{fill:"#8b9589",fontSize:10}}/>
                  <Tooltip contentStyle={{borderRadius:8,fontSize:11}}/>
                  <Bar dataKey="claims" name="Claims" fill="#52775d" radius={[5,5,0,0]}/>
                </BarChart>
              </ResponsiveContainer></div> : <Empty title="Portfolio mix is waiting" text="Create claims to see the motor and health distribution."/>}
            </section>
            <section className="panel exposure-panel reveal">
              <span className="eyebrow">CLAIM EXPOSURE</span><h2>Amounts under review</h2>
              <div className="exposure-number">{compactMoney(totals.exposure)}</div>
              <p>Combined claimed amount across claims currently available to your account.</p>
              <div className="exposure-stats"><div><span>Motor claims</span><strong>{typeData[0].claims}</strong></div><div><span>Health claims</span><strong>{typeData[1].claims}</strong></div></div>
              <Button onClick={() => go("analytics")} kind="dark" icon={ArrowRight}>Explore analytics</Button>
            </section>
          </div>
          <section className="panel table-panel reveal">
            <div className="panel-head"><div><span className="eyebrow">LATEST RECORDS</span><h2>Recently added claims</h2></div><button className="link-button" onClick={() => go("claims")}>View all claims <ArrowRight size={14}/></button></div>
            {loading ? <div className="inline-loading"><RefreshCw className="spin" size={18}/>Loading claimsâ€¦</div> : <ClaimTable claims={claims} onOpen={openClaim} compact/>}
          </section>
          <div className="footnote-line"><ShieldCheck size={15}/>Risk classifications are decision-support signals, not findings of fraud or automatic claim decisions.</div>
        </>}

        {active === "claims" && <>
          <SectionHeading eyebrow="CLAIM REGISTER" title="Every claim, in context." description="Search, filter and open claims to review the available evidence and assessment details."
            action={<Button kind="primary" icon={Plus} onClick={() => setModal("new-claim")}>Create claim</Button>}/>
          <section className="panel table-panel reveal">
            <div className="toolbar"><div className="search-field"><Search size={16}/><input placeholder="Search claim, claimant or policyâ€¦" value={search} onChange={e => setSearch(e.target.value)}/></div>
              <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}><option value="all">All statuses</option>{[...new Set(claims.map(c=>c.status))].map(s=><option key={s} value={s}>{pretty(s)}</option>)}</select>
              <select value={typeFilter} onChange={e => setTypeFilter(e.target.value)}><option value="all">All types</option><option value="motor">Motor</option><option value="health">Health</option></select>
              <span className="result-count">{filteredClaims.length} records</span></div>
            <ClaimTable claims={filteredClaims} onOpen={openClaim}/>
          </section>
        </>}

        {active === "documents" && <>
          <SectionHeading eyebrow="EVIDENCE MANAGEMENT" title="Documents that tell the story." description="Attach claim evidence and review the document records available to your account."/>
          <div className="document-grid">
            <section className="panel upload-card reveal"><div className="panel-head"><div><span className="eyebrow">ADD EVIDENCE</span><h2>Upload a document</h2><p>Choose the claim this document belongs to.</p></div><span className="panel-mark"><Upload size={18}/></span></div>
              <form onSubmit={uploadDocument} className="upload-form">
                <label>Associated claim<select required value={uploadClaimId} onChange={e=>setUploadClaimId(e.target.value)}><option value="">Select a claim</option>{claims.map(c=><option key={c.id} value={c.id}>{c.claimNumber} â€” {c.name}</option>)}</select></label>
                <label className="drop-zone"><Upload size={25}/><strong>{uploadFile?.name || "Choose a file to upload"}</strong><span>PDF, image or supporting claim document</span><input type="file" required onChange={e=>setUploadFile(e.target.files?.[0] || null)}/></label>
                <Button kind="primary" icon={Upload} type="submit" disabled={busyAction==="upload" || !claims.length}>{busyAction==="upload"?"Uploadingâ€¦":"Upload evidence"}</Button>
              </form>
            </section>
            <section className="panel document-guidance reveal"><span className="eyebrow">EVIDENCE WORKFLOW</span><h2>From file to review.</h2>
              {[["01","Secure upload","The file is sent to the configured document endpoint."],["02","Document processing","Backend processing status and extraction results are displayed when available."],["03","Investigator verification","Extracted information remains subject to human verification."]].map(x=><div className="workflow-row" key={x[0]}><b>{x[0]}</b><div><strong>{x[1]}</strong><p>{x[2]}</p></div></div>)}
            </section>
          </div>
          <section className="panel table-panel reveal"><div className="panel-head"><div><span className="eyebrow">DOCUMENT REGISTER</span><h2>Uploaded documents</h2></div><span className="result-count">{documents.length} loaded records</span></div>
            {documents.length ? <div className="document-list">{documents.map((d,i)=><div className="document-row" key={d.document_id || d.id || i}><span className="document-icon"><FileText size={18}/></span><div><strong>{d.original_filename || d.name || "Claim document"}</strong><small>{d.processing_status || d.status || "Uploaded"} ? {(d.relevance_status || "review_required").replaceAll("_", " ")} ? {(d.classification_category || "unclassified").replaceAll("_", " ")}</small></div><span className="document-size">{d.file_size ? `${(d.file_size/1024).toFixed(0)} KB` : ""}</span></div>)}</div> : <Empty icon={FolderOpen} title="Your document register is empty" text="Upload a document and associate it with a claim to see it here."/>}
          </section>
        </>}

        {active === "risk" && <>
          <SectionHeading eyebrow="EXPLAINABLE RISK ENGINE" title="Understand the signals." description="Review the distribution of rule-based risk classifications and inspect individual claim assessments."/>
          <div className="metric-grid three"><Metric icon={ShieldCheck} label="Low risk" value={claims.filter(c=>c.risk==="low").length} note="Lower rule-based signal" accent="forest"/><Metric icon={AlertTriangle} label="Elevated signals" value={totals.flagged} note="High and critical classifications" accent="rose"/><Metric icon={Gauge} label="Unassessed" value={claims.filter(c=>c.risk==="unassessed").length} note="No classification recorded" accent="gold"/></div>
          <div className="overview-grid">
            <section className="panel chart-panel reveal"><div className="panel-head"><div><span className="eyebrow">RISK PROFILE</span><h2>Classification distribution</h2><p>Derived from the current claim register</p></div></div>
              {riskData.length ? <div className="chart-area"><ResponsiveContainer width="100%" height="100%"><PieChart><Pie data={riskData} dataKey="value" nameKey="name" outerRadius={105} innerRadius={58} paddingAngle={3}>{riskData.map((r,i)=><Cell key={r.name} fill={COLORS[i%COLORS.length]}/>)}</Pie><Tooltip/></PieChart></ResponsiveContainer></div> : <Empty title="No classifications available" text="Assess a claim to populate risk intelligence."/>}
            </section>
            <section className="panel insight-panel reveal"><span className="eyebrow">INTERPRETATION</span><h2>Signals, not verdicts.</h2><p>ClaimPilot surfaces patterns and rule-based indicators to help investigators decide where closer review may be useful.</p><div className="principle"><ShieldCheck/><div><strong>Explainability first</strong><span>Rule outcomes should be traceable and reproducible.</span></div></div><div className="principle"><UserRound/><div><strong>Human authority</strong><span>No model automatically declares fraud or denies a claim.</span></div></div></section>
          </div>
          <section className="panel table-panel reveal"><div className="panel-head"><div><span className="eyebrow">CLAIM-LEVEL SIGNALS</span><h2>Claims requiring attention</h2></div></div><ClaimTable claims={claims.filter(c=>["high","critical","unassessed"].includes(c.risk))} onOpen={openClaim}/></section>
        </>}

        {active === "ai" && <>
          <SectionHeading eyebrow="ASSISTED INVESTIGATION" title="AI review center" description="Run supported analysis on an individual claim. Human investigators retain decision authority."/>
          <div className="feature-grid">
            <article className="feature-card reveal"><span className="feature-icon"><Gauge/></span><span className="eyebrow">RULE ENGINE</span><h2>Deterministic assessment</h2><p>Explainable rules produce structured risk signals that can be reviewed and reproduced.</p></article>
            <article className="feature-card reveal"><span className="feature-icon"><BrainCircuit/></span><span className="eyebrow">SEMANTIC SEARCH</span><h2>Similar-claim context</h2><p>MiniLM semantic similarity retrieves potentially relevant claims. Similarity is not a fraud probability.</p></article>
            <article className="feature-card reveal"><span className="feature-icon"><Sparkles/></span><span className="eyebrow">AI REVIEWER</span><h2>Investigator assistance</h2><p>Structured context can be summarized to help an investigator understand a claim.</p></article>
          </div>
          <section className="panel table-panel reveal"><div className="panel-head"><div><span className="eyebrow">SELECT A CLAIM</span><h2>Available investigations</h2></div></div><div className="investigation-list">
            {claims.map(c => <article className="panel investigation-row" key={c.id}>
              <div className="investigation-row-main">
                <strong>{c.claimNumber}</strong>
                <span>{c.name} ? {pretty(c.type)} ? {money(c.amount)}</span>
                <small>Assessment: {c.assessment_status || c.assessment_state || (c.risk === "unassessed" ? "Not yet assessed" : "Assessment status not supplied by API")} ? Risk: {pretty(c.risk)}</small>
              </div>
              <div className="investigation-row-actions">
                <Button icon={FileText} onClick={() => openClaim(c)}>Open claim</Button>
                <Button icon={Gauge} disabled={!!busyAction} onClick={async () => {
                  setSelected({...c, detailLoading:false});
                  setBusyAction("assessment-" + c.id);
                  try {
                    const result = await apiFetch(`/api/claims/${c.id}/analyze`, {method:"POST"});
                    setSelected(old => old?.id === c.id ? {...old, analysis:result, riskScore:result.risk_score \u00A9 old.riskScore, risk:result.risk_level \u00A9 old.risk} : old);
                    notify("Deterministic assessment completed.");
                    await loadData(true);
                  } catch (err) {
                    notify(err.message || "Assessment failed.", "error");
                  } finally { setBusyAction(""); }
                }}>Run assessment</Button>
                <Button icon={Search} disabled={!!busyAction} onClick={async () => {
                  setSelected({...c, detailLoading:false});
                  setBusyAction("similarity-" + c.id);
                  try {
                    const result = await apiFetch(`/api/semantic/claims/${c.id}/similarity?top_k=5`);
                    setSelected(old => old?.id === c.id ? {...old, semantic:result, semanticError:null} : old);
                    notify("Similar-claim context retrieved.");
                  } catch (err) {
                    setSelected(old => old?.id === c.id ? {...old, semantic:null, semanticError:err.message || "Semantic search service is unavailable."} : old);
                    notify(err.message || "Similarity service unavailable.", "error");
                  } finally { setBusyAction(""); }
                }}>View similar claims</Button>
              </div>
            </article>)}
            {!claims.length && <Empty title="No claims available" text="Claims will appear here when they are added to your workspace."/>}
          </div></section>
        </>}

        {active === "agent" && <>
          <SectionHeading eyebrow="MOTOR CLAIM INVESTIGATION" title="An assistant for deeper review." description="The investigation agent assembles relevant context for motor claims. It does not make final claim decisions."/>
          <div className="agent-banner reveal"><div className="agent-symbol"><Bot size={30}/></div><div><span className="eyebrow light">CLAIMPILOT INVESTIGATION AGENT</span><h2>Evidence-led investigation, with a human in control.</h2><p>Choose a motor claim from the register to request an investigation summary.</p></div></div>
          <section className="panel table-panel reveal"><div className="panel-head"><div><span className="eyebrow">MOTOR CLAIMS</span><h2>Eligible investigations</h2></div></div><div className="investigation-list">
            {claims.filter(c=>c.type==="motor").map(c => <article className="panel investigation-row" key={c.id}>
              <div className="investigation-row-main">
                <strong>{c.claimNumber}</strong>
                <span>{c.name} ? {money(c.amount)}</span>
                <small>{pretty(c.status)} ? {pretty(c.risk)} risk</small>
              </div>
              <div className="investigation-row-actions">
                <Button icon={FileText} onClick={() => openClaim(c)}>Open claim</Button>
                <Button icon={Bot} disabled={!!busyAction} onClick={async () => {
                  setSelected({...c, detailLoading:false});
                  setBusyAction("agent-" + c.id);
                  try {
                    const result = await apiFetch(`/api/agentic/claims/${c.id}/investigate`, {method:"POST"});
                    setSelected(old => old?.id === c.id ? {...old, agent:result} : old);
                    notify("Investigation summary generated. Human verification is required.");
                  } catch (err) {
                    notify(err.message || "Investigation could not be completed.", "error");
                  } finally { setBusyAction(""); }
                }}>Investigate claim</Button>
              </div>
            </article>)}
            {!claims.some(c=>c.type==="motor") && <Empty title="No eligible motor claims" text="Motor claims will appear here when available."/>}
          </div></section>
        </>}

        {active === "analytics" && <>
          <SectionHeading eyebrow="PORTFOLIO INTELLIGENCE" title="The shape of your claims." description="A live analytical view calculated from claim records currently returned by the backend." action={<Button icon={RefreshCw} onClick={()=>loadData(true)}>Refresh data</Button>}/>
          <div className="metric-grid three"><Metric icon={ClipboardCheck} label="Registered claims" value={totals.total} note="Current accessible records"/><Metric icon={Wallet} label="Claimed exposure" value={compactMoney(totals.exposure)} note="Sum of recorded amounts" accent="gold"/><Metric icon={CheckCircle2} label="Completed records" value={totals.reviewed} note="Based on recorded statuses" accent="blue"/></div>
          <div className="overview-grid">
            <section className="panel chart-panel reveal"><div className="panel-head"><div><span className="eyebrow">MONTHLY VOLUME</span><h2>Claim registrations</h2></div></div>
              {trendData.length ? <div className="chart-area"><ResponsiveContainer width="100%" height="100%"><BarChart data={trendData}><CartesianGrid stroke="#e9ede5" vertical={false} strokeDasharray="3 5"/><XAxis dataKey="month" tickLine={false} axisLine={false}/><YAxis allowDecimals={false} tickLine={false} axisLine={false}/><Tooltip/><Bar dataKey="claims" fill="#52775d" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer></div> : <Empty title="Not enough dated records" text="Monthly registration analysis appears as dated claims are recorded."/>}
            </section>
            <section className="panel chart-panel reveal"><div className="panel-head"><div><span className="eyebrow">CLAIMED AMOUNT</span><h2>Exposure by month</h2></div></div>
              {trendData.length ? <div className="chart-area"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trendData}><CartesianGrid stroke="#e9ede5" vertical={false} strokeDasharray="3 5"/><XAxis dataKey="month" tickLine={false} axisLine={false}/><YAxis tickLine={false} axisLine={false}/><Tooltip formatter={v=>money(v)}/><Area dataKey="amount" name="Claim amount" stroke="#b79b60" fill="#eee6d4" strokeWidth={2}/></AreaChart></ResponsiveContainer></div> : <Empty title="Exposure trend unavailable" text="The chart needs claims with recorded dates."/>}
            </section>
          </div>
          <div className="overview-grid">
            <section className="panel chart-panel reveal">
              <div className="panel-head"><div><span className="eyebrow">TYPE COMPARISON</span><h2>Claim count by insurance type</h2></div></div>
              <div className="chart-area short"><ResponsiveContainer width="100%" height="100%">
                <BarChart data={typeData}><CartesianGrid stroke="#e9ede5" vertical={false} strokeDasharray="3 5"/>
                  <XAxis dataKey="name" tickLine={false} axisLine={false}/><YAxis allowDecimals={false} tickLine={false} axisLine={false}/>
                  <Tooltip/><Bar dataKey="claims" name="Claims" fill="#52775d" radius={[5,5,0,0]}/>
                </BarChart></ResponsiveContainer></div>
            </section>
            <section className="panel chart-panel reveal">
              <div className="panel-head"><div><span className="eyebrow">FINANCIAL EXPOSURE</span><h2>Claimed amount by insurance type</h2></div></div>
              <div className="chart-area short"><ResponsiveContainer width="100%" height="100%">
                <BarChart data={typeData}><CartesianGrid stroke="#e9ede5" vertical={false} strokeDasharray="3 5"/>
                  <XAxis dataKey="name" tickLine={false} axisLine={false}/><YAxis tickLine={false} axisLine={false}/>
                  <Tooltip formatter={v=>money(v)}/><Bar dataKey="amount" name="Claimed amount" fill="#b79b60" radius={[5,5,0,0]}/>
                </BarChart></ResponsiveContainer></div>
            </section>
          </div>
          <p className="data-integrity-note"><AlertCircle size={15}/>These charts describe the records currently available to your account. They are not a substitute for a historical warehouse or a complete actuarial report.</p>
        </>}

        {active === "review" && <>
          <SectionHeading eyebrow="HUMAN DECISION WORKSPACE" title="Review with the full picture." description="Open a claim to inspect its risk signals, similar-claim context, documents and AI-generated review."/>
          <div className="review-callout reveal"><UserRound size={22}/><div><strong>Investigator authority stays with the reviewer.</strong><p>ClaimPilot provides decision support. Final outcomes require authorised human assessment.</p></div></div>
          <section className="panel table-panel reveal"><div className="panel-head"><div><span className="eyebrow">REVIEW QUEUE</span><h2>Claims awaiting attention</h2></div></div><ClaimTable claims={reviewQueue.map(item => normalizeClaim({ ...item, id: item.claim_id, claim_number: item.claim_number, claimant_name: item.claimant_name, insurance_type: item.insurance_type, claimed_amount: item.claimed_amount, risk_level: item.risk_level, status: item.review_status }))} onOpen={openClaim}/></section>
        </>}

        {active === "audit" && <>
          <SectionHeading eyebrow="GOVERNANCE & TRACEABILITY" title="A transparent record of activity." description="This view shows activity recorded during the current interface session. It is not a server-side compliance audit log."/>
          <div className="review-callout reveal"><LockKeyhole size={22}/><div><strong>Session activity is not an official audit trail.</strong><p>For compliance-grade audit history, events must be persisted by the backend with actor, timestamp and immutable event records.</p></div></div>
          <section className="panel table-panel reveal"><div className="panel-head"><div><span className="eyebrow">CURRENT SESSION</span><h2>Recent workspace activity</h2></div><span className="result-count">{activity.length} events</span></div>
            {activity.length ? <div className="activity-list">{activity.map(a=><div className="activity-row" key={a.id}><span className="activity-icon"><Activity size={16}/></span><div><strong>{a.label}</strong><p>{a.detail}</p></div><time>{new Date(a.at).toLocaleTimeString("en-IN",{hour:"2-digit",minute:"2-digit"})}</time></div>)}</div> : <Empty icon={ScrollText} title="No activity in this session" text="Actions performed in this session will be listed here."/>}
          </section>
        </>}

        {active === "resources" && <InsuranceKnowledge />}

        {active === "settings" && <>
          <SectionHeading eyebrow="WORKSPACE PREFERENCES" title="Your account and workspace." description="Review your signed-in account and application behaviour."/>
          <div className="settings-grid">
            <section className="panel settings-card reveal"><span className="eyebrow">ACCOUNT</span><h2>Profile information</h2><div className="settings-profile"><span className="avatar large">{initials(displayName)}</span><div><strong>{displayName}</strong><small>{user?.email}</small></div></div><div className="setting-line"><span>Authentication provider</span><strong>Supabase</strong></div><div className="setting-line"><span>Account identifier</span><strong className="id-value">{user?.id || "â€”"}</strong></div><Button kind="secondary" icon={LogOut} onClick={logout}>Sign out</Button></section>
            <section className="panel settings-card reveal"><span className="eyebrow">DATA & REFRESH</span><h2>Workspace behaviour</h2><div className="setting-line"><span>Automatic refresh</span><strong>Every 30 seconds</strong></div><div className="setting-line"><span>Data source</span><strong>Authenticated API</strong></div><div className="setting-line"><span>Last successful refresh</span><strong>{lastUpdated ? lastUpdated.toLocaleString("en-IN") : "Not yet refreshed"}</strong></div><Button icon={RefreshCw} onClick={()=>loadData(true)}>Refresh workspace data</Button></section>
          </div>
        </>}
      </div>

      <footer className="app-footer"><span>Â© 2026 ClaimPilot</span><span>EXPLAINABLE INTELLIGENCE <i/> HUMAN-LED DECISIONS</span></footer>
    </main>

    {selected && <div className="drawer-overlay" onMouseDown={e=>{if(e.target===e.currentTarget)setSelected(null);}}>
      <aside className="claim-drawer">
        <div className="drawer-top"><div><span className="eyebrow">CLAIM RECORD</span><h2>{selected.claimNumber}</h2><p>{selected.name}</p></div><button className="icon-action" onClick={()=>setSelected(null)}><X size={19}/></button></div>
        {selected.detailLoading ? <div className="inline-loading"><RefreshCw className="spin"/>Loading claim detailsâ€¦</div> : <>
          <div className="drawer-tags"><Status tone={riskColor(selected.risk)}>{selected.risk}</Status><Status>{selected.status}</Status><span className="type-chip">{pretty(selected.type)} insurance</span></div>
          <div className="drawer-amount"><span>CLAIMED AMOUNT</span><strong>{money(selected.amount)}</strong><small>Risk score: {selected.riskScore || "Not available"}</small></div>
          <div className="detail-grid">{[["Policy number",selected.policyNumber],["Incident date",dateLabel(selected.incident_date)],["Claim type",pretty(selected.type)],["Claim reference",selected.claimNumber]].map(([k,v])=><div key={k}><span>{k}</span><strong>{v || "â€”"}</strong></div>)}</div>
          <section className="drawer-section"><h3>Risk assessment</h3>{selected.risk_reasons?.length ? <ul className="reason-list">{selected.risk_reasons.map((r,i)=><li key={i}><AlertTriangle size={14}/>{typeof r==="string"?r:JSON.stringify(r)}</li>)}</ul> : <p>No detailed risk reasons were returned for this claim.</p>}
            <Button kind="primary" icon={Gauge} disabled={!!busyAction} onClick={analyzeClaim}>{busyAction==="analyze"?"Assessingâ€¦":"Run deterministic assessment"}</Button>
          </section>
          <section className="drawer-section"><h3>Investigation tools</h3><div className="drawer-tool-buttons">
            <Button icon={Search} disabled={!!busyAction} onClick={runSimilarity}>{busyAction==="similarity"?"Searchingâ€¦":"Find similar claims"}</Button>
            <Button icon={Sparkles} disabled={!!busyAction} onClick={runReview}>{busyAction==="review"?"Generatingâ€¦":"Generate AI review"}</Button>
            {selected.type==="motor" && <Button icon={Bot} disabled={!!busyAction} onClick={runAgent}>{busyAction==="agent"?"Investigatingâ€¦":"Run motor investigation"}</Button>}
          </div></section>
          {!selected.analysis && <section className="drawer-section">
            <h3>Deterministic assessment</h3>
            <p>No assessment has been run in this claim view yet. Run the rule engine to generate an explainable assessment.</p>
            <Button icon={Gauge} disabled={!!busyAction} onClick={analyzeClaim}>Run deterministic assessment</Button>
          </section>}
          {selected.analysis && <ResultBlock title="Completed deterministic assessment" data={selected.analysis}/>}
          {selected.semanticError && <section className="drawer-section">
            <h3>Similar-claim search unavailable</h3>
            <p role="status">The semantic similarity service did not return results. This does not mean that no similar claims exist.</p>
            <small>{selected.semanticError}</small>
            <Button icon={Search} disabled={!!busyAction} onClick={runSimilarity}>Retry similarity search</Button>
          </section>}
          {selected.semantic && <ResultBlock title="Semantic similarity" data={selected.semantic}/>}
          {selected.aiReview && <ResultBlock title="AI reviewer output" data={selected.aiReview}/>}
          {selected.agent && <>
            <section className="drawer-section">
              <h3>AI-generated investigation suggestions</h3>
              <p role="note">These findings are machine-generated assistance, not verified facts, a fraud determination, or a claim decision. Verify the supporting evidence and source documents before acting.</p>
              <div className="principle">
                <UserRound/>
                <div><strong>Human decision required</strong><span>The authorised reviewer remains responsible for the final claim outcome.</span></div>
              </div>
            </section>
            <ResultBlock title="Investigation summary and evidence" data={selected.agent}/>
          </>}
          <section className="drawer-section"><div className="panel-head"><h3>Associated documents</h3><Button icon={Upload} onClick={()=>{setUploadClaimId(String(selected.id));setSelected(null);go("documents");}}>Upload</Button></div>
            {currentDocs.length ? currentDocs.map((d,i)=><div className="mini-doc" key={d.document_id||i}><FileText size={15}/><span>{d.original_filename||"Claim document"}</span><small>{d.processing_status || "Uploaded"} Â· {(d.relevance_status || "review required").replaceAll("_", " ")}</small></div>) : <p>No documents are currently listed for this claim.</p>}
          </section>
                    <HumanReviewPanel
            claim={selected}
            notify={notify}
            record={record}
            currentUser={displayName}
          />
          <div className="human-note"><ShieldCheck size={17}/><span>All AI and model outputs are advisory. Final claim decisions remain with authorised human investigators.</span></div>
        </>}
      </aside>
    </div>}

    {modal==="new-claim" && <div className="modal-overlay" onMouseDown={e=>{if(e.target===e.currentTarget)setModal("");}}>
      <section className="modal-card"><div className="modal-head"><div><span className="eyebrow">REGISTER A CLAIM</span><h2>Create a new claim</h2><p>Enter the basic claim information to create a record.</p></div><button className="icon-action" onClick={()=>setModal("")}><X size={19}/></button></div>
        <form className="claim-form" onSubmit={createClaim}>
          <label>Claimant name<input required minLength={2} maxLength={150} value={claimForm.claimant_name} onChange={e=>setClaimForm({...claimForm,claimant_name:e.target.value})} placeholder="Full name"/></label>
          <div className="form-columns"><label>Insurance type<select value={claimForm.insurance_type} onChange={e=>setClaimForm({...claimForm,insurance_type:e.target.value})}><option value="motor">Motor</option><option value="health">Health</option></select></label>
          <label>Claimed amount (â‚¹)<input type="number" required min="0" step="0.01" value={claimForm.claimed_amount} onChange={e=>setClaimForm({...claimForm,claimed_amount:e.target.value})} placeholder="e.g. 25000"/></label></div>
          <div className="form-columns"><label>Policy number<input value={claimForm.policy_number} onChange={e=>setClaimForm({...claimForm,policy_number:e.target.value})} placeholder="Optional"/></label>
          <label>Incident date<input type="date" value={claimForm.incident_date} onChange={e=>setClaimForm({...claimForm,incident_date:e.target.value})}/></label></div>
          <label>Claim description<textarea rows={3} value={claimForm.description} onChange={e=>setClaimForm({...claimForm,description:e.target.value})} placeholder="Briefly describe the claim (optional)"/></label>
          <div className="form-hint"><AlertCircle size={14}/>Motor-specific feature data can be added through the supported backend workflow. This form does not fabricate those values.</div>
          <div className="modal-actions"><Button onClick={()=>setModal("")}>Cancel</Button><Button kind="primary" type="submit" disabled={busyAction==="create"}>{busyAction==="create"?"Creatingâ€¦":"Create claim"}</Button></div>
        </form>
      </section>
    </div>}

    {notice && <div className={`toast ${notice.type}`}><span>{notice.type==="error"?<AlertCircle size={16}/>:<CheckCircle2 size={16}/>}</span>{notice.message}<button onClick={()=>setNotice(null)}><X size={15}/></button></div>}
  </div>;
}

function InsuranceKnowledge() {
  const sections = [
    {
      id: "insurance-models",
      eyebrow: "UNDERSTANDING THE INDUSTRY",
      title: "How insurance systems work",
      description:
        "Explore the major insurance categories, the way coverage is structured and the organisations involved in the insurance lifecycle.",
      items: [
        {
          icon: ShieldCheck,
          title: "Life insurance",
          subtitle: "Protection and long-term financial planning",
          description:
            "Life insurance provides a benefit on death or on specified maturity conditions, depending on the policy. Common products include term insurance, endowment plans, unit-linked policies and annuities.",
          examples: "Term Â· Endowment Â· ULIP Â· Annuity",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Car,
          title: "General insurance",
          subtitle: "Protection against non-life risks",
          description:
            "General insurance covers risks such as vehicle damage, third-party liability, property loss, travel disruption, marine risks and commercial liability.",
          examples: "Motor Â· Property Â· Travel Â· Marine Â· Liability",
          url: "https://irdai.gov.in/"
        },
        {
          icon: HeartPulse,
          title: "Health insurance",
          subtitle: "Medical expense and health-related protection",
          description:
            "Health policies may cover hospitalisation, specified treatments and eligible medical expenses. Products may be individual, family-floater or group policies. Some products reimburse eligible expenses, while others pay a fixed benefit on defined events.",
          examples: "Individual Â· Family floater Â· Group Â· Critical illness",
          url: "https://irdai.gov.in/"
        },
        {
          icon: BriefcaseBusiness,
          title: "Reinsurance",
          subtitle: "Risk protection for insurance companies",
          description:
            "An insurer may transfer part of its accepted risk to a reinsurer. Reinsurance helps insurers manage large losses, catastrophe exposure and the overall capacity of their portfolios.",
          examples: "Treaty Â· Facultative Â· Proportional Â· Non-proportional",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Activity,
          title: "Specialised insurance",
          subtitle: "Cover for specific economic activities",
          description:
            "Specialised insurers support defined areas such as agricultural risks and export credit. These products have their own policy conditions and assessment requirements.",
          examples: "Crop and agriculture Â· Export credit",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Users,
          title: "Group and employer coverage",
          subtitle: "Insurance arranged for a defined group",
          description:
            "Employers, associations and other eligible groups may arrange insurance for members. Coverage, eligibility, exclusions and continuity depend on the group policy and its terms.",
          examples: "Employee health Â· Group life Â· Group personal accident",
          url: "https://irdai.gov.in/"
        }
      ]
    },
    {
      id: "claim-pathways",
      eyebrow: "CLAIM AND COVERAGE STRUCTURES",
      title: "Different ways claims are handled",
      description:
        "The claim pathway depends on the policy wording, the insured event, the provider arrangement and the applicable rules.",
      items: [
        {
          icon: HeartPulse,
          title: "Cashless health claims",
          subtitle: "Treatment through a network hospital",
          description:
            "The policyholder seeks eligible treatment at a network hospital. The hospital and insurer or Third Party Administrator coordinate authorisation and settlement, subject to policy terms and applicable limits.",
          examples: "Network hospital Â· Pre-authorisation Â· Policy limits",
          url: "https://irdai.gov.in/"
        },
        {
          icon: FileText,
          title: "Reimbursement health claims",
          subtitle: "Eligible expenses claimed after payment",
          description:
            "The insured pays the provider and submits the required bills and records for assessment. The insurer evaluates the claim against the policy terms, exclusions and supporting documentation.",
          examples: "Bills Â· Discharge summary Â· Prescriptions Â· Receipts",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Car,
          title: "Motor own-damage claims",
          subtitle: "Damage to the insured vehicle",
          description:
            "An own-damage claim concerns covered loss or damage to the insured vehicle. Assessment may involve policy coverage, inspection, repair estimates, deductibles and applicable exclusions.",
          examples: "Accident Â· Theft Â· Natural events Â· Repair assessment",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Shield,
          title: "Motor third-party claims",
          subtitle: "Liability towards another party",
          description:
            "Third-party motor insurance concerns specified legal liabilities arising from the use of a vehicle. The process and forum depend on the nature of the claim and applicable motor vehicle law.",
          examples: "Third-party property damage Â· Bodily injury Â· Legal liability",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Wallet,
          title: "Indemnity and benefit-based policies",
          subtitle: "Two different approaches to payment",
          description:
            "Indemnity policies generally reimburse or settle eligible losses within policy terms. Benefit-based products pay a defined amount when a specified insured event occurs. The actual contract determines the coverage.",
          examples: "Eligible loss reimbursement Â· Fixed defined benefit",
          url: "https://irdai.gov.in/"
        },
        {
          icon: ClipboardCheck,
          title: "The claim assessment lifecycle",
          subtitle: "From notification to settlement",
          description:
            "A typical workflow includes claim intimation, document collection, coverage checks, investigation where necessary, assessment, a reasoned decision and settlement or communication of the outcome.",
          examples: "Intimation Â· Verification Â· Assessment Â· Decision Â· Settlement",
          url: "https://irdai.gov.in/"
        }
      ]
    },
    {
      id: "public-health",
      eyebrow: "PUBLIC HEALTH COVERAGE",
      title: "Government health systems in India",
      description:
        "Public programmes and employee health systems operate under different eligibility rules, benefit structures and administrative arrangements. Always verify current eligibility and benefits with the relevant authority.",
      items: [
        {
          icon: HeartPulse,
          title: "Ayushman Bharat PM-JAY",
          subtitle: "National publicly funded health assurance programme",
          description:
            "PM-JAY provides eligible beneficiaries access to specified secondary and tertiary hospital care through empanelled healthcare providers. Eligibility, package rules and current programme information should be checked through official NHA channels.",
          examples: "Eligibility Â· Health benefit packages Â· Empanelled hospitals",
          url: "https://pmjay.gov.in/"
        },
        {
          icon: Activity,
          title: "National Health Authority",
          subtitle: "National health programme administration",
          description:
            "The National Health Authority is responsible for implementing key national health initiatives, including PM-JAY and the Ayushman Bharat Digital Mission.",
          examples: "PM-JAY Â· ABDM Â· Health programme information",
          url: "https://nha.gov.in/"
        },
        {
          icon: ShieldCheck,
          title: "Ayushman Bharat Digital Mission",
          subtitle: "Digital health ecosystem",
          description:
            "ABDM aims to support interoperable digital health infrastructure. Its ecosystem includes ABHA, healthcare professional and facility registries, and mechanisms for exchanging health records with appropriate consent.",
          examples: "ABHA Â· HPR Â· HFR Â· Digital health records",
          url: "https://abdm.gov.in/"
        },
        {
          icon: Users,
          title: "Employees' State Insurance",
          subtitle: "Social security and health coverage",
          description:
            "The ESI system provides specified social security benefits to eligible insured employees and their families under the applicable framework. Eligibility and benefits should be checked with ESIC.",
          examples: "Medical care Â· Sickness Â· Maternity Â· Other statutory benefits",
          url: "https://www.esic.gov.in/"
        },
        {
          icon: BriefcaseBusiness,
          title: "Central Government Health Scheme",
          subtitle: "Healthcare arrangements for eligible beneficiaries",
          description:
            "CGHS provides healthcare facilities to eligible beneficiary categories under its rules and operational arrangements. Check the official portal for current coverage, procedures and facilities.",
          examples: "Eligibility Â· Wellness centres Â· Medical procedures",
          url: "https://cghs.mohfw.gov.in/"
        },
        {
          icon: Shield,
          title: "Ex-Servicemen Contributory Health Scheme",
          subtitle: "Healthcare programme for eligible ex-servicemen",
          description:
            "ECHS provides healthcare services to eligible ex-servicemen pensioners and their dependants through its designated network and arrangements.",
          examples: "Eligibility Â· Polyclinics Â· Empanelled hospitals",
          url: "https://www.echs.gov.in/"
        }
      ]
    },
    {
      id: "insurer-directory",
      eyebrow: "INSURANCE INDUSTRY",
      title: "Insurance companies and market participants",
      description:
        "The following are examples of organisations and categories in the Indian insurance market. Names and corporate structures can change, so use the regulator's current records before relying on a company listing.",
      items: [
        {
          icon: ShieldCheck,
          title: "Public-sector life insurance",
          subtitle: "Life insurance",
          description:
            "Life Insurance Corporation of India (LIC) is the public-sector life insurer listed in the IRDAI Annual Report 2024â€“25 insurer register.",
          examples: "Life Insurance Corporation of India",
          url: "https://licindia.in/"
        },
        {
          icon: BriefcaseBusiness,
          title: "Private-sector life insurers",
          subtitle: "Life insurance",
          description:
            "Examples listed in the IRDAI 2024â€“25 register include HDFC Life, ICICI Prudential Life, SBI Life, Axis Max Life, Tata AIA Life, Bajaj Allianz Life and PNB MetLife.",
          examples: "HDFC Life Â· ICICI Prudential Life Â· SBI Life Â· Axis Max Life",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Car,
          title: "Public-sector general insurers",
          subtitle: "General insurance",
          description:
            "The four public-sector general insurance companies listed in the IRDAI 2024â€“25 register are National Insurance, New India Assurance, Oriental Insurance and United India Insurance.",
          examples: "National Â· New India Assurance Â· Oriental Â· United India",
          url: "https://www.newindia.co.in/"
        },
        {
          icon: BriefcaseBusiness,
          title: "Private-sector general insurers",
          subtitle: "General insurance",
          description:
            "Examples in the IRDAI 2024â€“25 register include ICICI Lombard, HDFC ERGO, Bajaj Allianz General, Tata AIG, SBI General, Go Digit, ACKO and IFFCO Tokio.",
          examples: "ICICI Lombard Â· HDFC ERGO Â· Tata AIG Â· SBI General",
          url: "https://irdai.gov.in/"
        },
        {
          icon: HeartPulse,
          title: "Standalone health insurers",
          subtitle: "Health insurance",
          description:
            "Examples in the IRDAI 2024â€“25 register include Star Health, Niva Bupa, Care Health, ManipalCigna, Aditya Birla Health and Narayana Health. Check the current IRDAI register and the insurer's official disclosures for up-to-date status.",
          examples: "Star Health Â· Niva Bupa Â· Care Health Â· ManipalCigna",
          url: "https://irdai.gov.in/"
        },
        {
          icon: Activity,
          title: "Specialised insurers and reinsurers",
          subtitle: "Specialised and risk-transfer markets",
          description:
            "The IRDAI register also includes specialised insurers such as ECGC and Agriculture Insurance Company of India, as well as reinsurers that support risk transfer across the insurance industry.",
          examples: "ECGC Â· Agriculture Insurance Company of India Â· GIC Re",
          url: "https://www.gicre.in/"
        }
      ]
    },
    {
      id: "health-data",
      eyebrow: "HEALTH RESEARCH AND STATISTICS",
      title: "Where to find reliable health information",
      description:
        "These sources are useful for public-health research, population-level context, health-system analysis and academic work. They should not be treated as proof of an individual claimant's diagnosis, treatment or eligibility.",
      items: [
        {
          icon: BookOpen,
          title: "National Health Profile",
          subtitle: "Central Bureau of Health Intelligence",
          description:
            "The National Health Profile brings together information on demographics, socio-economic conditions, disease morbidity and mortality, healthcare finance, health infrastructure and health-sector human resources.",
          examples: "Demography Â· Disease profile Â· Health finance Â· Infrastructure",
          url: "https://cbhidghs.mohfw.gov.in/publications/national-health-profile"
        },
        {
          icon: Activity,
          title: "Health and Family Welfare Statistics",
          subtitle: "Ministry of Health and Family Welfare",
          description:
            "MoHFW statistical publications compile health and family welfare indicators from sources including the Sample Registration System, NFHS, HMIS and other official programmes. Check the reference period before comparing figures.",
          examples: "Population Â· Health indicators Â· Health programmes Â· Financing",
          url: "https://www.mohfw.gov.in/"
        },
        {
          icon: Users,
          title: "National Family Health Survey",
          subtitle: "Population and household health surveys",
          description:
            "NFHS provides survey-based information on population, maternal and child health, nutrition, fertility, family planning and related indicators. Survey findings describe populations, not individual claimants.",
          examples: "Maternal health Â· Child health Â· Nutrition Â· Household indicators",
          url: "https://rchiips.org/nfhs/"
        },
        {
          icon: FileText,
          title: "Health Management Information System",
          subtitle: "Administrative health programme information",
          description:
            "HMIS provides health-service and programme monitoring information reported through the public health system. Understand its reporting coverage, definitions and time period before using the data.",
          examples: "Service delivery Â· Facility reporting Â· Programme monitoring",
          url: "https://hmis.mohfw.gov.in/"
        },
        {
          icon: BarChart3,
          title: "MoSPI eSankhyiki",
          subtitle: "Official statistical datasets",
          description:
            "The Ministry of Statistics and Programme Implementation's eSankhyiki platform provides access to official statistical products and datasets, including household surveys relevant to health and medical expenditure.",
          examples: "NSS Â· Household surveys Â· Medical expenditure Â· Data catalogues",
          url: "https://esankhyiki.mospi.gov.in/"
        },
        {
          icon: BookOpen,
          title: "World Health Organization",
          subtitle: "International public-health reference",
          description:
            "WHO provides international health statistics, technical publications, disease classifications and public-health guidance. National and international indicators may use different definitions and reference periods.",
          examples: "Global Health Observatory Â· ICD Â· Technical guidance",
          url: "https://www.who.int/data"
        }
      ]
    },
    {
      id: "consumer-protection",
      eyebrow: "POLICYHOLDER RIGHTS",
      title: "Regulation, complaints and consumer protection",
      description:
        "Use official channels for policy information, grievance escalation and dispute resolution. Always preserve policy documents, claim references and written communication.",
      items: [
        {
          icon: ShieldCheck,
          title: "Insurance Regulatory and Development Authority of India",
          subtitle: "Insurance regulator",
          description:
            "IRDAI is the statutory regulator for India's insurance sector. Its website provides regulatory updates, circulars, policyholder information and access to official insurance-sector resources.",
          examples: "Regulations Â· Circulars Â· Policyholder protection",
          url: "https://irdai.gov.in/"
        },
        {
          icon: MessageSquareText,
          title: "Bima Bharosa",
          subtitle: "IRDAI grievance management system",
          description:
            "Policyholders can use Bima Bharosa to register and track insurance grievances. IRDAI guidance describes approaching the insurer's grievance officer first and using the available escalation channels if the issue remains unresolved.",
          examples: "Register grievance Â· Track complaint Â· Escalation",
          url: "https://bimabharosa.irdai.gov.in/"
        },
        {
          icon: Users,
          title: "Council for Insurance Ombudsmen",
          subtitle: "Insurance dispute redressal",
          description:
            "The Insurance Ombudsman mechanism provides a channel for eligible policyholder complaints under the applicable rules. Check jurisdiction, eligibility and the current procedure before filing.",
          examples: "Complaint procedure Â· Ombudsman centres Â· Decisions",
          url: "https://www.cioins.co.in/"
        },
        {
          icon: FileText,
          title: "Policy documents and disclosures",
          subtitle: "Understand the actual insurance contract",
          description:
            "The policy schedule, wording, endorsements, exclusions, waiting periods, deductibles and claim documents are central to understanding coverage. Marketing summaries should not replace the actual contract.",
          examples: "Policy wording Â· Schedule Â· Exclusions Â· Endorsements",
          url: "https://irdai.gov.in/"
        }
      ]
    }
  ];

  const [expanded, setExpanded] = React.useState("insurance-models");

  return (
    <>
      <SectionHeading
        eyebrow="INSURANCE KNOWLEDGE CENTRE"
        title="Understand the wider insurance ecosystem."
        description="A curated reference for Indian insurance systems, insurers, public health programmes, research data and policyholder protection."
      />

      <div className="metric-grid">
        <Metric
          icon={ShieldCheck}
          label="Life insurers"
          value="26"
          note="Registered as at 31 March 2025"
        />
        <Metric
          icon={BriefcaseBusiness}
          label="General insurers"
          value="25"
          note="Registered as at 31 March 2025"
          accent="gold"
        />
        <Metric
          icon={HeartPulse}
          label="Standalone health"
          value="8"
          note="Registered as at 31 March 2025"
          accent="rose"
        />
        <Metric
          icon={Activity}
          label="Reinsurers"
          value="13"
          note="Registered as at 31 March 2025"
          accent="blue"
        />
      </div>

      <div className="review-callout reveal">
        <BookOpen size={22} />
        <div>
          <strong>Start with official sources, then verify the policy.</strong>
          <p>
            The insurer examples and market counts below are based on the
            IRDAI Annual Report 2024â€“25 register dated 31 March 2025.
            They are a dated reference, not a live insurer-registration feed.
          </p>
        </div>
      </div>

      <div className="ecosystem-accordion">
        {sections.map((section) => {
          const isOpen = expanded === section.id;

          return (
            <section className="panel ecosystem-section reveal" key={section.id}>
              <button
                type="button"
                className="ecosystem-section-toggle"
                onClick={() => setExpanded(isOpen ? "" : section.id)}
                aria-expanded={isOpen}
              >
                <div>
                  <span className="eyebrow">{section.eyebrow}</span>
                  <h2>{section.title}</h2>
                  <p>{section.description}</p>
                </div>
                <span className="ecosystem-toggle-icon">
                  {isOpen ? "ÃƒÂ¢Ã‹â€ Ã¢â‚¬â„¢" : "+"}
                </span>
              </button>

              {isOpen && (
                <div className="resource-grid ecosystem-grid">
                  {section.items.map((item) => {
                    const Icon = item.icon;

                    return (
                      <article className="resource-card" key={item.title}>
                        <span className="resource-icon">
                          <Icon size={20} />
                        </span>
                        <span className="eyebrow">{item.subtitle}</span>
                        <h2>{item.title}</h2>
                        <p>{item.description}</p>
                        <div className="ecosystem-examples">
                          {item.examples}
                        </div>
                        <a
                          className="resource-link"
                          href={item.url}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          Explore official source <ArrowUpRight size={14} />
                        </a>
                      </article>
                    );
                  })}
                </div>
              )}
            </section>
          );
        })}
      </div>

      <section className="panel ecosystem-note reveal">
        <span className="eyebrow">IMPORTANT FOR CLAIMPILOT</span>
        <h2>Reference information is not claim evidence.</h2>
        <p>
          Public health statistics, insurer directories, policy descriptions
          and industry reports provide background context. They do not
          establish whether an individual claim is valid, fraudulent,
          medically necessary or payable.
        </p>
        <p>
          Claim decisions must be based on the applicable policy, relevant
          claim documents, verified case-specific evidence and authorised
          human assessment. AI and statistical outputs remain advisory.
        </p>
      </section>

      <div className="footnote-line">
        <ShieldCheck size={15} />
        Sources are external references. Check the publisher, publication
        date, definitions and current policy or regulatory position before use.
      </div>
    </>
  );
}

function formatResultKey(key) {
  return String(key)
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .replace(/[_-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/\b\w/g, character => character.toUpperCase());
}

function ReadableValue({ value }) {
  if (value === null || value === undefined) {
    return <span className="result-empty">Not available</span>;
  }

  if (typeof value === "boolean") {
    return (
      <span className={`result-boolean ${value ? "positive" : "negative"}`}>
        {value ? "Yes" : "No"}
      </span>
    );
  }

  if (typeof value === "number") {
    return <span className="result-number">{value.toLocaleString("en-IN")}</span>;
  }

  if (typeof value === "string") {
    return <span className="result-text">{value || "Not available"}</span>;
  }

  if (Array.isArray(value)) {
    if (value.length === 0) {
      return <span className="result-empty">No items available</span>;
    }

    return (
      <div className="result-array">
        {value.map((item, index) => (
          <div className="result-array-item" key={index}>
            <span className="result-array-index">{index + 1}</span>
            <div className="result-array-content">
              <ReadableValue value={item} />
            </div>
          </div>
        ))}
      </div>
    );
  }

  if (typeof value === "object") {
    const entries = Object.entries(value);

    if (entries.length === 0) {
      return <span className="result-empty">No details available</span>;
    }

    return (
      <div className="result-object">
        {entries.map(([key, item]) => (
          <div className="result-field" key={key}>
            <div className="result-field-label">
              {formatResultKey(key)}
            </div>
            <div className="result-field-value">
              <ReadableValue value={item} />
            </div>
          </div>
        ))}
      </div>
    );
  }

  return <span className="result-text">{String(value)}</span>;
}

function ResultBlock({ title, data }) {
  if (data === null || data === undefined) {
    return null;
  }

  return (
    <section className="drawer-section result-block">
      <div className="result-block-heading">
        <div>
          <span className="result-eyebrow">INTELLIGENCE REPORT</span>
          <h3>{title}</h3>
        </div>
        <span className="result-live-indicator">
          <span />
          Analysis
        </span>
      </div>

      <div className="result-readable-content">
        <ReadableValue value={data} />
      </div>

      <details className="result-raw-details">
        <summary>View technical JSON response</summary>
        <pre>{JSON.stringify(data, null, 2)}</pre>
      </details>
    </section>
  );
}

function ScaleIcon(props) { return <Shield {...props}/>; }

export default App;
