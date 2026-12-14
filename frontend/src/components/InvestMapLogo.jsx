import React from 'react';

export default function InvestMapLogo({ 
  variant = 'light', // 'light' (dark text for light bg), 'dark' (white text for dark bg), 'icon'
  size = 'md',       // 'sm', 'md', 'lg'
  className = ''
}) {
  const isDarkBg = variant === 'dark';

  const iconSizes = {
    sm: 'w-7 h-7',
    md: 'w-9 h-9',
    lg: 'w-12 h-12'
  };

  const textSizes = {
    sm: 'text-lg',
    md: 'text-2xl',
    lg: 'text-3xl'
  };

  // SVG Pin Marker with 3 bar chart columns inside
  const PinIcon = ({ className: c = 'w-9 h-9' }) => (
    <svg 
      viewBox="0 0 100 120" 
      fill="none" 
      xmlns="http://www.w3.org/2000/svg" 
      className={`${c} shrink-0 drop-shadow-sm`}
    >
      {/* Outer Marker Pin */}
      <path 
        d="M50 114C50 114 90 76 90 46C90 23.9086 72.0914 6 50 6C27.9086 6 10 23.9086 10 46C10 76 50 114 50 114Z" 
        fill={isDarkBg ? "#10B981" : "#09332E"} 
      />
      {/* 3 Bar Chart Columns */}
      {/* Bar 1 (Left - Short - White) */}
      <rect 
        x="26" 
        y="50" 
        width="10" 
        height="18" 
        rx="4" 
        fill={isDarkBg ? "#09332E" : "#FFFFFF"} 
      />
      {/* Bar 2 (Middle - Medium - White) */}
      <rect 
        x="42" 
        y="38" 
        width="10" 
        height="30" 
        rx="4" 
        fill={isDarkBg ? "#09332E" : "#FFFFFF"} 
      />
      {/* Bar 3 (Right - Tall - Gold / Amber) */}
      <rect 
        x="58" 
        y="24" 
        width="10" 
        height="44" 
        rx="4" 
        fill="#F59E0B" 
      />
    </svg>
  );

  if (variant === 'icon') {
    return <PinIcon className={`${iconSizes[size] || 'w-9 h-9'} ${className}`} />;
  }

  return (
    <div className={`inline-flex items-center gap-2.5 select-none ${className}`}>
      <PinIcon className={iconSizes[size] || 'w-9 h-9'} />
      <span className={`font-black tracking-tight leading-none ${textSizes[size] || 'text-2xl'} flex items-center`}>
        <span className={isDarkBg ? "text-white" : "text-[#09332E]"}>Invest</span>
        <span className={isDarkBg ? "text-emerald-400" : "text-[#059669]"}>Map</span>
      </span>
    </div>
  );
}
