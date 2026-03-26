'use client';

import { motion } from 'framer-motion';
import { MapPin, Banknote, Star, Trophy, ArrowRight, Navigation } from 'lucide-react';

const IMAGES = [
  'https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=400&h=250&fit=crop',
  'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=400&h=250&fit=crop',
  'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=400&h=250&fit=crop',
];

export default function PropertyCards({ properties }) {
  if (!properties || properties.length === 0) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-3"
    >
      <div className="flex items-center gap-2 px-1">
        <Trophy className="w-4 h-4 text-[#c6a55a]" strokeWidth={1.5} />
        <p className="text-[10px] font-accent text-[#c6a55a] tracking-luxe uppercase">Curated for You</p>
      </div>

      <div className="space-y-3">
        {properties.slice(0, 3).map((prop, i) => (
          <motion.div
            key={prop.project_id || i}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.15 }}
            className="glass-gold rounded-none overflow-hidden group cursor-pointer hover:border-[#c6a55a]/20 transition-all duration-700"
          >
            {/* Mini image */}
            <div className="relative h-28 overflow-hidden">
              <img
                src={IMAGES[i % 3]}
                alt={prop.project_name || 'Property'}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-[1.5s] ease-out"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-[#08080c]/90 via-transparent to-transparent" />

              {/* Match score badge */}
              {prop.match_score && (
                <div className="absolute top-2.5 right-2.5 px-2.5 py-1 backdrop-blur-md flex items-center gap-1 rounded-sm" style={{ background: 'linear-gradient(135deg, #c6a55a, #a08842)' }}>
                  <Star className="w-3 h-3 text-[#08080c] fill-[#08080c]" />
                  <span className="text-xs font-bold text-[#08080c]">{prop.match_score}%</span>
                </div>
              )}

              <div className="absolute bottom-2.5 left-3">
                <h4 className="text-white font-editorial text-lg font-normal tracking-wide drop-shadow-lg">{prop.project_name}</h4>
                <div className="flex items-center gap-1 text-white/70 text-xs">
                  <MapPin className="w-3 h-3" strokeWidth={1.5} />
                  <span className="font-light">{prop.location}</span>
                </div>
              </div>
            </div>

            {/* Info */}
            <div className="p-3 space-y-2.5">
              {/* Matching reasons */}
              {prop.matching_reasons && prop.matching_reasons.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {prop.matching_reasons.slice(0, 3).map((reason, ri) => (
                    <span
                      key={ri}
                      className="px-2 py-[3px] bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-[10px] tracking-wide"
                    >
                      ✓ {reason}
                    </span>
                  ))}
                </div>
              )}

              {/* Project amenities (internal) */}
              {prop.amenities && prop.amenities.length > 0 && (
                <div>
                  <p className="text-[11px] text-white/70 uppercase tracking-[0.14em] font-accent mb-1.5">Project Amenities</p>
                  <div className="flex flex-wrap gap-1.5">
                    {prop.amenities.slice(0, 5).map((am, ai) => (
                      <span
                        key={ai}
                        className="px-2 py-[3px] bg-white/[0.05] border border-white/[0.1] text-white/65 text-[10px] tracking-wide"
                      >
                        {am.icon || '•'} {am.name}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Nearby amenities (external — proximity-matched) */}
              {prop.nearby_amenities && prop.nearby_amenities.length > 0 && (
                <div>
                  <p className="text-[9px] text-[#c6a55a]/50 uppercase tracking-[0.12em] font-accent mb-1 flex items-center gap-1">
                    <Navigation className="w-2.5 h-2.5" strokeWidth={1.5} />
                    Nearby
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {prop.nearby_amenities.slice(0, 4).map((am, ai) => (
                      <span
                        key={ai}
                        className="px-2 py-[3px] bg-[#c6a55a]/10 border border-[#c6a55a]/20 text-[#e0cc91] text-[10px] tracking-wide"
                      >
                        📍 {am.name} — {am.distance_km}km
                      </span>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex items-center justify-between pt-2.5 border-t border-white/[0.07]">
                <div className="flex items-center gap-1.5">
                  <Banknote className="w-4 h-4 text-[#c6a55a]" strokeWidth={1.5} />
                  <span className="text-[#e0cc91] font-semibold text-sm tracking-wide">
                    {prop.price_range || 'On request'}
                  </span>
                  {prop.over_budget && (
                    <span className="ml-1 px-1.5 py-0.5 bg-amber-500/15 border border-amber-500/25 text-amber-300 text-[9px] font-medium tracking-wider">
                      Above budget
                    </span>
                  )}
                </div>
                <ArrowRight className="w-4 h-4 text-white/30 group-hover:text-[#c6a55a] transition-colors duration-500" strokeWidth={1.5} />
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}
