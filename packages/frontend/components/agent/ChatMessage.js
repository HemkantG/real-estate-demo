'use client';

import { useState, useRef, useCallback, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion } from 'framer-motion';
import { User, Sparkles, Mic, Languages } from 'lucide-react';

/**
 * Fetch English translation for Arabic text via free MyMemory API.
 * Falls back gracefully on error.
 */
async function fetchTranslation(text) {
  try {
    const res = await fetch(
      `https://api.mymemory.translated.net/get?q=${encodeURIComponent(text.slice(0, 500))}&langpair=ar|en`
    );
    const data = await res.json();
    return data?.responseData?.translatedText || 'Translation unavailable';
  } catch {
    return 'Translation unavailable';
  }
}

/** Portal-based tooltip that renders at body level — never clipped by overflow */
function TranslationTooltip({ anchorRef, loading, translation, isUser }) {
  const [pos, setPos] = useState(null);

  useEffect(() => {
    if (!anchorRef.current) return;
    const rect = anchorRef.current.getBoundingClientRect();
    // Position above the icon, clamped within viewport
    const tooltipW = 260;
    let left = isUser ? rect.right - tooltipW : rect.left;
    // Clamp horizontal so it doesn't go off-screen
    left = Math.max(8, Math.min(left, window.innerWidth - tooltipW - 8));
    // Position above the icon
    let top = rect.top - 8;
    setPos({ left, bottom: window.innerHeight - top });
  }, [anchorRef, isUser]);

  if (!pos) return null;

  return createPortal(
    <motion.div
      initial={{ opacity: 0, y: 6, scale: 0.97 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.15 }}
      style={{
        position: 'fixed',
        left: pos.left,
        bottom: pos.bottom,
        width: 260,
        zIndex: 99999,
        background: '#1c1c24',
        border: '1px solid rgba(198,165,90,0.25)',
        borderRadius: 4,
        padding: '10px 12px',
        boxShadow: '0 16px 48px -8px rgba(0,0,0,0.8), 0 0 0 1px rgba(198,165,90,0.1)',
        pointerEvents: 'none',
      }}
    >
      <p style={{ fontSize: 9, color: '#c6a55a', letterSpacing: '0.12em', textTransform: 'uppercase', marginBottom: 4, fontFamily: 'Cinzel, serif' }}>
        English Translation
      </p>
      {loading ? (
        <p style={{ fontSize: 12, color: 'rgba(255,255,255,0.5)', fontStyle: 'italic' }}>Translating...</p>
      ) : (
        <p style={{ fontSize: 12, color: 'rgba(255,255,255,0.88)', lineHeight: 1.5 }}>
          {translation}
        </p>
      )}
    </motion.div>,
    document.body
  );
}

export default function ChatMessage({ message, index }) {
  const isUser = message.role === 'user';
  const fromVoice = message.fromVoice;

  // Detect Arabic text for RTL rendering
  const isArabic = /[\u0600-\u06FF]/.test(message.content?.slice(0, 50) || '');

  // Translation tooltip state
  const [translation, setTranslation] = useState(null);
  const [showTooltip, setShowTooltip] = useState(false);
  const [loading, setLoading] = useState(false);
  const hoverTimeout = useRef(null);
  const tooltipCache = useRef({});
  const iconRef = useRef(null);

  const handleMouseEnter = useCallback(() => {
    if (!isArabic) return;
    hoverTimeout.current = setTimeout(async () => {
      setShowTooltip(true);
      const text = message.content;
      if (tooltipCache.current[text]) {
        setTranslation(tooltipCache.current[text]);
        return;
      }
      setLoading(true);
      const result = await fetchTranslation(text);
      tooltipCache.current[text] = result;
      setTranslation(result);
      setLoading(false);
    }, 200);
  }, [isArabic, message.content]);

  const handleMouseLeave = useCallback(() => {
    clearTimeout(hoverTimeout.current);
    setShowTooltip(false);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0, y: 15, scale: 0.97 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ delay: 0.05 }}
      className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}
    >
      {/* Avatar */}
      <div className="flex-shrink-0 mt-1">
        <div
          className={`w-8 h-8 rounded-full flex items-center justify-center ${
            isUser
              ? 'bg-[#c6a55a]/8 border border-[#c6a55a]/15'
              : 'border border-white/[0.05]'
          }`}
          style={!isUser ? { background: 'linear-gradient(135deg, rgba(198,165,90,0.12), rgba(198,165,90,0.03))' } : {}}
        >
          {isUser ? (
            fromVoice ? <Mic className="w-3.5 h-3.5 text-[#c6a55a]" strokeWidth={1.5} /> : <User className="w-3.5 h-3.5 text-[#c6a55a]" strokeWidth={1.5} />
          ) : (
            <Sparkles className="w-3.5 h-3.5 text-[#c6a55a]" strokeWidth={1.5} />
          )}
        </div>
      </div>

      {/* Bubble */}
      <div
        className={`relative max-w-[80%] ${isUser ? 'chat-bubble-user' : 'chat-bubble-agent'} px-4 py-3`}
        dir={isArabic ? 'rtl' : 'ltr'}
      >
        <p className={`text-[13.5px] leading-[1.7] whitespace-pre-wrap font-normal ${isArabic ? 'text-right' : ''} ${isUser ? 'text-white' : 'text-white/[0.92]'}`}>
          {message.content}
        </p>
        <div className={`flex items-center gap-2 mt-1.5 ${isUser ? 'justify-end' : ''} ${isArabic && !isUser ? 'justify-end' : ''}`}
             dir="ltr"
        >
          <p className={`text-[9px] tracking-wider ${isUser ? 'text-[#c6a55a]/50' : 'text-white/35'}`}>
            {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </p>

          {/* Translate icon — inside bubble, next to timestamp */}
          {isArabic && (
            <div
              ref={iconRef}
              className="cursor-pointer"
              onMouseEnter={handleMouseEnter}
              onMouseLeave={handleMouseLeave}
            >
              <Languages
                className="w-3 h-3 text-[#e0cc91] hover:text-[#fff] transition-colors duration-300 animate-translate-blink"
                strokeWidth={2}
              />
            </div>
          )}
        </div>
      </div>

      {/* Translation tooltip — rendered via portal at body level, never clipped */}
      {showTooltip && (
        <TranslationTooltip
          anchorRef={iconRef}
          loading={loading}
          translation={translation}
          isUser={isUser}
        />
      )}
    </motion.div>
  );
}
