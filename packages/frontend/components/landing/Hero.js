'use client';

import { motion } from 'framer-motion';
import { ArrowDown } from 'lucide-react';

export default function Hero({ onStartChat }) {
  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden hero-grain">
      {/* Cinematic background image with ken-burns */}
      <div className="absolute inset-0 z-0">
        <div
          className="absolute inset-0 animate-ken-burns"
          style={{
            backgroundImage: 'url(https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=1920&q=80)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
          }}
        />
        {/* Cinematic dark overlays — layered for depth */}
        <div className="absolute inset-0 bg-gradient-to-b from-[#08080c]/80 via-[#08080c]/50 to-[#08080c]" />
        <div className="absolute inset-0 bg-gradient-to-r from-[#08080c]/40 via-transparent to-[#08080c]/40" />
        {/* Premium gold vignette */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[1000px] h-[500px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.06)_0%,transparent_70%)]" />
        <div className="absolute bottom-0 left-0 right-0 h-40 bg-gradient-to-t from-[#08080c] to-transparent" />
      </div>

      <div className="relative z-10 text-center px-6 max-w-5xl mx-auto">
        {/* Ornamental diamond accent */}
        <motion.div
          initial={{ opacity: 0, scale: 0 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.2, duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
          className="flex items-center justify-center gap-4 mb-10"
        >
          <div className="w-12 h-px bg-gradient-to-r from-transparent to-[#c6a55a]/30" />
          <div className="w-2 h-2 rotate-45 bg-[#c6a55a]/50" />
          <div className="w-12 h-px bg-gradient-to-l from-transparent to-[#c6a55a]/30" />
        </motion.div>

        {/* Overline — using accent font */}
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="font-accent text-[11px] tracking-luxe uppercase text-[#c6a55a]/80 font-medium mb-8"
        >
          The Art of Exceptional Living
        </motion.p>

        {/* Main heading — editorial typography with staggered reveal */}
        <motion.h1
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6, duration: 1.2, ease: [0.16, 1, 0.3, 1] }}
          className="font-editorial text-6xl md:text-8xl lg:text-[7rem] font-light leading-[0.9] mb-10 tracking-tight"
        >
          <span className="text-white/95">Where</span>
          <br />
          <span className="text-gradient-gold italic font-normal">Lifestyle</span>
          <br />
          <span className="text-white/95">Meets Home</span>
        </motion.h1>

        {/* Thin gold line below heading */}
        <motion.div
          initial={{ scaleX: 0 }}
          animate={{ scaleX: 1 }}
          transition={{ delay: 1, duration: 1.2, ease: [0.16, 1, 0.3, 1] }}
          className="mx-auto w-20 h-px bg-gradient-to-r from-transparent via-[#c6a55a]/40 to-transparent mb-10"
        />

        {/* Subheading — refined & elegant */}
        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1.1 }}
          className="text-white/50 text-base md:text-lg max-w-lg mx-auto mb-16 leading-relaxed font-normal tracking-wide"
        >
          Share your passions, your rhythm, what moves you.
          Our AI concierge matches residences to{' '}
          <span className="text-[#d4be7e] font-medium italic">who you are</span>.
        </motion.p>

        {/* CTA Buttons — premium */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1.3 }}
          className="flex flex-col sm:flex-row items-center justify-center gap-6"
        >
          <button
            onClick={onStartChat}
            className="btn-gold rounded-none group"
          >
            <span className="relative z-10 flex items-center gap-3">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
              </svg>
              Begin Your Journey
            </span>
          </button>

          <a
            href="#properties"
            className="btn-outline-gold rounded-none"
          >
            View Collection
          </a>
        </motion.div>

        {/* Stats row — more editorial */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.8 }}
          className="mt-28 grid grid-cols-3 gap-12 max-w-lg mx-auto"
        >
          {[
            { value: '3', label: 'Premier Developments' },
            { value: '480+', label: 'Luxury Residences' },
            { value: '∞', label: 'Lifestyle Possibilities' },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <p className="text-3xl md:text-4xl font-editorial font-light text-gradient-gold tracking-tight">{stat.value}</p>
              <p className="text-[9px] tracking-luxe uppercase text-white/40 mt-3 font-accent">{stat.label}</p>
            </div>
          ))}
        </motion.div>

        {/* Scroll indicator — minimal */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 2.2 }}
          className="absolute bottom-12 left-1/2 -translate-x-1/2"
        >
          <motion.div
            animate={{ y: [0, 8, 0] }}
            transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
            className="flex flex-col items-center gap-3"
          >
            <span className="text-[8px] tracking-luxe uppercase text-white/30 font-accent">Discover</span>
            <div className="w-px h-8 bg-gradient-to-b from-[#c6a55a]/20 to-transparent" />
          </motion.div>
        </motion.div>
      </div>
    </section>
  );
}
