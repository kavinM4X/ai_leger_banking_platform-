import React from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Building2, 
  ChevronRight, 
  PhoneCall, 
  PieChart, 
  MessageSquare, 
  Users, 
  ArrowRight,
  Database,
  BrainCircuit,
  Settings,
  ShieldCheck,
  CheckCircle2,
  Lock,
  Search
} from 'lucide-react';

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <div className="landing-wrap">
      {/* 1. MINIMAL NAVBAR */}
      <nav className="landing-nav">
        <div className="landing-brand">
          <Building2 size={24} className="landing-brand-icon" />
          <span className="landing-brand-text">Banking AI Platform</span>
        </div>
        <div className="landing-nav-links">
          <a href="#features">Features</a>
          <a href="#how-it-works">How It Works</a>
        </div>
        <div className="landing-nav-actions">
          <button className="btn ghost" onClick={() => navigate('/login')}>Login</button>
          <button className="btn" onClick={() => navigate('/login')}>Get Started</button>
        </div>
      </nav>

      {/* 2. HERO SECTION */}
      <section className="landing-hero">
        <div className="landing-hero-content">
          <h1>Intelligent Banking,<br/>Powered by AI.</h1>
          <p>
            Transform banking data into actionable insights, personalized 
            assistance, and smarter relationship management.
          </p>
          <div className="landing-hero-cta">
            <button className="btn" onClick={() => navigate('/login')}>
              Get Started <ChevronRight size={16} style={{ marginLeft: 6 }}/>
            </button>
            <button className="btn ghost" onClick={() => {
              document.getElementById('features').scrollIntoView({ behavior: 'smooth' });
            }}>
              Explore AI Features
            </button>
          </div>
        </div>
        <div className="landing-hero-visual">
          <div className="card hero-mock-card">
            <h3><BrainCircuit size={18} /> Portfolio Intelligence</h3>
            <div className="stat" style={{ marginTop: 16 }}>
              <div className="label">AI Risk Assessment</div>
              <div className="value" style={{ color: 'var(--green)' }}>Low Risk</div>
              <div className="delta">94% Confidence Score</div>
            </div>
            <div className="skel" style={{ marginTop: 24, width: '100%' }}></div>
            <div className="skel" style={{ width: '80%' }}></div>
            <div className="skel" style={{ width: '90%' }}></div>
          </div>
        </div>
      </section>

      {/* 3. TRUST / VALUE STRIP */}
      <section className="landing-trust-strip">
        <div className="trust-item"><span className="stamp info">4 AI-Powered Modules</span></div>
        <div className="trust-item"><span className="stamp low">Smart Banking Insights</span></div>
        <div className="trust-item"><span className="stamp high">RAG-Powered Assistance</span></div>
        <div className="trust-item"><span className="stamp medium">RM Decision Support</span></div>
      </section>

      {/* 4. AI FEATURES SECTION */}
      <section id="features" className="landing-section">
        <div className="section-header">
          <h2>One Platform. Four Intelligent Capabilities.</h2>
        </div>
        <div className="grid grid-2 landing-features-grid">
          
          <div className="card feature-card">
            <div className="feature-icon"><PhoneCall size={24} /></div>
            <h3>F1: Collections Intelligence</h3>
            <p>Generate professional, context-aware collection call scripts for overdue loans.</p>
            <div className="feature-tags">
              <span className="stamp">LLM</span>
              <span className="stamp">Prompt Engineering</span>
              <span className="stamp">Structured Output</span>
            </div>
          </div>

          <div className="card feature-card">
            <div className="feature-icon"><PieChart size={24} /></div>
            <h3>F2: Monthly Spend Intelligence</h3>
            <p>Turn transaction data into clear spending insights, anomaly detection, and actionable recommendations.</p>
            <div className="feature-tags">
              <span className="stamp">Analytics</span>
              <span className="stamp">Classification</span>
              <span className="stamp">Anomaly Detection</span>
            </div>
          </div>

          <div className="card feature-card">
            <div className="feature-icon"><MessageSquare size={24} /></div>
            <h3>F3: Product AI Assistant</h3>
            <p>Get grounded answers from banking product knowledge using RAG, embeddings, and semantic search.</p>
            <div className="feature-tags">
              <span className="stamp">RAG</span>
              <span className="stamp">Embeddings</span>
              <span className="stamp">ChromaDB</span>
            </div>
          </div>

          <div className="card feature-card">
            <div className="feature-icon"><Users size={24} /></div>
            <h3>F4: RM Morning Brief</h3>
            <p>Prioritize customer attention with risk-based insights, ranking, and actionable recommendations.</p>
            <div className="feature-tags">
              <span className="stamp">Risk Scoring</span>
              <span className="stamp">Classification</span>
              <span className="stamp">Ranking</span>
            </div>
          </div>

        </div>
      </section>

      {/* 5. HOW IT WORKS */}
      <section id="how-it-works" className="landing-section alt-bg">
        <div className="section-header">
          <h2>How It Works</h2>
        </div>
        <div className="how-it-works-flow">
          <div className="flow-step">
            <div className="step-num">01</div>
            <h4>Connect Banking Data</h4>
          </div>
          <ArrowRight className="flow-arrow" />
          <div className="flow-step">
            <div className="step-num">02</div>
            <h4>AI Understands Context</h4>
          </div>
          <ArrowRight className="flow-arrow" />
          <div className="flow-step">
            <div className="step-num">03</div>
            <h4>Generate Intelligent Insights</h4>
          </div>
          <ArrowRight className="flow-arrow" />
          <div className="flow-step">
            <div className="step-num">04</div>
            <h4>Take Action</h4>
          </div>
        </div>
      </section>

      {/* 6. AI ARCHITECTURE VISUAL */}
      <section className="landing-section">
        <div className="section-header">
          <h2>AI Architecture</h2>
        </div>
        <div className="architecture-visual">
          <div className="arch-node"><Database size={20} /> Banking Data</div>
          <div className="arch-line"></div>
          <div className="arch-node"><Settings size={20} /> Context Engineering</div>
          <div className="arch-line"></div>
          <div className="arch-node highlight"><BrainCircuit size={20} /> AI Processing</div>
          <div className="arch-line"></div>
          <div className="arch-node"><MessageSquare size={20} /> LLM / RAG</div>
          <div className="arch-line"></div>
          <div className="arch-node action"><CheckCircle2 size={20} /> Actionable Intelligence</div>
        </div>
      </section>

      {/* 7. F3 RAG HIGHLIGHT */}
      <section className="landing-section alt-bg">
        <div className="rag-highlight-container">
          <div className="rag-highlight-text">
            <h2>Answers Grounded in Your Product Knowledge</h2>
            <p>Retrieve relevant product information using semantic search, then generate answers grounded in the available knowledge base.</p>
            <p className="rag-note">
              Unsupported banking questions are safely escalated to a Relationship Manager through our integrated ticket workflow.
            </p>
          </div>
          <div className="card rag-flow-card">
            <div className="rag-row"><span className="num">1.</span> User Question</div>
            <div className="rag-row"><span className="num">2.</span> Embeddings</div>
            <div className="rag-row"><span className="num">3.</span> ChromaDB Semantic Search <Search size={14} style={{marginLeft:'auto'}}/></div>
            <div className="rag-row"><span className="num">4.</span> Relevant Context Retrieved</div>
            <div className="rag-row highlight"><span className="num">5.</span> AI Answer Generated <BrainCircuit size={14} style={{marginLeft:'auto'}}/></div>
          </div>
        </div>
      </section>

      {/* 8. RM INTELLIGENCE SECTION */}
      <section className="landing-section">
        <div className="section-header">
          <h2>From Data to Daily Decisions</h2>
        </div>
        <div className="grid grid-3 rm-intel-grid">
          <div className="card rm-card">
            <h3>1. Prioritize</h3>
            <p>Identify customers requiring immediate attention and relationship management.</p>
          </div>
          <div className="card rm-card">
            <h3>2. Understand</h3>
            <p>See the underlying reason and full financial context behind each priority flag.</p>
          </div>
          <div className="card rm-card">
            <h3>3. Act</h3>
            <p>Get a clear recommended next action to resolve the customer's needs.</p>
          </div>
        </div>
      </section>

      {/* 9. SECURITY / TRUST SECTION */}
      <section className="landing-section alt-bg">
        <div className="section-header">
          <h2>Built for Controlled AI Assistance</h2>
          <p style={{marginTop: 12, color: 'var(--ink-soft)'}}>
            Our AI works exclusively with application-provided context, ensuring it never directly accesses raw database tables unsupervised.
          </p>
        </div>
        <div className="grid grid-3 security-grid" style={{ marginTop: 40 }}>
          <div className="security-item">
            <ShieldCheck size={32} className="security-icon" />
            <h4>Context-Grounded AI</h4>
          </div>
          <div className="security-item">
            <Lock size={32} className="security-icon" />
            <h4>Structured AI Outputs</h4>
          </div>
          <div className="security-item">
            <Database size={32} className="security-icon" />
            <h4>Controlled Data Access</h4>
          </div>
        </div>
      </section>

      {/* 10. FINAL CTA */}
      <section className="landing-cta">
        <h2>Make Banking Data More Intelligent.</h2>
        <p>Explore AI-powered insights for customers and Relationship Managers.</p>
        <button className="btn" onClick={() => navigate('/login')} style={{ marginTop: 24, padding: '12px 24px', fontSize: '15px' }}>
          Launch Banking AI Platform
        </button>
      </section>

      {/* 11. FOOTER */}
      <footer className="landing-footer">
        <div className="footer-brand">Banking AI Platform</div>
        <div className="footer-tagline">AI-powered banking intelligence.</div>
        <div className="footer-links">
          <a onClick={() => navigate('/login')}>Login</a>
          <a onClick={() => navigate('/register')}>Register</a>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;
