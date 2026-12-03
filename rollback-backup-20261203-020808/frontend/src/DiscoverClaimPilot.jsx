import React from "react";
import {
  ArrowRight, ArrowUpRight, ShieldCheck, Car, FileText,
  BrainCircuit, Search, UserCheck, Activity, LockKeyhole,
  ClipboardCheck, Sparkles
} from "lucide-react";

const steps = [
  { n: "01", icon: FileText, title: "A claim enters the workspace", text: "Register the claim and associate its supporting documents with the correct record." },
  { n: "02", icon: Search, title: "Evidence is organised", text: "Document processing and available information help investigators understand the case." },
  { n: "03", icon: BrainCircuit, title: "Intelligence surfaces signals", text: "Explainable rules, semantic similarity and supported AI assistance add context for review." },
  { n: "04", icon: UserCheck, title: "A human reviews the evidence", text: "An authorised investigator evaluates the actual evidence and makes the decision." }
];

const capabilities = [
  { icon: ClipboardCheck, title: "Claims workspace", text: "A central view of claim records, status, amounts and available case information." },
  { icon: FileText, title: "Document intelligence", text: "Keep supporting files connected to their claim and make extracted information easier to inspect." },
  { icon: Activity, title: "Explainable risk signals", text: "Understand rule-based classifications and the reasons behind the signals." },
  { icon: BrainCircuit, title: "AI-assisted review", text: "Generate structured summaries and retrieve potentially relevant similar-claim context." },
  { icon: Car, title: "Motor investigation", text: "Bring motor-claim context together for a more organised investigation workflow." },
  { icon: LockKeyhole, title: "Governance and transparency", text: "Understand what the workspace records, what remains advisory and where human verification is required." }
];

