'use client';

import { motion } from 'framer-motion';
import { useEffect, useState } from 'react';
import { MapPin, Building2, Banknote } from 'lucide-react';
import { getProjects } from '../../lib/api';

const PLACEHOLDER_IMAGES = [
  'https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=600&h=400&fit=crop',
  'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=600&h=400&fit=crop',
  'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=600&h=400&fit=crop',
];

export default function FeaturedProperties() {
  const [projects, setProjects] = useState([]);

  useEffect(() => {
    getProjects()
      .then(setProjects)
      .catch(() => setProjects([]));
  }, []);

  return (
    <section id="properties" className="relative z-10 py-32 md:py-40 px-8">
      {/* Ambient background glow */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[400px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.03)_0%,transparent_70%)] pointer-events-none" />

      <div className="max-w-7xl mx-auto relative">
        {/* Section header — editorial style */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-24"
        >
          <div className="flex items-center justify-center gap-4 mb-6">
            <div className="w-8 h-px bg-gradient-to-r from-transparent to-[#c6a55a]/25" />
            <p className="font-accent text-[10px] tracking-luxe uppercase text-[#c6a55a]/70">The Collection</p>
            <div className="w-8 h-px bg-gradient-to-l from-transparent to-[#c6a55a]/25" />
          </div>
          <h2 className="font-editorial text-5xl md:text-6xl font-light mb-6 tracking-tight">
            <span className="text-white/90">Featured</span>{' '}
            <span className="text-gradient-gold italic">Residences</span>
          </h2>
          <p className="text-white/50 text-base max-w-md mx-auto font-normal leading-relaxed tracking-wide">
            Curated developments in Dubai's most distinguished addresses
          </p>
        </motion.div>

        {/* Property cards — luxury treatment */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-10">
          {(projects.length > 0 ? projects : [1, 2, 3]).map((project, idx) => (
            <motion.div
              key={project?.id || idx}
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.2, duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
              className="group cursor-pointer"
            >
              <div className="luxury-card rounded-none overflow-hidden border border-white/[0.04] hover:border-[#c6a55a]/12 bg-[#101014]">
                {/* Image with elegant overlay */}
                <div className="relative h-72 overflow-hidden">
                  <img
                    src={PLACEHOLDER_IMAGES[idx % 3]}
                    alt={project?.name || 'Property'}
                    className="w-full h-full object-cover transform group-hover:scale-[1.05] transition-transform duration-[2s] ease-out"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-[#101014] via-[#101014]/20 to-transparent" />
                  {/* Corner accent line */}
                  <div className="absolute top-0 left-0 w-16 h-px bg-gradient-to-r from-[#c6a55a]/30 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-700" />
                  <div className="absolute top-0 left-0 w-px h-16 bg-gradient-to-b from-[#c6a55a]/30 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-700" />
                  {project?.total_units && (
                    <div className="absolute top-5 right-5 px-3 py-1.5 bg-black/50 backdrop-blur-md border border-white/[0.06] text-[9px] tracking-luxe uppercase text-[#c6a55a]/80 font-accent">
                      {project.total_units} Units
                    </div>
                  )}
                </div>

                {/* Content — more refined spacing */}
                <div className="p-7">
                  <h3 className="font-editorial text-2xl font-light text-white/90 mb-2 group-hover:text-[#e0cc91] transition-colors duration-700 tracking-tight">
                    {project?.name || 'Loading...'}
                  </h3>

                  <div className="flex items-center gap-2 text-white/50 text-sm mb-6">
                    <MapPin className="w-3.5 h-3.5 text-[#c6a55a]/50" />
                    <span className="font-light tracking-wide">{project?.location || 'Dubai'}, {project?.city || ''}</span>
                  </div>

                  {project?.type_summary && (
                    <div className="flex flex-wrap gap-2 mb-6">
                      {Object.entries(project.type_summary).slice(0, 3).map(([type, info]) => (
                        <span
                          key={type}
                          className="px-3 py-1 border border-[#c6a55a]/12 text-[#c6a55a]/70 text-[10px] tracking-wider uppercase font-accent"
                        >
                          {type}
                        </span>
                      ))}
                    </div>
                  )}

                  <div className="flex items-center justify-between pt-6 border-t border-white/[0.04]">
                    <div className="flex items-center gap-2">
                      <Banknote className="w-4 h-4 text-[#c6a55a]/40" />
                      <span className="text-[#c6a55a] font-semibold text-sm tracking-wide">
                        {project?.price_range || '—'}
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Building2 className="w-3.5 h-3.5 text-white/25" />
                      <span className="text-white/45 text-xs font-light tracking-wide">
                        {project?.developer || '—'}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
