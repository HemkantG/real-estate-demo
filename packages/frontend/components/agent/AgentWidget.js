'use client';

import { useState, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import AgentOrb from './AgentOrb';
import ChatPanel from './ChatPanel';
import { useConversation } from '../../hooks/useConversation';

export default function AgentWidget({ isOpen, onToggle }) {
  const conversation = useConversation();

  const handleOpen = useCallback(() => {
    onToggle();
  }, [onToggle]);

  return (
    <>
      {/* Floating Orb */}
      <AnimatePresence>
        {!isOpen && (
          <motion.div
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0, opacity: 0 }}
            className="fixed bottom-8 right-8 z-50"
          >
            <AgentOrb onClick={handleOpen} isConnected={conversation.isConnected} />
          </motion.div>
        )}
      </AnimatePresence>

      {/* Chat Panel */}
      <AnimatePresence>
        {isOpen && (
          <ChatPanel
            conversation={conversation}
            onClose={onToggle}
          />
        )}
      </AnimatePresence>
    </>
  );
}
