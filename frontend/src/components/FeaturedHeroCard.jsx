import React from 'react';
import { ArrowRight, Bot, Mail, MapPin, TrendingUp } from 'lucide-react';
import { formatDirhams } from './ProjectCard';
import { projectImage, projectImageFallback } from '../projectImages';

export default function FeaturedHeroCard({ project, onSelect, onAskIA, onContact }) {
  if (!project) return null;
  return (
    <article className="featured-project">
      <div className="featured-photo"><img src={projectImage(project)} alt={project.title} onError={event => { event.currentTarget.onerror = null; event.currentTarget.src = projectImageFallback(project); }} /><span>PROJET À LA UNE</span><small>Photo d’illustration</small></div>
      <div className="featured-content">
        <div className="featured-meta"><span><MapPin size={14} />{project.region}</span><span><TrendingUp size={14} />{project.stage || 'Stade non renseigné'}</span></div>
        <h2>{project.title}</h2>
        <p>{project.current_version?.summary || 'Consultez la fiche complète de ce projet.'}</p>
        <div className="featured-amount"><small>FINANCEMENT RECHERCHÉ</small><strong>{formatDirhams(project.target_amount_dh)}</strong></div>
        <div className="featured-actions"><button className="primary-action" onClick={() => onSelect(project)}>Voir les détails <ArrowRight size={17} /></button><button onClick={() => onAskIA(project)}><Bot size={17} /> Assistant IA</button><button onClick={() => onContact(project)}><Mail size={17} /> Contacter</button></div>
      </div>
    </article>
  );
}
