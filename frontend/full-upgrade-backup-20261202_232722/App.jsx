
import { useEffect, useRef, useState } from "react";
import {
  LayoutDashboard, Files, ShieldCheck, BrainCircuit,
  ClipboardList, ChartNoAxesCombined, Settings, Search,
  Bell, Plus, ArrowUpRight, Clock3, AlertTriangle,
  CheckCircle2, Menu, X, Upload, Activity, Bot,
  Users, Sparkles, ChevronRight, Car, HeartPulse
} from "lucide-react";

import {
  ResponsiveContainer, AreaChart, Area, Tooltip,
  XAxis, CartesianGrid, PieChart, Pie, Cell
} from "recharts";

import "./App.css";

const nav = [
  ["Overview", LayoutDashboard],
  ["Claims", ClipboardList],
  ["Documents", Files],
  ["Risk Intelligence", ShieldCheck],
  ["AI Agent", BrainCircuit],
  ["Analytics", ChartNoAxesCombined],
];

const chartData = [
  { day: "Mon", claims: 18 },
  { day: "Tue", claims: 25 },
  { day: "Wed", claims: 21 },
  { day: "Thu", claims: 38 },
  { day: "Fri", claims: 31 },
  { day: "Sat", claims: 45 },
  { day: "Sun", claims: 40 },
];

const riskData = [
  { name: "Low", value: 58, color: "#10a77b" },
  { name: "Medium", value: 28, color: "#e6a23c" },
  { name: "High", value: 14, color: "#e05e67" },
];

const sampleClaims = [
  {
    id: "CP-2026-001",
    name: "Rahul Sharma",
    type: "Health",
    amount: "₹85,000",
    risk: "Medium",
    status: "Pending review",
    initials: "RS",
  },
  {
    id: "CP-2026-002",
    name: "Priya Mehta",
    type: "Motor",
    amount: "₹1,25,000",
    risk: "Low",
    status: "Processing",
    initials: "PM",
  },
  {
    id: "CP-2026-003",
    name: "Arjun Kumar",
    type: "Health",
    amount: "₹2,40,000",
    risk: "High",
    status: "Flagged",
    initials: "AK",
  },
  {
    id: "CP-2026-004",
    name: "Sneha Rao",
    type: "Motor",
    amount: "₹48,000",
    risk: "Low",
    status: "Submitted",
    initials: "SR",
  },
];

const API = "http://127.0.0.1:8000";

