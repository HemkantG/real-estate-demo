'use client';

import { motion } from 'framer-motion';
import { Brain, Heart, GraduationCap, Dumbbell, Briefcase, Users } from 'lucide-react';

const CATEGORY_ICONS = {
  sports: Dumbbell,
  spiritual: Heart,
  education: GraduationCap,
  health: Heart,
  work: Briefcase,
  family: Users,
};

export default function LifestyleInsightCard({ insights }) {
  if (!insights || insights.length === 0) return null;

  const latestInsight = insights[insights.length - 1];
  const profile = latestInsight?.profile || latestInsight?.lifestyle_profile || {};
  const amenityNeeds = latestInsight?.amenity_needs || [];

  // Determine which lifestyle categories to display
  const displayCategories = {};
  for (const [key, val] of Object.entries(profile)) {
    if (Array.isArray(val) && val.length > 0 && typeof val[0] === 'string') {
      displayCategories[key] = val;
    } else if (typeof val === 'string' && val.length > 0 && !['budget_min', 'budget_max', 'preferred_type', 'timeline', 'purpose'].includes(key)) {
      displayCategories[key] = val;
    }
  }

  if (Object.keys(displayCategories).length === 0 && amenityNeeds.length > 0) {
    for (const need of amenityNeeds) {
      const cat = need.category || 'other';
      if (!displayCategories[cat]) displayCategories[cat] = [];
      if (Array.isArray(displayCategories[cat])) {
        displayCategories[cat].push(need.need || need.sub_category);
      }
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="glass rounded-none p-4 border-[#c6a55a]/12"
    >
      <div className="flex items-center gap-2 mb-3">
        <div className="w-8 h-8 border border-[#c6a55a]/20 bg-[#c6a55a]/[0.06] flex items-center justify-center">
          <Brain className="w-4 h-4 text-[#c6a55a]" strokeWidth={1.5} />
        </div>
        <div>
          <p className="text-sm font-editorial font-light text-white tracking-wide">Lifestyle Profile</p>
          <p className="text-[9px] text-white/50 tracking-wider">AI-detected preferences</p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2">
        {Object.entries(displayCategories).map(([category, items]) => {
          if (!items || (Array.isArray(items) && items.length === 0)) return null;
          const Icon = CATEGORY_ICONS[category] || Heart;

          return (
            <motion.div
              key={category}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              className="flex items-start gap-2 p-2 bg-white/[0.03] border border-white/[0.06]"
            >
              <div className="w-6 h-6 border border-[#c6a55a]/15 bg-[#c6a55a]/[0.06] flex items-center justify-center flex-shrink-0">
                <Icon className="w-3 h-3 text-[#c6a55a]/80" strokeWidth={1.5} />
              </div>
              <div>
                <p className="text-[9px] text-white/60 capitalize tracking-wider font-accent">{category}</p>
                <p className="text-xs text-white/90 font-normal">
                  {Array.isArray(items) ? items.join(', ') : String(items)}
                </p>
              </div>
            </motion.div>
          );
        })}
      </div>
    </motion.div>
  );
}
