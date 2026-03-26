'use client';

import { motion } from 'framer-motion';
import { MessageSquare, Brain, Home, CalendarCheck } from 'lucide-react';

const steps = [
  {
    icon: MessageSquare,
    title: 'Converse',
    desc: 'Share your life with Nadia — your passions, daily rhythm, and aspirations. She listens, she understands.',
    num: '01',
  },
  {
    icon: Brain,
    title: 'Analyse',
    desc: 'AI maps your lifestyle onto proximity needs — courts, schools, nature retreats, worship spaces.',
    num: '02',
  },
  {
    icon: Home,
    title: 'Curate',
    desc: 'Residences scored by deep lifestyle alignment, not merely floor plans and price brackets.',
    num: '03',
  },
  {
    icon: CalendarCheck,
    title: 'Experience',
    desc: 'Arrange a private viewing with a dedicated consultant — all within the conversation.',
    num: '04',
  },
];

export default function HowItWorks() {
  return (
    <section className="relative z-10 py-32 md:py-40 px-8">
      {/* Subtle ambient glow */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[600px] h-[300px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.025)_0%,transparent_70%)] pointer-events-none" />

      <div className="max-w-6xl mx-auto relative">
        {/* Section header — editorial */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-24"
        >
          <div className="flex items-center justify-center gap-4 mb-6">
            <div className="w-8 h-px bg-gradient-to-r from-transparent to-[#c6a55a]/25" />
            <p className="font-accent text-[10px] tracking-luxe uppercase text-[#c6a55a]/70">The Experience</p>
            <div className="w-8 h-px bg-gradient-to-l from-transparent to-[#c6a55a]/25" />
          </div>
          <h2 className="font-editorial text-5xl md:text-6xl font-light mb-6 tracking-tight">
            <span className="text-white/90">A New Way to</span>{' '}
            <span className="text-gradient-gold italic">Discover</span>
          </h2>
          <p className="text-white/50 text-base max-w-lg mx-auto font-normal leading-relaxed tracking-wide">
            Beyond conventional search — a concierge that intimately understands your way of living
          </p>
        </motion.div>

        {/* Steps grid — elevated luxury */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-1">
          {steps.map((step, i) => (
            <motion.div
              key={step.title}
              initial={{ opacity: 0, y: 50 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.15, duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
              className="relative group"
            >
              <div className="h-full p-8 border border-white/[0.03] hover:border-[#c6a55a]/10 transition-all duration-700 hover:bg-white/[0.015] relative overflow-hidden">
                {/* Subtle top gold accent on hover */}
                <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-[#c6a55a]/0 to-transparent group-hover:via-[#c6a55a]/20 transition-all duration-700" />

                {/* Step number — refined */}
                <p className="font-accent text-[10px] tracking-luxe text-[#c6a55a]/50 mb-8">{step.num}</p>

                {/* Icon — minimalist luxury */}
                <div className="w-14 h-14 border border-[#c6a55a]/10 flex items-center justify-center mb-6 group-hover:border-[#c6a55a]/20 group-hover:bg-[#c6a55a]/[0.03] transition-all duration-700">
                  <step.icon className="w-5 h-5 text-[#c6a55a]/50 group-hover:text-[#c6a55a]/80 transition-colors duration-700" strokeWidth={1.5} />
                </div>

                <h3 className="text-white/85 font-editorial text-xl font-light tracking-wide mb-4 group-hover:text-[#e0cc91] transition-colors duration-700">{step.title}</h3>
                <p className="text-white/50 text-sm leading-relaxed font-normal">{step.desc}</p>
              </div>

              {/* Connector line */}
              {i < 3 && (
                <div className="hidden lg:block absolute top-1/2 -right-px w-px h-12 -translate-y-1/2 bg-gradient-to-b from-transparent via-[#c6a55a]/10 to-transparent" />
              )}
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