function App() {
  const [active, setActive] = useState("Overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [search, setSearch] = useState("");
  const [claims, setClaims] = useState(sampleClaims);
  const [metrics, setMetrics] = useState({
    total_claims: 1248,
    pending_reviews: 86,
    flagged_claims: 32,
    processed_claims: 1130,
  });
  const [connected, setConnected] = useState(false);

  useEffect(() => {
    let mounted = true;

    async function load() {
      try {
        const [healthResponse, dashboardResponse, claimsResponse] =
          await Promise.all([
            fetch(`${API}/api/health`),
            fetch(`${API}/api/dashboard`),
            fetch(`${API}/api/claims/`),
          ]);

        if (!mounted) return;

        if (healthResponse.ok) setConnected(true);

        if (dashboardResponse.ok) {
          const data = await dashboardResponse.json();
          setMetrics(data);
        }

        if (claimsResponse.ok) {
          const data = await claimsResponse.json();

          setClaims(data.map((c) => ({
            id: c.claim_number,
            name: c.claimant_name,
            type: c.insurance_type === "health" ? "Health" : "Motor",
            amount: `₹${Number(c.claimed_amount).toLocaleString("en-IN")}`,
            risk: c.risk_level,
            status: c.status.replaceAll("_", " "),
            initials: c.claimant_name.slice(0, 2).toUpperCase(),
          })));
        }
      } catch {
        if (mounted) setConnected(false);
      }
    }

    load();

    return () => { mounted = false; };
  }, []);

  const pageRef = useRef(null);

  useEffect(() => {
    const page = pageRef.current;
    if (!page) return;

    page.classList.add("motion-ready");
    const elements = page.querySelectorAll(".reveal-on-scroll");

    if (!("IntersectionObserver" in window)) {
      elements.forEach((element) => element.classList.add("is-visible"));
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: "0px 0px -35px 0px" }
    );

    elements.forEach((element) => observer.observe(element));

    return () => observer.disconnect();
  }, [active]);

  const filteredClaims = claims.filter((c) =>
    `${c.id} ${c.name} ${c.type} ${c.status}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  const statCards = [
    {
      title: "Total Claims",
      value: metrics.total_claims.toLocaleString("en-IN"),
      change: "All registered claims",
      icon: ClipboardList,
      color: "blue",
    },
    {
      title: "Pending Reviews",
      value: metrics.pending_reviews.toLocaleString("en-IN"),
      change: "Require reviewer attention",
      icon: Clock3,
      color: "amber",
    },
    {
      title: "Risk Flagged",
      value: metrics.flagged_claims.toLocaleString("en-IN"),
      change: "Require further investigation",
      icon: AlertTriangle,
      color: "red",
    },
    {
      title: "Closed Claims",
      value: metrics.processed_claims.toLocaleString("en-IN"),
      change: "Completed workflows",
      icon: CheckCircle2,
      color: "green",
    },
  ];

  return (
    <div className="app-shell">
      {mobileOpen && (
        <div className="mobile-overlay" onClick={() => setMobileOpen(false)} />
      )}

      <aside className={`sidebar ${mobileOpen ? "mobile-visible" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={23} /></div>
          <div>
            <strong>ClaimPilot</strong>
            <span>INTELLIGENCE PLATFORM</span>
          </div>
          <button className="mobile-close" onClick={() => setMobileOpen(false)}>
            <X size={19} />
          </button>
        </div>

        <div className="workspace">
          <div className="workspace-avatar">CP</div>
          <div>
            <strong>Insurance Operations</strong>
            <span>Workspace</span>
          </div>
          <ChevronRight size={15} />
        </div>

        <div className="nav-label">WORKSPACE</div>

        <nav>
          {nav.map(([label, Icon]) => (
            <button
              key={label}
              className={`nav-item ${active === label ? "active" : ""}`}
              onClick={() => {
                setActive(label);
                setMobileOpen(false);
              }}
            >
              <Icon size={18} />
              <span>{label}</span>
              {label === "Claims" && <span className="nav-count">12</span>}
            </button>
          ))}
        </nav>

        <div className="nav-label management-label">MANAGEMENT</div>

        <button className="nav-item" onClick={() => setActive("Review Center")}>
          <Users size={18} /><span>Review Center</span>
        </button>
        <button className="nav-item" onClick={() => setActive("Audit & Compliance")}>
          <Activity size={18} /><span>Audit & Compliance</span>
        </button>
        <button className="nav-item" onClick={() => setActive("Settings")}>
          <Settings size={18} /><span>Settings</span>
        </button>

        <div className="sidebar-bottom">
          <div className="profile">
            <div className="profile-avatar">AA</div>
            <div><strong>Administrator</strong><span>Workspace owner</span></div>
            <Settings size={17} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="top-left">
            <button className="mobile-menu" onClick={() => setMobileOpen(true)}>
              <Menu />
            </button>
            <span className="breadcrumb">Workspace</span>
            <ChevronRight size={14} />
            <strong>{active}</strong>
          </div>

          <div className="top-actions">
            {connected && (
              <div className="connection connected">
                <span />
                Backend connected
              </div>
            )}
            <button className="icon-button"><Bell size={19} /><i /></button>
            <div className="top-avatar">AA</div>
          </div>
        </header>

        <div className="page-container page-transition" key={active} ref={pageRef}>
          <section className="welcome-row reveal-on-scroll">
            <div>
              <div className="eyebrow">
                <Sparkles size={14} /> INTELLIGENT CLAIMS OPERATIONS
              </div>
              <h1>{active === "Overview" ? "Good evening, Administrator." : active}</h1>
              <p>Monitor claims, investigate risk and coordinate intelligent workflows.</p>
            </div>

            <button className="primary-button" onClick={() => setActive("Claims")}>
              <Plus size={17} /> New claim
            </button>
          </section>

          {active === "Overview" && (
            <>
              <section className="stats-grid reveal-on-scroll">
                {statCards.map((stat) => (
                  <div className="stat-card" key={stat.title}>
                    <div className="stat-top">
                      <span>{stat.title}</span>
                      <div className={`stat-icon ${stat.color}`}>
                        <stat.icon size={19} />
                      </div>
                    </div>
                    <h2>{stat.value}</h2>
                    <p>{stat.change}</p>
                  </div>
                ))}
              </section>

              <section className="middle-grid reveal-on-scroll">
                <div className="panel claims-chart">
                  <div className="panel-heading">
                    <div>
                      <h3>Claims activity</h3>
                      <p>Weekly claim submissions</p>
                    </div>
                    <span className="period-badge">Last 7 days</span>
                  </div>

                  <div className="chart-area">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={chartData}>
                        <defs>
                          <linearGradient id="claimGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#16a477" stopOpacity={0.25} />
                            <stop offset="95%" stopColor="#16a477" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e9edf1" />
                        <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fill: "#8b95a2", fontSize: 12 }} />
                        <Tooltip />
                        <Area type="monotone" dataKey="claims" stroke="#159b75" strokeWidth={2.5} fill="url(#claimGradient)" />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="panel risk-panel">
                  <div className="panel-heading">
                    <div><h3>Risk distribution</h3><p>Illustrative claim segmentation</p></div>
                  </div>
                  <div className="risk-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={riskData} dataKey="value" innerRadius={56} outerRadius={78} paddingAngle={4}>
                          {riskData.map((item) => <Cell key={item.name} fill={item.color} />)}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="risk-center"><strong>100%</strong><span>Sample data</span></div>
                  </div>
                  <div className="legend">
                    {riskData.map((item) => (
                      <div key={item.name}>
                        <span><i style={{ background: item.color }} />{item.name}</span>
                        <strong>{item.value}%</strong>
                      </div>
                    ))}
                  </div>
                </div>
              </section>

              <section className="panel claims-panel reveal-on-scroll">
                <div className="panel-heading claims-heading">
                  <div><h3>Recent claims</h3><p>Latest claim submissions and review status</p></div>
                  <button className="secondary-button" onClick={() => setActive("Claims")}>View all <ArrowUpRight size={15}/></button>
                </div>
                <ClaimsTable claims={filteredClaims.slice(0, 4)} />
              </section>

              <section className="bottom-grid reveal-on-scroll">
                <div className="agent-card">
                  <div className="agent-symbol"><BrainCircuit size={24}/></div>
                  <div className="agent-copy">
                    <span>CLAIMPILOT INTELLIGENCE</span>
                    <h3>Your AI claims assistant</h3>
                    <p>Document understanding, evidence comparison and risk intelligence in one coordinated workflow.</p>
                    <button onClick={() => setActive("AI Agent")}>Explore AI agent <ArrowUpRight size={15}/></button>
                  </div>
                  <Sparkles className="agent-decoration" size={90}/>
                </div>

                <div className="panel quick-panel">
                  <h3>Quick actions</h3>
                  <button onClick={() => setActive("Documents")}><Upload size={17}/> Upload documents <ChevronRight size={16}/></button>
                  <button onClick={() => setActive("Review Center")}><Users size={17}/> Open review queue <ChevronRight size={16}/></button>
                  <button onClick={() => setActive("Risk Intelligence")}><ShieldCheck size={17}/> Review risk alerts <ChevronRight size={16}/></button>
                </div>
              </section>
            </>
          )}

          {active === "Claims" && (
            <section className="panel claims-panel reveal-on-scroll">
              <div className="panel-heading claims-heading">
                <div><h3>All claims</h3><p>Manage health and motor insurance claims</p></div>
              </div>
              <div className="search-box">
                <Search size={17}/>
                <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search claims, claimant or status..." />
              </div>
              <ClaimsTable claims={filteredClaims}/>
            </section>
          )}

          {active !== "Overview" && active !== "Claims" && (
            <section className="panel placeholder-panel reveal-on-scroll">
              <div className="placeholder-icon"><Bot size={30}/></div>
              <h2>{active}</h2>
              <p>This module is part of the ClaimPilot architecture and will be connected in the upcoming implementation stages.</p>
              <span className="module-status">MODULE IN DEVELOPMENT</span>
            </section>
          )}

          <footer>
            <span>© 2026 ClaimPilot Intelligence</span>
            <span><span className="online-dot"/> Secure workspace · Development edition</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

function ClaimsTable({ claims }) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            <th>CLAIM ID</th>
            <th>CLAIMANT</th>
            <th>TYPE</th>
            <th>CLAIM AMOUNT</th>
            <th>RISK</th>
            <th>STATUS</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {claims.map((c) => (
            <tr key={c.id}>
              <td className="claim-id">{c.id}</td>
              <td><div className="claimant"><span>{c.initials}</span>{c.name}</div></td>
              <td><span className="type-cell">{c.type === "Health" ? <HeartPulse size={15}/> : <Car size={15}/>} {c.type}</span></td>
              <td className="amount">{c.amount}</td>
              <td><span className={`risk-tag ${c.risk.toLowerCase()}`}>{c.risk}</span></td>
              <td><span className="status-tag">{c.status}</span></td>
              <td><button className="row-action"><ChevronRight size={17}/></button></td>
            </tr>
          ))}
          {claims.length === 0 && <tr><td colSpan="7" className="empty-state">No matching claims found.</td></tr>}
        </tbody>
      </table>
    </div>
  );
}

export default App;