export default function DiscoverClaimPilot({ publicView = false, onNavigate }) {
  return (
    <section ref={rootRef} id="discover-claimpilot" className={`discover-page ${publicView ? "discover-public" : ""}`}>
      <div className="discover-masthead">
        <span>CLAIMPILOT / THE INTELLIGENCE WORKSPACE</span>
        <span>01 — 04 / A CLEARER CLAIM JOURNEY</span>
      </div>

      <section className="discover-hero">
        <div className="discover-hero-copy">
          <span className="discover-kicker"><i /> INSIGHT FOR EVERY INVESTIGATION</span>
          <h1>Every claim has a story. <em>Bring the evidence into focus.</em></h1>
          <p>ClaimPilot brings claim records, documents, explainable intelligence and investigator-led review into one connected workspace.</p>
          <div className="discover-actions">
            {onNavigate ? (
              <button onClick={() => onNavigate("claims")}>Explore the workspace <ArrowRight size={16}/></button>
            ) : (
              <a href="#auth-form">Enter your workspace <ArrowRight size={16}/></a>
            )}
            <a className="discover-text-link" href="#discover-process">See how it works <ArrowUpRight size={15}/></a>
          </div>
          <div className="discover-hero-foot"><span>EXPLAINABLE BY DESIGN</span><span>HUMAN-LED BY PRINCIPLE</span></div>
        </div>
        <div className="discover-visual" role="img" aria-label="Illustration of a connected insurance investigation workspace">
          <div className="discover-visual-grid"></div>
          <div className="discover-orbit orbit-one"></div>
          <div className="discover-orbit orbit-two"></div>
          <div className="discover-core"><ShieldCheck size={43}/><span>CLAIMPILOT</span><small>INTELLIGENCE WORKSPACE</small></div>
          <div className="discover-float float-top"><FileText size={17}/><span><b>Claim evidence</b><small>Documents and records</small></span></div>
          <div className="discover-float float-right"><BrainCircuit size={18}/><span><b>Intelligence</b><small>Signals and context</small></span></div>
          <div className="discover-float float-bottom"><UserCheck size={18}/><span><b>Human review</b><small>Investigator authority</small></span></div>
          <span className="discover-visual-index">FIG 01 / CONNECTED REVIEW</span>
        </div>
      </section>

      <div className="discover-statement">
        <span className="discover-kicker">THE IDEA</span>
        <p>Not another black-box decision engine. A workspace designed to help people <em>understand more, verify better and decide responsibly.</em></p>
      </div>

      <section className="discover-process" id="discover-process">
        <div className="discover-section-heading">
          <div><span className="discover-kicker">THE CLAIM JOURNEY / 01</span><h2>From first record to informed review.</h2></div>
          <p>One connected workflow. Each stage adds context without taking decision authority away from the investigator.</p>
        </div>
        <div className="discover-steps">
          {steps.map((step) => {
            const Icon = step.icon;
            return <article className="discover-step" key={step.n}>
              <span className="discover-step-number">{step.n}</span>
              <span className="discover-step-icon"><Icon size={21}/></span>
              <h3>{step.title}</h3><p>{step.text}</p>
            </article>;
          })}
        </div>
      </section>

      <section className="discover-motor">
        <div className="discover-motor-image">
          <div className="motor-image-overlay"></div>
          <span className="discover-image-label">MOTOR INSURANCE / INVESTIGATION CONTEXT</span>
          <div className="motor-image-caption"><Car size={20}/><span>Understand the case.<br/><b>Keep the evidence connected.</b></span></div>
        </div>
        <div className="discover-motor-copy">
          <span className="discover-kicker">A CLOSER LOOK / MOTOR CLAIMS</span>
          <h2>Make complex motor investigations easier to navigate.</h2>
          <p>Motor claims can involve incident details, policy information, repair estimates, invoices, photographs and other supporting records. ClaimPilot helps bring available information into a structured investigation view.</p>
          <ul>
            <li><ShieldCheck size={16}/> Review rule-based risk reasons</li>
            <li><FileText size={16}/> Connect documents to claim records</li>
            <li><Search size={16}/> Retrieve potentially similar claim context</li>
            <li><Sparkles size={16}/> Generate an AI-assisted investigation summary</li>
          </ul>
          <p className="discover-caveat">Signals and summaries are investigative aids, not proof of fraud, coverage or liability. They do not automatically approve or deny a claim.</p>
          {onNavigate && <button className="discover-inline-button" onClick={() => onNavigate("agent")}>Explore motor investigation <ArrowRight size={15}/></button>}
        </div>
      </section>

      <section className="discover-capabilities">
        <div className="discover-section-heading">
          <div><span className="discover-kicker">INSIDE THE WORKSPACE / 02</span><h2>One place. Connected capabilities.</h2></div>
          <p>Move from operational records to intelligence and governance without losing sight of the underlying case.</p>
        </div>
        <div className="discover-capability-grid">
          {capabilities.map((item, i) => {
            const Icon = item.icon;
            return <article className="discover-capability" key={item.title}>
              <span className="discover-capability-index">0{i + 1}</span>
              <Icon size={22}/>
              <h3>{item.title}</h3><p>{item.text}</p>
            </article>;
          })}
        </div>
      </section>

      <section className="discover-principle">
        <div className="discover-principle-mark"><ShieldCheck size={30}/></div>
        <div><span className="discover-kicker">THE NON-NEGOTIABLE PRINCIPLE</span>
          <h2>Intelligence supports review. People make decisions.</h2>
          <p>AI-generated summaries, similarity results and model outputs are advisory. A risk signal is not a fraud finding. Similarity is not proof. Claim outcomes require relevant evidence, policy interpretation and authorised human assessment.</p>
        </div>
      </section>

      <section className="discover-end">
        <span className="discover-kicker">CLAIMPILOT / YOUR INVESTIGATION WORKSPACE</span>
        <h2>See the whole picture.<br/><em>Keep judgement human.</em></h2>
        {onNavigate ? <button onClick={() => onNavigate("overview")}>Return to your dashboard <ArrowRight size={16}/></button> : <a href="#auth-form">Sign in to continue <ArrowRight size={16}/></a>}
      </section>
      <footer className="discover-footer"><span>© 2026 CLAIMPILOT</span><span>EXPLAINABLE INTELLIGENCE · HUMAN-LED DECISIONS</span></footer>
    </section>
  );
}

