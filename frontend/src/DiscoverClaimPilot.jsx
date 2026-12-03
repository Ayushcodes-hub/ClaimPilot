import React, { useEffect } from "react";
import { ArrowDown, ArrowRight, ArrowUpRight, ShieldCheck, FileText, Search, UserRound, Sparkles } from "lucide-react";
import "./DiscoverClaimPilot.css";

const photos = {
  team: "https://images.unsplash.com/photo-1521737711867-e3b97375f902?auto=format&fit=crop&w=1800&q=85",
  meeting: "https://images.unsplash.com/photo-1551836022-d5d88e9218df?auto=format&fit=crop&w=1400&q=85",
  people: "https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=1400&q=85",
  work: "https://images.unsplash.com/photo-1556761175-b413da4baf72?auto=format&fit=crop&w=1400&q=85"
};

export default function DiscoverClaimPilot({ onNavigate, publicView = false }) {
  useEffect(() => {
    const nodes = document.querySelectorAll(".cp-reveal");
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      nodes.forEach(node => node.classList.add("cp-visible"));
      return;
    }
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("cp-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -35px 0px" });
    nodes.forEach(node => observer.observe(node));
    return () => observer.disconnect();
  }, [publicView]);

  const action = () => {
    if (publicView) {
      onNavigate?.();
    } else {
      onNavigate?.("overview");
    }
  };

  return <div className={`cp-discover ${publicView ? "cp-public" : ""}`}>
    <section className="cp-hero">
      <div className="cp-hero-copy">
        <div className="cp-kicker"><span /> A MORE THOUGHTFUL CLAIMS WORKFLOW</div>
        <h1>Every claim has a story. <em>Make every review clearer.</em></h1>
        <p>ClaimPilot brings claim information, supporting documents and explainable intelligence into one workspace — helping people make better-informed decisions.</p>
        <div className="cp-actions">
          <button className="cp-button cp-button-dark" onClick={action}>
            {publicView ? "Sign in to ClaimPilot" : "Open workspace"} <ArrowRight size={17}/>
          </button>
          <a href="#cp-approach">Discover the approach <ArrowDown size={15}/></a>
        </div>
        <div className="cp-hero-foot"><span>01 / CLARITY</span><span>02 / EVIDENCE</span><span>03 / HUMAN JUDGEMENT</span></div>
      </div>
      <div className="cp-hero-image">
        <img src={photos.team} alt="Colleagues working together around a table" fetchPriority="high"/>
        <div className="cp-image-note"><span>CLAIMPILOT / INDIA</span><strong>Technology that supports people.</strong></div>
      </div>
      <div className="cp-vertical-label">EXPLAINABLE INTELLIGENCE · HUMAN-LED DECISIONS</div>
    </section>

    <section className="cp-intro cp-reveal" id="cp-approach">
      <span className="cp-kicker">THE IDEA BEHIND CLAIMPILOT</span>
      <h2>Less fragmentation. More understanding. A better-informed review.</h2>
      <div className="cp-intro-bottom">
        <p>Claims work involves more than a number or a status. It involves people, policy details, documents, timelines and decisions that deserve careful attention.</p>
        <p>ClaimPilot is designed to bring these pieces together, so an investigator can understand the available context and decide what needs a closer look.</p>
      </div>
    </section>

    <section className="cp-photo-band cp-reveal">
      <img src={photos.meeting} alt="A diverse group of professionals discussing work together" loading="lazy"/>
      <div><span className="cp-kicker">BUILT AROUND THE REVIEWER</span><h2>Better tools should make human judgement stronger.</h2></div>
    </section>

    <section className="cp-process">
      <div className="cp-section-head cp-reveal">
        <span className="cp-kicker">HOW IT COMES TOGETHER</span>
        <h2>A connected journey from claim to review.</h2>
        <p>Each stage adds context. The investigator remains in control of the outcome.</p>
      </div>
      <div className="cp-steps">
        <article className="cp-step cp-reveal"><span>01</span><FileText/><h3>Register the claim</h3><p>Create a claim record with claimant, policy and incident details available to the workspace.</p></article>
        <article className="cp-step cp-reveal"><span>02</span><ShieldCheck/><h3>Bring in evidence</h3><p>Associate supporting documents with the relevant claim and review processing information.</p></article>
        <article className="cp-step cp-reveal"><span>03</span><Search/><h3>Understand signals</h3><p>Explore explainable rule-based indicators and relevant similar-claim context.</p></article>
        <article className="cp-step cp-reveal"><span>04</span><UserRound/><h3>Review with context</h3><p>Use AI-assisted summaries as supporting information, then make a reasoned human decision.</p></article>
      </div>
    </section>

    <section className="cp-feature">
      <div className="cp-feature-image cp-reveal"><img src={photos.work} alt="Professionals collaborating over documents and a laptop" loading="lazy"/></div>
      <div className="cp-feature-copy cp-reveal">
        <span className="cp-kicker">ONE WORKSPACE, CONNECTED CONTEXT</span>
        <h2>Designed to make complex information easier to work with.</h2>
        <p>Move between claim records, documents, risk signals and review tools without losing sight of the underlying case.</p>
        <ul><li>Claim register and status overview</li><li>Document and evidence association</li><li>Risk classifications with supporting reasons</li><li>Analytics based on accessible claim records</li></ul>
      </div>
    </section>

    <section className="cp-intelligence cp-reveal">
      <div><span className="cp-kicker">INTELLIGENCE WITH CONTEXT</span><h2>Useful signals. Clear limitations.</h2><p>Different tools can help answer different questions. ClaimPilot presents their outputs as context for investigation — not as proof or a final verdict.</p></div>
      <div className="cp-intel-list">
        <article><span>01</span><div><strong>Explainable risk rules</strong><p>Structured indicators that can be inspected and reproduced.</p></div></article>
        <article><span>02</span><div><strong>Semantic similarity</strong><p>Potentially relevant claim context. Similarity is not proof of fraud.</p></div></article>
        <article><span>03</span><div><strong>AI-assisted review</strong><p>Summaries that can help investigators interpret available information.</p></div></article>
      </div>
    </section>

    <section className="cp-human">
      <img src={photos.people} alt="A team sharing ideas and working together" loading="lazy"/>
      <div className="cp-human-overlay"/>
      <div className="cp-human-copy cp-reveal"><span className="cp-kicker">THE PRINCIPLE THAT MATTERS</span><h2>Technology can inform a decision. People remain responsible for it.</h2><p>AI and model outputs are advisory. ClaimPilot does not autonomously declare fraud or deny claims. Final decisions remain with authorised human investigators.</p></div>
    </section>

    <section className="cp-closing cp-reveal">
      <span className="cp-kicker">A CLEARER WAY FORWARD</span>
      <h2>Bring the details together. Give every review the attention it deserves.</h2>
      <button className="cp-button cp-button-dark" onClick={action}>{publicView ? "Sign in to ClaimPilot" : "Go to your dashboard"} <ArrowUpRight size={17}/></button>
      <div className="cp-closing-footer"><span>CLAIMPILOT</span><span>EXPLAINABLE INTELLIGENCE · HUMAN-LED DECISIONS</span><span>© 2026</span></div>
    </section>
  </div>;
}