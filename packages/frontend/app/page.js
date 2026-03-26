'use client';

import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import Link from 'next/link';
import Hero from '../components/landing/Hero';
import FeaturedProperties from '../components/landing/FeaturedProperties';
import HowItWorks from '../components/landing/HowItWorks';
import AgentWidget from '../components/agent/AgentWidget';

export default function HomePage() {
  const [showAgent, setShowAgent] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40);
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <main className="relative">
      {/* Ambient background — subtle warmth */}
      <div className="fixed inset-0 pointer-events-none z-0">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1400px] h-[700px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.04)_0%,transparent_70%)]" />
        <div className="absolute bottom-0 right-0 w-[900px] h-[900px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.02)_0%,transparent_60%)]" />
      </div>

      {/* Navigation — ultra-minimal luxury */}
      <nav className={`fixed top-0 left-0 right-0 z-50 transition-all duration-1000 ${
        scrolled
          ? 'bg-[#08080c]/85 backdrop-blur-2xl border-b border-white/[0.03] py-4'
          : 'bg-transparent py-7'
      }`}>
        <div className="max-w-7xl mx-auto px-10 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 rotate-45 bg-[#c6a55a]/60" />
            <span className="font-accent text-[15px] tracking-[0.15em] uppercase text-white/90">
              Luxe<span className="text-[#c6a55a]">Estates</span>
            </span>
          </Link>

          <div className="hidden md:flex items-center gap-12">
            <Link
              href="/properties"
              className="text-[11px] tracking-luxe uppercase text-white/55 hover:text-[#c6a55a] transition-colors duration-500 font-accent"
            >
              Collection
            </Link>
            <Link
              href="/appointments"
              className="text-[11px] tracking-luxe uppercase text-white/55 hover:text-[#c6a55a] transition-colors duration-500 font-accent"
            >
              Appointments
            </Link>
            <Link
              href="/dashboard"
              className="text-[11px] tracking-luxe uppercase text-white/55 hover:text-[#c6a55a] transition-colors duration-500 font-accent"
            >
              Dashboard
            </Link>
          </div>

          <button
            onClick={() => setShowAgent(true)}
            className="hidden md:flex items-center gap-3 text-[11px] tracking-luxe uppercase px-7 py-3 border border-[#c6a55a]/20 text-[#c6a55a] hover:border-[#c6a55a]/45 hover:bg-[#c6a55a]/[0.05] transition-all duration-700 rounded-none font-accent"
          >
            <div className="w-1 h-1 rounded-full bg-[#c6a55a] animate-pulse" />
            Speak with Nadia
          </button>
        </div>
      </nav>

      {/* Page Sections */}
      <Hero onStartChat={() => setShowAgent(true)} />

      {/* Ornamental divider */}
      <div className="relative z-10 py-2">
        <div className="flex items-center justify-center gap-4">
          <div className="flex-1 max-w-xs h-px bg-gradient-to-r from-transparent to-[#c6a55a]/10" />
          <div className="w-1.5 h-1.5 rotate-45 border border-[#c6a55a]/20" />
          <div className="flex-1 max-w-xs h-px bg-gradient-to-l from-transparent to-[#c6a55a]/10" />
        </div>
      </div>

      <FeaturedProperties />

      {/* Ornamental divider */}
      <div className="relative z-10 py-2">
        <div className="flex items-center justify-center gap-4">
          <div className="flex-1 max-w-xs h-px bg-gradient-to-r from-transparent to-[#c6a55a]/10" />
          <div className="w-1.5 h-1.5 rotate-45 border border-[#c6a55a]/20" />
          <div className="flex-1 max-w-xs h-px bg-gradient-to-l from-transparent to-[#c6a55a]/10" />
        </div>
      </div>

      <HowItWorks />

      {/* Footer — refined luxury */}
      <footer className="relative z-10 border-t border-white/[0.03] py-20 px-10">
        <div className="max-w-7xl mx-auto">
          <div className="flex flex-col md:flex-row items-center justify-between gap-10">
            <div className="text-center md:text-left">
              <div className="flex items-center gap-2 justify-center md:justify-start mb-3">
                <div className="w-1.5 h-1.5 rotate-45 bg-[#c6a55a]/50" />
                <span className="font-accent text-lg tracking-[0.15em] uppercase text-white/80">
                  Luxe<span className="text-[#c6a55a]">Estates</span>
                </span>
              </div>
              <p className="text-white/35 text-[10px] tracking-luxe uppercase font-accent">
                The Art of Exceptional Living
              </p>
            </div>
            <div className="flex items-center gap-10">
              <Link href="/properties" className="text-[10px] tracking-luxe uppercase text-white/45 hover:text-[#c6a55a] transition-colors font-accent">
                Collection
              </Link>
              <Link href="/appointments" className="text-[10px] tracking-luxe uppercase text-white/45 hover:text-[#c6a55a] transition-colors font-accent">
                Appointments
              </Link>
              <Link href="/dashboard" className="text-[10px] tracking-luxe uppercase text-white/45 hover:text-[#c6a55a] transition-colors font-accent">
                Dashboard
              </Link>
            </div>
          </div>
          <div className="flex items-center justify-center gap-4 mt-10 mb-8">
            <div className="flex-1 max-w-[200px] h-px bg-gradient-to-r from-transparent to-[#c6a55a]/8" />
            <div className="w-1 h-1 rotate-45 border border-[#c6a55a]/15" />
            <div className="flex-1 max-w-[200px] h-px bg-gradient-to-l from-transparent to-[#c6a55a]/8" />
          </div>
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-white/35 text-[10px] tracking-wider">
              © {new Date().getFullYear()} LuxeEstates — Powered by LangGraph + Llama
            </p>
            <p className="text-white/25 text-[10px] tracking-luxe uppercase font-accent">
              Exhibition Demo · AI Property Concierge
            </p>
          </div>
        </div>
      </footer>

      {/* Floating Agent Widget */}
      <AgentWidget isOpen={showAgent} onToggle={() => setShowAgent(!showAgent)} />
    </main>
  );
}
