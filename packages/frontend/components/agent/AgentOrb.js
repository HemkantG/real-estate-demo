'use client';

import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';

export default function AgentOrb({ onClick, isConnected }) {
  return (
    <button
      onClick={onClick}
      className="relative group"
      aria-label="Open AI Agent"
    >
      {/* Outer pulse rings — refined */}
      <div className="absolute inset-0 rounded-full animate-pulse-ring bg-[#c6a55a]/10" />
      <div className="absolute -inset-3 rounded-full animate-pulse-ring bg-[#c6a55a]/5" style={{ animationDelay: '0.7s' }} />

      {/* Main orb — premium gradient */}
      <motion.div
        whileHover={{ scale: 1.08 }}
        whileTap={{ scale: 0.95 }}
        className="relative w-16 h-16 rounded-full flex items-center justify-center animate-orb-breathe cursor-pointer"
        style={{
          background: 'linear-gradient(135deg, #d4be7e 0%, #c6a55a 40%, #8a7244 100%)',
          boxShadow: '0 10px 40px -10px rgba(198,165,90,0.4), 0 0 20px rgba(198,165,90,0.1)',
        }}
      >
        {/* Inner glow — refined */}
        <div className="absolute inset-1 rounded-full bg-gradient-to-br from-[#e0cc91]/30 to-transparent" />

        {/* Icon */}
        <Sparkles className="w-6 h-6 text-[#08080c] relative z-10" strokeWidth={1.5} />

        {/* Connection indicator */}
        {isConnected && (
          <div className="absolute -top-0.5 -right-0.5 w-3.5 h-3.5 rounded-full bg-emerald-400 border-2 border-[#08080c]" />
        )}
      </motion.div>

      {/* Label — premium styling */}
      <motion.div
        initial={{ opacity: 0, x: 10 }}
        animate={{ opacity: 1, x: 0 }}
        className="absolute right-full mr-4 top-1/2 -translate-y-1/2 whitespace-nowrap"
      >
        <div className="glass-gold px-5 py-3 rounded-none" style={{ boxShadow: '0 15px 40px -10px rgba(0,0,0,0.5)' }}>
          <p className="text-sm font-light text-[#e0cc91] tracking-wide">Speak with Nadia</p>
          <p className="text-[9px] text-white/40 mt-1 font-accent tracking-wider">AI PROPERTY CONCIERGE</p>
        </div>
      </motion.div>
    </button>
  );
}
