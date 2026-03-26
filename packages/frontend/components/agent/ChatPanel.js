'use client';

import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Send, Mic, MicOff, RotateCcw, Sparkles, MessageSquareText, AudioLines, Terminal, Globe } from 'lucide-react';
import ChatMessage from './ChatMessage';
import TypingIndicator from './TypingIndicator';
import PropertyCards from './PropertyCards';
import LifestyleInsightCard from './LifestyleInsightCard';
import AppointmentPicker from './AppointmentPicker';
import LogPanel from './LogPanel';
import { useAudioRecorder } from '../../hooks/useAudioRecorder';

export default function ChatPanel({ conversation, onClose }) {
  const [input, setInput] = useState('');
  const [mode, setMode] = useState(null); // null = not chosen, 'text' or 'voice'
  const [showLogs, setShowLogs] = useState(false);
  const messagesEnd = useRef(null);
  const inputRef = useRef(null);
  const { isRecording, audioLevel, startRecording, stopRecording } = useAudioRecorder();

  const {
    messages,
    isConnected,
    isTyping,
    properties,
    lifestyleInsights,
    appointmentSlots,
    sendMessage,
    sendAudio,
    sendLanguage,
    resetConversation,
    debugLogs,
    clearDebugLogs,
    language,
    languagePrompt,
  } = conversation;

  // Auto-scroll on new messages
  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping, properties, lifestyleInsights, appointmentSlots]);

  // Focus input on open
  useEffect(() => {
    setTimeout(() => inputRef.current?.focus(), 300);
  }, []);

  const handleSend = () => {
    const text = input.trim();
    if (!text) return;
    sendMessage(text);
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleMicToggle = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording((blob) => sendAudio(blob));
    }
  };

  return (
    <>
      {/* Activity Log Panel */}
      <AnimatePresence>
        {showLogs && (
          <LogPanel
            logs={debugLogs || []}
            onClose={() => setShowLogs(false)}
            onClear={clearDebugLogs}
          />
        )}
      </AnimatePresence>

      <motion.div
      initial={{ opacity: 0, y: 40, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: 40, scale: 0.95 }}
      transition={{ type: 'spring', damping: 25, stiffness: 300 }}
      className="fixed bottom-6 right-6 z-50 w-[420px] h-[700px] max-h-[85vh] overflow-hidden flex flex-col"
      style={{
        background: 'linear-gradient(180deg, #101014 0%, #08080c 100%)',
        border: '1px solid rgba(198,165,90,0.08)',
        boxShadow: '0 30px 80px -15px rgba(0,0,0,0.7), 0 0 40px rgba(198,165,90,0.03)',
      }}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-4 border-b border-[#c6a55a]/8">
        <div className="flex items-center gap-3">
          <div className="relative">
            <div className="w-10 h-10 rounded-full flex items-center justify-center" style={{ background: 'linear-gradient(135deg, #d4be7e, #c6a55a, #8a7244)' }}>
              <Sparkles className="w-5 h-5 text-[#08080c]" strokeWidth={1.5} />
            </div>
            <div
              className={`absolute -bottom-0.5 -right-0.5 w-3 h-3 rounded-full border-2 border-[#101014] ${
                isConnected ? 'bg-emerald-400' : 'bg-red-400'
              }`}
            />
          </div>
          <div>
            <h3 className="text-white font-editorial text-base font-light tracking-wide">Nadia</h3>
            <p className="text-white/40 text-[10px] tracking-wider">
              {isConnected
                ? `Online · ${mode === 'voice' ? 'Voice' : 'Text'} Mode${language === 'ar' ? ' · العربية' : ''}`
                : 'Connecting...'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1">
          <button
            onClick={() => setShowLogs(!showLogs)}
            className={`p-2 rounded-none transition-all duration-500 relative ${
              showLogs
                ? 'bg-[#c6a55a]/10 text-[#c6a55a]'
                : 'hover:bg-white/[0.03] text-white/35 hover:text-white/55'
            }`}
            title="System Activity Log"
          >
            <Terminal className="w-4 h-4" />
            {debugLogs && debugLogs.length > 0 && !showLogs && (
              <span className="absolute -top-0.5 -right-0.5 w-1.5 h-1.5 rounded-full bg-[#c6a55a]" />
            )}
          </button>
          <button
            onClick={() => { resetConversation(); setMode(null); }}
            className="p-2 rounded-none hover:bg-white/[0.03] text-white/35 hover:text-white/55 transition-all duration-500"
            title={language === 'ar' ? 'إعادة المحادثة' : 'Reset conversation'}
          >
            <RotateCcw className="w-4 h-4" />
          </button>
          <button
            onClick={onClose}
            className="p-2 rounded-none hover:bg-white/[0.03] text-white/35 hover:text-white/55 transition-all duration-500"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4 scrollbar-thin">
        {/* Welcome state — language & mode selection */}
        {messages.length === 0 && !isTyping && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex flex-col items-center justify-center h-full text-center px-4"
          >
            <div className="w-20 h-20 rounded-full flex items-center justify-center mb-6 animate-orb-breathe" style={{ background: 'linear-gradient(135deg, rgba(198,165,90,0.12), rgba(198,165,90,0.04))' }}>
              <Sparkles className="w-9 h-9 text-[#c6a55a]" strokeWidth={1.5} />
            </div>
            <h3 className="text-white font-editorial text-2xl font-light tracking-wide mb-1">Meet Nadia</h3>
            <p className="text-white/40 text-[10px] tracking-luxe uppercase font-accent mb-6">نادية · AI Property Concierge</p>

            {/* Step 1: Language selection (shown when languagePrompt arrives or before connect) */}
            {!language && !languagePrompt && !isConnected && (
              <>
                <p className="text-white/55 text-sm mb-5 max-w-xs font-normal">
                  Choose your language / اختر لغتك
                </p>
                <div className="flex gap-3 mb-6">
                  <button
                    onClick={() => { conversation.connect(); }}
                    className="flex flex-col items-center gap-2 px-8 py-5 glass-gold hover:border-[#c6a55a]/25 transition-all duration-700 hover:bg-[#c6a55a]/[0.05] group"
                  >
                    <Globe className="w-6 h-6 text-[#c6a55a] group-hover:scale-110 transition-transform duration-500" strokeWidth={1.5} />
                    <span className="text-[13px] font-light text-[#e0cc91] tracking-wide">Get Started</span>
                    <span className="text-[9px] text-white/40 font-accent tracking-wider">ابدأ الآن</span>
                  </button>
                </div>
              </>
            )}

            {/* Waiting for language prompt from server */}
            {!language && !languagePrompt && isConnected && (
              <p className="text-white/45 text-sm animate-pulse font-light">Loading...</p>
            )}

            {/* Language prompt received from server */}
            {!language && languagePrompt && (
              <>
                <p className="text-white/55 text-sm mb-1 max-w-xs font-normal">{languagePrompt.message_en}</p>
                <p className="text-white/55 text-sm mb-5 max-w-xs font-normal" dir="rtl">{languagePrompt.message_ar}</p>
                <div className="flex gap-3 mb-6">
                  {languagePrompt.options?.map((opt) => (
                    <button
                      key={opt.code}
                      onClick={() => sendLanguage(opt.code)}
                      className="flex flex-col items-center gap-2 px-6 py-4 glass-gold hover:border-[#c9a96e]/25 transition-all duration-500 hover:bg-[#c9a96e]/[0.06] group"
                    >
                      <Globe className="w-6 h-6 text-[#c6a55a] group-hover:scale-110 transition-transform duration-500" strokeWidth={1.5} />
                      <span className="text-[13px] font-light text-[#e0cc91] tracking-wide">{opt.label}</span>
                      <span className="text-[9px] text-white/40 font-accent tracking-wider">{opt.label_ar}</span>
                    </button>
                  ))}
                </div>
              </>
            )}

            {/* Step 2: Mode selection (after language is chosen) */}
            {language && !mode && (
              <>
                <p className="text-white/55 text-sm mb-5 max-w-xs font-normal">
                  {language === 'ar' ? 'كيف تفضل التواصل؟' : 'How would you like to chat?'}
                </p>
                <div className="flex gap-3 mb-6">
                  <button
                    onClick={() => setMode('text')}
                    className="flex flex-col items-center gap-2 px-6 py-5 glass-gold hover:border-[#c6a55a]/25 transition-all duration-700 hover:bg-[#c6a55a]/[0.05] group"
                  >
                    <MessageSquareText className="w-6 h-6 text-[#c6a55a] group-hover:scale-110 transition-transform duration-500" strokeWidth={1.5} />
                    <span className="text-[13px] font-light text-[#e0cc91] tracking-wide">{language === 'ar' ? 'محادثة نصية' : 'Text Chat'}</span>
                    <span className="text-[9px] text-white/40 font-accent tracking-wider">{language === 'ar' ? 'اكتب رسائلك' : 'Type your messages'}</span>
                  </button>
                  <button
                    onClick={() => setMode('voice')}
                    className="flex flex-col items-center gap-2 px-6 py-5 glass hover:border-white/8 transition-all duration-700 hover:bg-white/[0.02] group"
                    title={language === 'ar' ? 'تحدث مع نادية' : 'Speak to Nadia'}
                  >
                    <AudioLines className="w-6 h-6 text-[#c6a55a]/50 group-hover:text-[#c6a55a] group-hover:scale-110 transition-all duration-500" strokeWidth={1.5} />
                    <span className="text-[13px] font-light text-white/50 group-hover:text-[#e0cc91] transition-colors duration-500">{language === 'ar' ? 'محادثة صوتية' : 'Voice Chat'}</span>
                    <span className="text-[9px] text-white/40 font-accent tracking-wider">{language === 'ar' ? 'تحدث مع نادية' : 'Speak to Nadia'}</span>
                  </button>
                </div>
              </>
            )}

            {language && mode && messages.length === 0 && (
              <p className="text-white/45 text-sm animate-pulse font-light">
                {language === 'ar' ? 'جاري الاتصال بنادية...' : 'Connecting to Nadia...'}
              </p>
            )}
          </motion.div>
        )}

        {/* Message list */}
        {messages.map((msg, i) => (
          <ChatMessage key={msg.id} message={msg} index={i} />
        ))}

        {/* Lifestyle insights */}
        {lifestyleInsights.length > 0 && (
          <LifestyleInsightCard insights={lifestyleInsights} />
        )}

        {/* Property cards */}
        {properties.length > 0 && <PropertyCards properties={properties} />}

        {/* Appointment slots */}
        {appointmentSlots.length > 0 && (
          <AppointmentPicker slots={appointmentSlots} onSelect={(slot) => sendMessage(`Book slot ${slot.slot_id}`)} />
        )}

        {/* Typing indicator */}
        {isTyping && <TypingIndicator />}

        <div ref={messagesEnd} />
      </div>

      {/* Input area */}
      <div className="px-4 py-3 border-t border-[#c6a55a]/6">
        {/* Audio visualizer when recording */}
        {isRecording && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            className="mb-3 flex items-center justify-center gap-1"
          >
            <div className="audio-wave">
              {Array.from({ length: 5 }).map((_, i) => (
                <span
                  key={i}
                  style={{
                    height: `${12 + audioLevel * 20}px`,
                    animationDelay: `${i * 0.1}s`,
                  }}
                />
              ))}
            </div>
            <span className="text-[10px] text-[#c6a55a] ml-3 tracking-wider font-normal">{language === 'ar' ? 'أستمع...' : 'Listening...'}</span>
          </motion.div>
        )}

        <div className="flex items-end gap-2">
          {/* Mic button — always available */}
          <button
            onClick={handleMicToggle}
            className={`p-3 transition-all ${
              isRecording
                ? 'bg-red-500/10 text-red-400 animate-pulse border border-red-500/15'
                : 'hover:bg-white/[0.02] text-white/35 hover:text-[#c6a55a]/70'
            }`}
            title={isRecording ? 'Stop recording' : 'Hold to speak'}
          >
            {isRecording ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
          </button>

          {/* Text input */}
          <div className="flex-1 relative">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={language === 'ar' ? 'أخبرني عن منزل أحلامك...' : 'Tell me about your dream home...'}
              rows={1}
              dir={language === 'ar' ? 'rtl' : 'ltr'}
              className="w-full px-4 py-3 bg-white/[0.02] border border-white/[0.05] text-white placeholder:text-white/30 text-sm resize-none focus:outline-none focus:border-[#c6a55a]/20 transition-all duration-500 font-normal tracking-wide"
              style={{ maxHeight: '120px' }}
            />
          </div>

          {/* Send button */}
          <button
            onClick={handleSend}
            disabled={!input.trim()}
            className="p-3 text-[#08080c] disabled:opacity-15 disabled:cursor-not-allowed hover:opacity-90 transition-all duration-500 active:scale-95"
            style={{
              background: input.trim() ? 'linear-gradient(135deg, #d4be7e, #c6a55a, #a08842)' : 'rgba(198,165,90,0.1)',
              color: input.trim() ? '#08080c' : 'rgba(198,165,90,0.25)',
              boxShadow: input.trim() ? '0 5px 20px -5px rgba(198,165,90,0.2)' : 'none',
            }}
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>
    </motion.div>
    </>
  );
}
