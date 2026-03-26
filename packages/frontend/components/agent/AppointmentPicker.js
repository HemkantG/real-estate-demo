'use client';

import { motion } from 'framer-motion';
import { Calendar, Clock, User, Check } from 'lucide-react';
import { useState } from 'react';

export default function AppointmentPicker({ slots, onSelect }) {
  const [selectedId, setSelectedId] = useState(null);
  const [booked, setBooked] = useState(false);

  if (!slots || slots.length === 0) return null;
  if (booked) return null;

  const byAgent = {};
  slots.forEach((slot) => {
    const key = slot.agent_name || 'Agent';
    if (!byAgent[key]) byAgent[key] = [];
    byAgent[key].push(slot);
  });

  const handleSelect = (slot) => {
    setSelectedId(slot.slot_id || slot.id);
    onSelect(slot);
    setTimeout(() => setBooked(true), 1500);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass rounded-none p-4 border-[#c6a55a]/12"
    >
      <div className="flex items-center gap-2 mb-3">
        <div className="w-8 h-8 border border-[#c6a55a]/20 bg-[#c6a55a]/[0.06] flex items-center justify-center">
          <Calendar className="w-4 h-4 text-[#c6a55a]" strokeWidth={1.5} />
        </div>
        <div>
          <p className="text-sm font-editorial font-light text-white tracking-wide">Private Viewing</p>
          <p className="text-[9px] text-white/50 tracking-wider">Select a convenient time</p>
        </div>
      </div>

      {Object.entries(byAgent).map(([agent, agentSlots]) => (
        <div key={agent} className="mb-3 last:mb-0">
          <div className="flex items-center gap-1.5 mb-2">
            <User className="w-3 h-3 text-white/30" strokeWidth={1.5} />
            <span className="text-xs text-white/65 font-light tracking-wide">{agent}</span>
          </div>

          <div className="grid grid-cols-2 gap-2">
            {agentSlots.slice(0, 4).map((slot) => (
              <motion.button
                key={slot.slot_id || slot.id || `${slot.date}-${slot.start_time}`}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.97 }}
                onClick={() => handleSelect(slot)}
                disabled={selectedId !== null}
                className={`flex flex-col items-start p-2.5 border text-left transition-all duration-500 ${
                  selectedId === (slot.slot_id || slot.id)
                    ? 'bg-[#c6a55a]/10 border-[#c6a55a]/30'
                    : selectedId !== null
                      ? 'bg-white/[0.02] border-white/[0.04] opacity-30'
                      : 'bg-white/[0.03] border-white/[0.06] hover:border-[#c6a55a]/20'
                }`}
              >
                <div className="flex items-center gap-1 text-xs text-white/80 font-normal">
                  <Calendar className="w-3 h-3" strokeWidth={1.5} />
                  <span>{slot.date}</span>
                </div>
                <div className="flex items-center gap-1 text-xs text-white/60 mt-0.5 font-normal">
                  <Clock className="w-3 h-3" strokeWidth={1.5} />
                  <span>{slot.start_time} - {slot.end_time}</span>
                </div>
                {selectedId === (slot.slot_id || slot.id) && (
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    className="mt-1"
                  >
                    <span className="text-[9px] text-emerald-400 flex items-center gap-0.5 tracking-wider">
                      <Check className="w-3 h-3" /> Reserving...
                    </span>
                  </motion.div>
                )}
              </motion.button>
            ))}
          </div>
        </div>
      ))}
    </motion.div>
  );
}
