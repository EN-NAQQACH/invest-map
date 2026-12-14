import React, { useEffect, useRef, useState } from 'react';
import {
  ArrowLeft, ChevronDown, ChevronRight, ChevronUp,
  FileText, Pause, Play, Volume2, VolumeX
} from 'lucide-react';

const labelFor = (reel) =>
  reel.title.startsWith('Ressource pitch') ? reel.title : reel.project_title;

export default function ReelViewer({
  reels = [],
  initialIndex = 0,
  onSelectProject,
  onBack,
  filters = {},
  onFilterChange
}) {
  const scrollerRef = useRef(null);
  const videoRefs = useRef(new Map());
  const scrollFrame = useRef(null);
  const [currentIndex, setCurrentIndex] = useState(initialIndex);
  const [isPlaying, setIsPlaying] = useState(true);
  const [isMuted, setIsMuted] = useState(true);
  const [showTranscript, setShowTranscript] = useState(false);
  const [progress, setProgress] = useState(0);
  const feedKey = reels.map((reel) => reel.id).join('|');
  const regions = [...new Set(['Fès-Meknès', 'Souss-Massa', 'Casablanca-Settat', 'Drâa-Tafilalet', filters.region, ...reels.map((reel) => reel.region)].filter(Boolean))];
  const sectors = [...new Set(['AgriTech', 'GreenTech', 'Fintech', 'Énergie Renouvelable', filters.sector, ...reels.map((reel) => reel.sector)].filter(Boolean))];

  useEffect(() => {
    const start = Math.max(0, Math.min(initialIndex, reels.length - 1));
    setCurrentIndex(start);
    setIsPlaying(true);
    setShowTranscript(false);
    setProgress(0);
    if (scrollerRef.current) scrollerRef.current.scrollTop = start * scrollerRef.current.clientHeight;
  }, [feedKey, initialIndex]);

  useEffect(() => {
    videoRefs.current.forEach((video, index) => {
      video.muted = isMuted;
      if (index === currentIndex && isPlaying) {
        video.play().catch(() => setIsPlaying(false));
      } else {
        video.pause();
      }
    });
  }, [currentIndex, isPlaying, isMuted, feedKey]);

  useEffect(() => () => {
    if (scrollFrame.current) cancelAnimationFrame(scrollFrame.current);
    videoRefs.current.forEach((video) => video.pause());
  }, []);

  const goTo = (index) => {
    const next = Math.max(0, Math.min(reels.length - 1, index));
    const scroller = scrollerRef.current;
    if (!scroller || next === currentIndex) return;
    setIsPlaying(true);
    setShowTranscript(false);
    setProgress(0);
    scroller.scrollTo({ top: next * scroller.clientHeight, behavior: 'smooth' });
  };

  const handleScroll = () => {
    if (scrollFrame.current) cancelAnimationFrame(scrollFrame.current);
    scrollFrame.current = requestAnimationFrame(() => {
      const scroller = scrollerRef.current;
      if (!scroller || !scroller.clientHeight) return;
      const next = Math.max(0, Math.min(reels.length - 1, Math.round(scroller.scrollTop / scroller.clientHeight)));
      if (next !== currentIndex) {
        setCurrentIndex(next);
        setIsPlaying(true);
        setShowTranscript(false);
        setProgress(0);
      }
    });
  };

  const togglePlay = () => setIsPlaying((playing) => !playing);
  const toggleMute = () => setIsMuted((muted) => !muted);

  const handleKeyDown = (event) => {
    if (event.key === 'ArrowDown' || event.key === 'PageDown') {
      event.preventDefault();
      goTo(currentIndex + 1);
    }
    if (event.key === 'ArrowUp' || event.key === 'PageUp') {
      event.preventDefault();
      goTo(currentIndex - 1);
    }
  };

  return (
    <section className="reels-page" aria-label="Fil des vidéos pitch">
      <div className="reels-toolbar">
        <div className="reels-title-row">
          {onBack && <button className="reels-back" onClick={onBack} aria-label="Retour au catalogue"><ArrowLeft size={19} /></button>}
          <div><h2>Pitchs vidéo <span>{reels.length}</span></h2></div>
        </div>
        <div className="reels-filters">
          <select aria-label="Filtrer par région" value={filters.region || ''} onChange={(event) => onFilterChange({ ...filters, region: event.target.value })}>
            <option value="">Toutes les régions</option>
            {regions.map((region) => <option key={region} value={region}>{region}</option>)}
          </select>
          <select aria-label="Filtrer par secteur" value={filters.sector || ''} onChange={(event) => onFilterChange({ ...filters, sector: event.target.value })}>
            <option value="">Tous les secteurs</option>
            {sectors.map((sector) => <option key={sector} value={sector}>{sector}</option>)}
          </select>
        </div>
      </div>

      {reels.length === 0 ? (
        <div className="reels-empty"><p>Aucune vidéo ne correspond à vos filtres.</p><button onClick={() => onFilterChange({ ...filters, region: '', sector: '' })}>Effacer les filtres</button></div>
      ) : (
        <div className="reels-shell">
          <div className="reels-scroller" ref={scrollerRef} onScroll={handleScroll} onKeyDown={handleKeyDown} tabIndex={0} aria-label="Défiler les vidéos verticalement">
            {reels.map((reel, index) => {
              const isResource = reel.title.startsWith('Ressource pitch');
              const isActive = index === currentIndex;
              return (
                <article className="reel-slide" key={reel.id} aria-label={labelFor(reel)}>
                  <div className="reel-stage">
                    <div className="reel-screen">
                      <video
                        ref={(node) => { if (node) videoRefs.current.set(index, node); else videoRefs.current.delete(index); }}
                        src={reel.video_url}
                        playsInline
                        loop
                        muted={isMuted}
                        preload={Math.abs(index - currentIndex) <= 1 ? 'auto' : 'metadata'}
                        onClick={togglePlay}
                        onTimeUpdate={(event) => { if (isActive && event.currentTarget.duration) setProgress(event.currentTarget.currentTime / event.currentTarget.duration * 100); }}
                        className="reel-video"
                        aria-label={reel.title}
                      />
                      <div className="reel-gradient" aria-hidden="true" />
                      <div className="reel-top-badges"><span>REELS</span><span>{index + 1} / {reels.length}</span></div>
                      {isActive && !isPlaying && <button className="reel-play-cover" onClick={togglePlay} aria-label="Lire la vidéo"><Play size={34} fill="currentColor" /></button>}
                      <div className="reel-action-stack">
                        <button onClick={togglePlay} aria-label={isPlaying && isActive ? 'Mettre en pause' : 'Lire'}>{isPlaying && isActive ? <Pause size={21} /> : <Play size={21} />}</button>
                        <button onClick={toggleMute} aria-label={isMuted ? 'Activer le son' : 'Couper le son'}>{isMuted ? <VolumeX size={21} /> : <Volume2 size={21} />}</button>
                        <button onClick={() => setShowTranscript((open) => !open)} aria-label="Afficher la transcription" aria-expanded={isActive && showTranscript}><FileText size={21} /></button>
                      </div>
                      {isActive && showTranscript && <div className="reel-transcript"><div><strong>Transcription</strong><button onClick={() => setShowTranscript(false)} aria-label="Fermer la transcription">×</button></div><p>{reel.transcript || 'Aucune transcription disponible pour cette vidéo.'}</p></div>}
                      <div className="reel-overlay-info">
                        <span className="reel-kind">{isResource ? 'RESSOURCE PITCH' : 'PITCH PROJET'}</span>
                        <h3>{labelFor(reel)}</h3>
                        <button className="reel-project-button" onClick={() => onSelectProject(reel.project_id)}>Voir le projet <ChevronRight size={16} /></button>
                      </div>
                      <div className="reel-progress" aria-hidden="true"><span style={{ width: isActive ? progress + '%' : '0%' }} /></div>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
          <div className="reels-navigation" aria-label="Navigation des vidéos">
            <button onClick={() => goTo(currentIndex - 1)} disabled={currentIndex === 0} aria-label="Vidéo précédente"><ChevronUp size={21} /></button>
            <div className="reel-dots">{reels.map((reel, index) => <button key={reel.id} className={index === currentIndex ? 'active' : ''} onClick={() => goTo(index)} aria-label={'Voir la vidéo ' + (index + 1)} aria-current={index === currentIndex ? 'true' : undefined} />)}</div>
            <button onClick={() => goTo(currentIndex + 1)} disabled={currentIndex === reels.length - 1} aria-label="Vidéo suivante"><ChevronDown size={21} /></button>
          </div>
        </div>
      )}
    </section>
  );
}
