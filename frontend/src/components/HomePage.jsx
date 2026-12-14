import React from 'react';
import { ArrowRight, ArrowUpRight, Bot, Film, MapPin, ShieldCheck, Sparkles, TrendingUp } from 'lucide-react';
import { formatDirhams } from './ProjectCard';
import { projectImage, projectImageFallback } from '../projectImages';

export default function HomePage({ projects, totalProjects, reels, onExplore, onSelect, onReels, onRegister }) {
  const featured = projects.find(project => project.title.toLowerCase().includes('smartdrop')) || projects[0];
  const spotlight = featured ? [featured, ...projects.filter(project => project.id !== featured.id)].slice(0, 3) : [];
  const totalFunding = projects.reduce((sum, project) => sum + (Number(project.target_amount_dh) || 0), 0);

  return (
    <div className="home-page pb-8">
      <section className="home-hero">
        <div className="home-hero-copy">
          <div className="eyebrow"><span className="eyebrow-dot" /> Investissement territorial · Maroc</div>
          <h1>Des projets d’ici.<br /><em>Un impact qui va loin.</em></h1>
          <p>Découvrez des entreprises marocaines ambitieuses, explorez leurs dossiers et échangez directement avec leurs porteurs.</p>
          <div className="home-hero-actions">
            <button className="primary-action" onClick={onExplore}>Explorer les projets <ArrowRight size={18} /></button>
            <button className="secondary-action" onClick={onReels}><Film size={17} /> Voir les pitchs vidéo</button>
          </div>
          <div className="home-trust"><ShieldCheck size={17} /> Dossiers structurés · Mise en relation sécurisée</div>
        </div>
        <div className="home-hero-visual">
          {featured && <img src={projectImage(featured)} alt="Projet à la une" onError={event => { event.currentTarget.onerror = null; event.currentTarget.src = projectImageFallback(featured); }} />}
          <div className="home-photo-shade" />
          <span className="photo-note">Photo d’illustration</span>
          {featured && <button className="home-feature-label" onClick={() => onSelect(featured)}>
            <span><small>À LA UNE · {featured.region}</small><strong>{featured.title}</strong></span><ArrowUpRight size={19} />
          </button>}
        </div>
      </section>

      <section className="home-stats" aria-label="Chiffres de la plateforme">
        <div><strong>{totalProjects}</strong><span>projets sur la plateforme</span></div>
        <div><strong>{projects.length ? formatDirhams(totalFunding) : '—'}</strong><span>financement recherché</span></div>
        <div><strong>{new Set(projects.map(project => project.region)).size}</strong><span>régions représentées</span></div>
        <div><strong>{reels.length}</strong><span>pitchs vidéo disponibles</span></div>
      </section>

      <section className="home-section">
        <div className="home-section-heading"><div><span className="section-kicker">OPPORTUNITÉS</span><h2>Des projets à découvrir</h2><p>Un aperçu des initiatives et de leurs objectifs de financement.</p></div><button onClick={onExplore}>Tous les projets <ArrowRight size={17} /></button></div>
        <div className="home-project-grid">
          {spotlight.map(project => <button key={project.id} className="home-project" onClick={() => onSelect(project)}>
            <div className="home-project-image"><img src={projectImage(project)} alt="" loading="lazy" onError={event => { event.currentTarget.onerror = null; event.currentTarget.src = projectImageFallback(project); }} /><span>{project.sector}</span><small>Photo d’illustration</small></div>
            <div className="home-project-body"><span className="home-region"><MapPin size={13} />{project.region}</span><h3>{project.title}</h3><p>{project.current_version?.summary || 'Découvrez la fiche détaillée de ce projet.'}</p><div className="home-project-bottom"><span><small>FINANCEMENT RECHERCHÉ</small><strong>{formatDirhams(project.target_amount_dh)}</strong></span><ArrowUpRight size={20} /></div></div>
          </button>)}
        </div>
      </section>

      <section className="home-how">
        <div><span className="section-kicker">UNE EXPÉRIENCE CLAIRE</span><h2>De la découverte à la rencontre</h2><p>Les informations essentielles sont réunies pour vous aider à comprendre chaque opportunité.</p><button onClick={onRegister}>Rejoindre InvestMap <ArrowRight size={17} /></button></div>
        <div className="home-how-grid"><article><TrendingUp size={23} /><strong>Comparer</strong><span>Consultez les montants, les secteurs et les stades de développement.</span></article><article><Bot size={23} /><strong>Comprendre</strong><span>Interrogez le dossier avec l’assistant documentaire lorsque votre accès est autorisé.</span></article><article><Sparkles size={23} /><strong>Échanger</strong><span>Demandez une mise en relation avec le porteur du projet.</span></article></div>
      </section>
    </div>
  );
}
