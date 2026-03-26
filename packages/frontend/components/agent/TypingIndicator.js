'use client';

import { motion } from 'framer-motion';

export default function TypingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0 }}
      className="flex items-center gap-3"
    >
      <div className="w-8 h-8 rounded-full bg-[#c6a55a]/8 border border-[#c6a55a]/10 flex items-center justify-center">
        <div className="flex gap-1">
          <div className="typing-dot" />
          <div className="typing-dot" />
          <div className="typing-dot" />
        </div>
      </div>
      <div className="chat-bubble-agent px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="flex gap-1">
            <div className="typing-dot" />
            <div className="typing-dot" />
            <div className="typing-dot" />
          </div>
          <span className="text-[10px] text-white/35 font-light tracking-wider">Nadia is composing...</span>
        </div>
      </div>
    </motion.div>
  );
}
