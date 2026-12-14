import React from 'react';
import { Filter, RotateCcw, ChevronDown, Sparkles } from 'lucide-react';

export default function FilterBar({ 
  filters, 
  onFilterChange, 
  onReset 
}) {
  const quickFilters = [
    { label: 'AgriTech Fès-Meknès', region: 'Fès-Meknès', sector: 'AgriTech' },
    { label: 'Énergies Vertes', region: '', sector: 'Énergies Vertes' },
    { label: 'Souss-Massa Bio', region: 'Souss-Massa', sector: 'Traçabilité Bio & Export' },
    { label: 'Logistique Casablanca', region: 'Casablanca-Settat', sector: 'Logistique Pharma & Santé' }
  ];

  return (
    <div className="bg-white rounded-3xl border border-slate-200/90 p-6 shadow-sm space-y-4">
      {/* Title & Reset */}
      <div className="flex items-center justify-between pb-3 border-b border-slate-100">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-emerald-700" />
          <h3 className="text-xs font-black uppercase tracking-wider text-slate-800">
            Critères Régionaux & Investissement
          </h3>
        </div>

        <button
          onClick={onReset}
          className="text-xs font-bold text-emerald-700 hover:text-emerald-800 hover:underline flex items-center gap-1 cursor-pointer"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Réinitialiser tous les filtres</span>
        </button>
      </div>

      {/* 4 Main Dropdowns */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        {/* Dropdown 1: Région */}
        <div>
          <label className="block text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-1">
            Région du Royaume
          </label>
          <div className="relative">
            <select
              value={filters.region}
              onChange={(e) => onFilterChange({ ...filters, region: e.target.value })}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 text-xs font-bold text-slate-900 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500"
            >
              <option value="">Toutes les régions (12 Régions)</option>
              <option value="Fès-Meknès">Fès-Meknès (Par défaut)</option>
              <option value="Casablanca-Settat">Casablanca-Settat</option>
              <option value="Souss-Massa">Souss-Massa</option>
              <option value="Drâa-Tafilalet">Drâa-Tafilalet</option>
              <option value="Rabat-Salé-Kénitra">Rabat-Salé-Kénitra</option>
              <option value="Tanger-Tétouan-Al Hoceïma">Tanger-Tétouan-Al Hoceïma</option>
              <option value="Marrakech-Safi">Marrakech-Safi</option>
              <option value="Oriental">Oriental</option>
            </select>
            <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-3 pointer-events-none" />
          </div>
        </div>

        {/* Dropdown 2: Secteur */}
        <div>
          <label className="block text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-1">
            Secteur Stratégique
          </label>
          <div className="relative">
            <select
              value={filters.sector}
              onChange={(e) => onFilterChange({ ...filters, sector: e.target.value })}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 text-xs font-bold text-slate-900 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500"
            >
              <option value="">Tous les secteurs</option>
              <option value="AgriTech">AgriTech • Eau & Climat</option>
              <option value="Énergies Vertes">Énergies Vertes / Solaire</option>
              <option value="Traçabilité Bio & Export">GreenTech & Bio</option>
              <option value="Logistique Pharma & Santé">Logistique & Santé</option>
              <option value="Fintech">Fintech & Paiement MRE</option>
            </select>
            <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-3 pointer-events-none" />
          </div>
        </div>

        {/* Dropdown 3: Stade */}
        <div>
          <label className="block text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-1">
            Stade de Maturité
          </label>
          <div className="relative">
            <select
              value={filters.stage}
              onChange={(e) => onFilterChange({ ...filters, stage: e.target.value })}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 text-xs font-bold text-slate-900 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500"
            >
              <option value="">Tous les stades</option>
              <option value="MVP Validé">MVP Validé (Traction active)</option>
              <option value="En Croissance">En Croissance</option>
              <option value="Prototype / MVP">Prototype / Pilote</option>
              <option value="Commercialisation">Commercialisation</option>
            </select>
            <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-3 pointer-events-none" />
          </div>
        </div>

        {/* Dropdown 4: Montant (DH) */}
        <div>
          <label className="block text-[11px] font-bold text-slate-500 uppercase tracking-wider mb-1">
            Montant Recherché (DH)
          </label>
          <div className="relative">
            <select
              value={filters.max_amount || ''}
              onChange={(e) => onFilterChange({ ...filters, max_amount: e.target.value ? parseFloat(e.target.value) : '' })}
              className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3.5 py-2.5 text-xs font-bold text-slate-900 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500"
            >
              <option value="">Tous les montants</option>
              <option value="1000000">Jusqu'à 1 000 000 DH</option>
              <option value="2000000">Jusqu'à 2 000 000 DH</option>
              <option value="5000000">Jusqu'à 5 000 000 DH</option>
            </select>
            <ChevronDown className="w-4 h-4 text-slate-400 absolute right-3 top-3 pointer-events-none" />
          </div>
        </div>
      </div>

      {/* Quick selection chips matching Screenshot 1 */}
      <div className="flex flex-wrap items-center gap-2 pt-2 text-xs">
        <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
          Sélection rapide :
        </span>
        {quickFilters.map((q, idx) => {
          const isActive = (filters.region === q.region || (!q.region && !filters.region)) && filters.sector === q.sector;
          return (
            <button
              key={idx}
              onClick={() => onFilterChange({ ...filters, region: q.region, sector: q.sector })}
              className={`px-3 py-1 rounded-full text-xs font-bold transition cursor-pointer border ${
                isActive 
                  ? 'bg-emerald-800 text-white border-emerald-900 shadow-xs'
                  : 'bg-slate-100 hover:bg-slate-200 text-slate-700 border-slate-200'
              }`}
            >
              {q.label}
            </button>
          );
        })}
      </div>
    </div>
  );
}
