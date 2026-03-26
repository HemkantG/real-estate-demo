'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  ArrowLeft, Building2, MapPin, Banknote, Home, Layers, Shield,
  ChevronDown, ChevronUp, Star, Check,
} from 'lucide-react';
import Link from 'next/link';
import { getProjects, getProject } from '../../lib/api';

const PLACEHOLDER_IMAGES = [
  'https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?w=800&h=500&fit=crop',
  'https://images.unsplash.com/photo-1512917774080-9991f1c4c750?w=800&h=500&fit=crop',
  'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=800&h=500&fit=crop',
];

function formatPrice(val) {
  if (!val) return '—';
  return val >= 1000 ? `AED ${(val / 1000).toFixed(1)}M` : `AED ${val}K`;
}

export default function PropertiesPage() {
  const [projects, setProjects] = useState([]);
  const [expandedId, setExpandedId] = useState(null);
  const [details, setDetails] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getProjects()
      .then((data) => { setProjects(data); setLoading(false); })
      .catch(() => setLoading(false));
  }, []);

  const toggleExpand = async (id) => {
    if (expandedId === id) {
      setExpandedId(null);
      return;
    }
    setExpandedId(id);
    if (!details[id]) {
      try {
        const d = await getProject(id);
        setDetails((prev) => ({ ...prev, [id]: d }));
      } catch { /* ignore */ }
    }
  };

  return (
    <div className="min-h-screen bg-[#08080c] p-6 md:p-10">
      {/* Ambient glow */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[500px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.03)_0%,transparent_70%)]" />
      </div>

      <div className="max-w-7xl mx-auto relative">
        {/* Header */}
        <div className="flex items-center justify-between mb-14">
          <div className="flex items-center gap-5">
            <Link href="/" className="p-2.5 glass hover:border-[#c6a55a]/12 transition-all duration-500">
              <ArrowLeft className="w-5 h-5 text-white/50" strokeWidth={1.5} />
            </Link>
            <div>
              <h1 className="font-editorial text-4xl font-light text-white/90 tracking-tight">
                The <span className="text-gradient-gold italic">Collection</span>
              </h1>
              <p className="text-white/45 text-sm mt-2 font-normal tracking-wide">
                {projects.length} development{projects.length !== 1 ? 's' : ''} across Dubai
              </p>
            </div>
          </div>
          <Link
            href="/dashboard"
            className="px-6 py-3 glass text-[10px] tracking-luxe uppercase text-white/50 hover:text-[#c6a55a] hover:border-[#c6a55a]/12 transition-all duration-500 font-accent"
          >
            Dashboard
          </Link>
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-32">
            <div className="w-8 h-8 border border-[#c6a55a]/30 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : projects.length === 0 ? (
          <div className="text-center py-32 text-white/40 font-normal tracking-wide">No properties found</div>
        ) : (
          <div className="space-y-8">
            {projects.map((project, idx) => {
              const isExpanded = expandedId === project.id;
              const detail = details[project.id];

              return (
                <motion.div
                  key={project.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.08 }}
                  className="luxury-card rounded-none overflow-hidden border border-white/[0.03] hover:border-[#c6a55a]/8 bg-[#101014] transition-all duration-700"
                >
                  {/* Card header */}
                  <div className="flex flex-col lg:flex-row">
                    {/* Image */}
                    <div className="relative w-full lg:w-72 h-52 lg:h-auto flex-shrink-0">
                      <img
                        src={PLACEHOLDER_IMAGES[idx % 3]}
                        alt={project.name}
                        className="w-full h-full object-cover"
                      />
                      <div className="absolute inset-0 bg-gradient-to-r from-transparent to-[#101014]/70 hidden lg:block" />
                      <div className="absolute top-3 left-3 px-3 py-1.5 bg-black/40 backdrop-blur-md border border-white/[0.05] text-[9px] tracking-luxe uppercase text-[#c6a55a]/70 font-accent">
                        {project.status === 'active' ? '● Active' : project.status}
                      </div>
                    </div>

                    {/* Info */}
                    <div className="flex-1 p-7">
                      <div className="flex items-start justify-between">
                        <div>
                          <h2 className="font-editorial text-2xl font-light text-white/90 tracking-tight">{project.name}</h2>
                          <p className="text-white/50 text-sm mt-1.5 font-normal tracking-wide">{project.tagline}</p>
                        </div>
                        <button
                          onClick={() => toggleExpand(project.id)}
                          className="p-2.5 glass hover:border-[#c6a55a]/12 transition-all duration-500"
                        >
                          {isExpanded ? (
                            <ChevronUp className="w-4 h-4 text-[#c6a55a]/50" strokeWidth={1.5} />
                          ) : (
                            <ChevronDown className="w-4 h-4 text-white/45" strokeWidth={1.5} />
                          )}
                        </button>
                      </div>

                      <div className="flex flex-wrap gap-5 mt-5 text-sm">
                        <div className="flex items-center gap-1.5 text-white/55">
                          <MapPin className="w-3.5 h-3.5 text-[#c6a55a]/50" strokeWidth={1.5} />
                          <span className="font-normal tracking-wide">{project.address}, {project.city}</span>
                        </div>
                        <div className="flex items-center gap-1.5 text-white/55">
                          <Building2 className="w-3.5 h-3.5 text-[#c6a55a]/50" strokeWidth={1.5} />
                          <span className="font-normal tracking-wide">{project.developer}</span>
                        </div>
                        {project.rera_number && (
                          <div className="flex items-center gap-1.5 text-white/55">
                            <Shield className="w-3.5 h-3.5 text-[#c6a55a]/50" strokeWidth={1.5} />
                            <span className="font-normal tracking-wide">RERA: {project.rera_number}</span>
                          </div>
                        )}
                      </div>

                      <div className="flex flex-wrap gap-4 mt-6">
                        <div className="px-5 py-3 bg-white/[0.015] border border-white/[0.03]">
                          <p className="text-[9px] tracking-luxe uppercase text-white/40 font-accent">Price Range</p>
                          <p className="text-sm font-semibold text-[#c6a55a] mt-1 tracking-wide">
                            {formatPrice(project.price_min)} – {formatPrice(project.price_max)}
                          </p>
                        </div>
                        <div className="px-5 py-3 bg-white/[0.015] border border-white/[0.03]">
                          <p className="text-[9px] tracking-luxe uppercase text-white/40 font-accent">Total Units</p>
                          <p className="text-sm font-semibold text-white/80 mt-1">{project.total_units || '—'}</p>
                        </div>
                        <div className="px-5 py-3 bg-white/[0.015] border border-white/[0.03]">
                          <p className="text-[9px] tracking-luxe uppercase text-white/40 font-accent">Available</p>
                          <p className="text-sm font-semibold text-emerald-400/80 mt-1">{project.available_units ?? '—'}</p>
                        </div>
                        {project.possession_date && (
                          <div className="px-5 py-3 bg-white/[0.015] border border-white/[0.03]">
                            <p className="text-[9px] tracking-luxe uppercase text-white/40 font-accent">Possession</p>
                            <p className="text-sm font-semibold text-white/80 mt-1">{project.possession_date}</p>
                          </div>
                        )}
                      </div>

                      {/* Highlights */}
                      {project.highlights?.length > 0 && (
                        <div className="flex flex-wrap gap-2 mt-6">
                          {project.highlights.slice(0, 5).map((h, i) => (
                            <span key={i} className="px-3 py-1 border border-[#c6a55a]/12 text-[#c6a55a]/70 text-[10px] tracking-wider uppercase font-accent">
                              {h}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Expanded detail */}
                  {isExpanded && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      className="border-t border-white/[0.03] p-7"
                    >
                      {!detail ? (
                        <div className="flex items-center justify-center py-8">
                          <div className="w-6 h-6 border border-[#c6a55a]/30 border-t-transparent rounded-full animate-spin" />
                        </div>
                      ) : (
                        <div className="grid lg:grid-cols-2 gap-8">
                          {/* Unit type summary */}
                          <div>
                            <h3 className="text-sm font-editorial font-light text-white/80 mb-5 flex items-center gap-2 tracking-wide">
                              <Layers className="w-4 h-4 text-[#c6a55a]/50" strokeWidth={1.5} />
                              Unit Types
                            </h3>
                            <div className="space-y-2">
                              {Object.entries(detail.unit_type_summary || {}).map(([type, info]) => (
                                <div key={type} className="flex items-center justify-between p-4 bg-white/[0.015] border border-white/[0.03] hover:border-[#c6a55a]/8 transition-all duration-500">
                                  <div>
                                    <p className="text-sm font-normal text-white/80 tracking-wide">{type}</p>
                                    <p className="text-[10px] text-white/45 mt-0.5 font-normal tracking-wide">
                                      {info.area_min && info.area_max
                                        ? `${info.area_min}–${info.area_max} sqft`
                                        : '—'}
                                    </p>
                                  </div>
                                  <div className="text-right">
                                    <p className="text-sm text-[#c6a55a] tracking-wide">
                                      {formatPrice(info.price_min)} – {formatPrice(info.price_max)}
                                    </p>
                                    <p className="text-[10px] text-white/45 mt-0.5 font-normal tracking-wide">
                                      {info.available}/{info.count} available
                                    </p>
                                  </div>
                                </div>
                              ))}
                            </div>
                          </div>

                          {/* Amenities */}
                          <div>
                            <h3 className="text-sm font-editorial font-light text-white/80 mb-5 flex items-center gap-2 tracking-wide">
                              <Star className="w-4 h-4 text-[#c6a55a]/50" strokeWidth={1.5} />
                              Amenities
                            </h3>
                            <div className="flex flex-wrap gap-2">
                              {(detail.amenities || []).map((a, i) => (
                                <span key={i} className="flex items-center gap-1.5 px-3 py-1.5 bg-white/[0.015] border border-white/[0.03] text-xs text-white/60 font-normal tracking-wide">
                                  <Check className="w-3 h-3 text-emerald-400/60" strokeWidth={1.5} />
                                  {a.name}
                                </span>
                              ))}
                            </div>

                            {detail.description && (
                              <div className="mt-6">
                                <h3 className="text-sm font-editorial font-light text-white/80 mb-3 tracking-wide">About</h3>
                                <p className="text-xs text-white/50 leading-relaxed font-normal tracking-wide">{detail.description}</p>
                              </div>
                            )}
                          </div>
                        </div>
                      )}
                    </motion.div>
                  )}
                </motion.div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
