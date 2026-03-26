'use client';

import { useState, useRef, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  X, ChevronDown, ChevronRight, Filter, Trash2, Search,
  Cpu, MessageSquare, Wrench, GitBranch, Database, AlertCircle,
  Globe, Layers, ArrowDownUp, Zap, HardDrive
} from 'lucide-react';

// Category config: color, icon, label
const CATEGORIES = {
  ws:      { color: 'text-cyan-400',    bg: 'bg-cyan-400/10',    border: 'border-cyan-400/20',    icon: Globe,        label: 'WebSocket' },
  node:    { color: 'text-blue-400',    bg: 'bg-blue-400/10',    border: 'border-blue-400/20',    icon: Layers,       label: 'Node' },
  llm:     { color: 'text-purple-400',  bg: 'bg-purple-400/10',  border: 'border-purple-400/20',  icon: Cpu,          label: 'LLM' },
  tool:    { color: 'text-green-400',   bg: 'bg-green-400/10',   border: 'border-green-400/20',   icon: Wrench,       label: 'Tool' },
  routing: { color: 'text-yellow-400',  bg: 'bg-yellow-400/10',  border: 'border-yellow-400/20',  icon: GitBranch,    label: 'Routing' },
  extract: { color: 'text-teal-400',   bg: 'bg-teal-400/10',    border: 'border-teal-400/20',    icon: Search,       label: 'Extract' },
  rag:     { color: 'text-indigo-400', bg: 'bg-indigo-400/10',   border: 'border-indigo-400/20',  icon: Database,     label: 'RAG' },
  db:      { color: 'text-orange-400', bg: 'bg-orange-400/10',   border: 'border-orange-400/20',  icon: HardDrive,    label: 'Database' },
  state:   { color: 'text-gray-400',   bg: 'bg-gray-400/10',    border: 'border-gray-400/20',    icon: ArrowDownUp,  label: 'State' },
  error:   { color: 'text-red-400',    bg: 'bg-red-400/10',     border: 'border-red-400/20',     icon: AlertCircle,  label: 'Error' },
};

function formatTime(ts) {
  const d = new Date(ts);
  return d.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' })
    + '.' + String(d.getMilliseconds()).padStart(3, '0');
}

function formatAction(action) {
  return action.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

function DetailValue({ value, maxLen = 300 }) {
  const [expanded, setExpanded] = useState(false);
  const str = typeof value === 'string' ? value : JSON.stringify(value, null, 2);

  if (!str || str.length <= maxLen) {
    return <pre className="text-[10px] text-white/50 whitespace-pre-wrap break-all font-mono leading-relaxed">{str}</pre>;
  }

  return (
    <div>
      <pre className="text-[10px] text-white/50 whitespace-pre-wrap break-all font-mono leading-relaxed">
        {expanded ? str : str.slice(0, maxLen) + '...'}
      </pre>
      <button
        onClick={() => setExpanded(!expanded)}
        className="text-[10px] text-[#c6a55a] hover:text-[#e0cc91] mt-0.5"
      >
        {expanded ? 'Show less' : `Show all (${str.length} chars)`}
      </button>
    </div>
  );
}

function LogEntry({ entry, startTs }) {
  const [expanded, setExpanded] = useState(false);
  const cat = CATEGORIES[entry.cat] || CATEGORIES.node;
  const Icon = cat.icon;
  const relativeMs = entry.ts - startTs;
  const hasDetails = entry.details && Object.keys(entry.details).length > 0;

  return (
    <div className={`border-l-2 ${cat.border} pl-2 py-1 group`}>
      {/* Header row */}
      <div
        className={`flex items-start gap-1.5 cursor-pointer select-none ${hasDetails ? 'hover:bg-white/[0.02]' : ''}`}
        onClick={() => hasDetails && setExpanded(!expanded)}
      >
        {/* Expand arrow */}
        <div className="w-3 h-3 mt-0.5 flex-shrink-0">
          {hasDetails ? (
            expanded ? (
              <ChevronDown className="w-3 h-3 text-white/30" />
            ) : (
              <ChevronRight className="w-3 h-3 text-white/20 group-hover:text-white/40" />
            )
          ) : null}
        </div>

        {/* Category icon */}
        <Icon className={`w-3.5 h-3.5 mt-0.5 flex-shrink-0 ${cat.color}`} />

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline gap-1.5 flex-wrap">
            <span className="text-[10px] text-white/25 font-mono tabular-nums flex-shrink-0">
              {formatTime(entry.ts)}
            </span>
            <span className={`text-[10px] font-medium ${cat.color} flex-shrink-0`}>
              [{cat.label}]
            </span>
            {entry.node && (
              <span className="text-[10px] text-white/40 flex-shrink-0">
                {entry.node}
              </span>
            )}
            <span className="text-[10px] text-white/60 truncate">
              {formatAction(entry.action)}
            </span>
            {entry.details?.duration_ms > 0 && (
              <span className="text-[10px] text-white/20 flex-shrink-0">
                {entry.details.duration_ms}ms
              </span>
            )}
          </div>

          {/* Quick preview for important fields */}
          {!expanded && entry.cat === 'llm' && entry.action === 'prompt_sent' && entry.details?.prompt && (
            <p className="text-[10px] text-white/25 truncate mt-0.5 ml-0">{entry.details.prompt.slice(0, 120)}...</p>
          )}
          {!expanded && entry.cat === 'llm' && entry.action === 'response_received' && entry.details?.response && (
            <p className="text-[10px] text-white/25 truncate mt-0.5 ml-0">{entry.details.response.slice(0, 120)}...</p>
          )}
          {!expanded && entry.cat === 'routing' && entry.action === 'intent_classified' && (
            <p className="text-[10px] text-yellow-400/40 mt-0.5">
              → {entry.details?.intent} ({entry.details?.reason})
            </p>
          )}
        </div>
      </div>

      {/* Expanded details */}
      <AnimatePresence>
        {expanded && hasDetails && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.15 }}
            className="overflow-hidden"
          >
            <div className={`ml-5 mt-1 p-2 rounded-lg ${cat.bg} space-y-1.5`}>
              {Object.entries(entry.details).map(([key, value]) => (
                <div key={key}>
                  <span className="text-[10px] font-medium text-white/40">{key}: </span>
                  <DetailValue value={value} maxLen={key === 'prompt' || key === 'response' ? 800 : 300} />
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default function LogPanel({ logs, onClose, onClear }) {
  const [activeFilters, setActiveFilters] = useState(new Set());
  const [showFilters, setShowFilters] = useState(false);
  const [searchText, setSearchText] = useState('');
  const [autoScroll, setAutoScroll] = useState(true);
  const scrollRef = useRef(null);
  const endRef = useRef(null);

  // Auto-scroll to bottom
  useEffect(() => {
    if (autoScroll && endRef.current) {
      endRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs, autoScroll]);

  // Detect manual scroll
  const handleScroll = () => {
    if (!scrollRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = scrollRef.current;
    setAutoScroll(scrollHeight - scrollTop - clientHeight < 50);
  };

  const startTs = logs.length > 0 ? logs[0].ts : Date.now();

  // Filter logs
  const filteredLogs = useMemo(() => {
    let filtered = logs;
    if (activeFilters.size > 0) {
      filtered = filtered.filter(l => activeFilters.has(l.cat));
    }
    if (searchText.trim()) {
      const s = searchText.toLowerCase();
      filtered = filtered.filter(l =>
        l.action.toLowerCase().includes(s) ||
        l.node?.toLowerCase().includes(s) ||
        JSON.stringify(l.details).toLowerCase().includes(s)
      );
    }
    return filtered;
  }, [logs, activeFilters, searchText]);

  // Category counts
  const catCounts = useMemo(() => {
    const counts = {};
    for (const l of logs) {
      counts[l.cat] = (counts[l.cat] || 0) + 1;
    }
    return counts;
  }, [logs]);

  const toggleFilter = (cat) => {
    setActiveFilters(prev => {
      const next = new Set(prev);
      if (next.has(cat)) next.delete(cat);
      else next.add(cat);
      return next;
    });
  };

  return (
    <motion.div
      initial={{ opacity: 0, x: 40, scale: 0.95 }}
      animate={{ opacity: 1, x: 0, scale: 1 }}
      exit={{ opacity: 0, x: 40, scale: 0.95 }}
      transition={{ type: 'spring', damping: 25, stiffness: 300 }}
      className="fixed bottom-6 right-[448px] z-50 w-[480px] h-[700px] max-h-[85vh] rounded-none overflow-hidden flex flex-col shadow-2xl shadow-black/60 border border-[#c6a55a]/[0.06]"
      style={{ background: 'linear-gradient(180deg, #101014 0%, #08080c 100%)' }}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-white/5">
        <div className="flex items-center gap-2">
          <Zap className="w-4 h-4 text-[#c6a55a]/60" strokeWidth={1.5} />
          <h3 className="text-white/80 font-editorial font-light text-sm tracking-wide">System Activity</h3>
          <span className="text-[10px] text-white/35 bg-white/5 px-1.5 py-0.5 rounded-full">
            {logs.length} events
          </span>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={`p-1.5 rounded-lg transition-colors ${showFilters ? 'bg-white/10 text-white/60' : 'hover:bg-white/5 text-white/30 hover:text-white/50'}`}
            title="Filter categories"
          >
            <Filter className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={onClear}
            className="p-1.5 rounded-lg hover:bg-white/5 text-white/30 hover:text-white/50 transition-colors"
            title="Clear logs"
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg hover:bg-white/5 text-white/30 hover:text-white/50 transition-colors"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Filter bar */}
      <AnimatePresence>
        {showFilters && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="overflow-hidden border-b border-white/5"
          >
            <div className="px-3 py-2 space-y-2">
              {/* Search */}
              <div className="relative">
                <Search className="absolute left-2 top-1/2 -translate-y-1/2 w-3 h-3 text-white/20" />
                <input
                  type="text"
                  value={searchText}
                  onChange={(e) => setSearchText(e.target.value)}
                  placeholder="Search logs..."
                  className="w-full pl-7 pr-3 py-1.5 text-[11px] bg-white/5 border border-white/10 rounded-lg text-white placeholder:text-white/35 focus:outline-none focus:border-white/20"
                />
              </div>
              {/* Category pills */}
              <div className="flex flex-wrap gap-1">
                {Object.entries(CATEGORIES).map(([key, cat]) => {
                  const count = catCounts[key] || 0;
                  const active = activeFilters.size === 0 || activeFilters.has(key);
                  const CatIcon = cat.icon;
                  return (
                    <button
                      key={key}
                      onClick={() => toggleFilter(key)}
                      className={`flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] border transition-all ${
                        active
                          ? `${cat.bg} ${cat.border} ${cat.color}`
                          : 'bg-transparent border-white/5 text-white/20'
                      }`}
                    >
                      <CatIcon className="w-2.5 h-2.5" />
                      {cat.label}
                      {count > 0 && <span className="opacity-60">{count}</span>}
                    </button>
                  );
                })}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Log entries */}
      <div
        ref={scrollRef}
        onScroll={handleScroll}
        className="flex-1 overflow-y-auto px-2 py-2 space-y-0.5 scrollbar-thin"
      >
        {filteredLogs.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <Zap className="w-8 h-8 text-[#c6a55a]/8 mb-3" strokeWidth={1} />
            <p className="text-white/35 text-xs">
              {logs.length === 0 ? 'No activity yet — start a conversation' : 'No logs match your filters'}
            </p>
          </div>
        ) : (
          filteredLogs.map((entry, i) => (
            <LogEntry key={`${entry.ts}-${i}`} entry={entry} startTs={startTs} />
          ))
        )}
        <div ref={endRef} />
      </div>

      {/* Footer — auto-scroll indicator */}
      {!autoScroll && logs.length > 0 && (
        <button
          onClick={() => {
            setAutoScroll(true);
            endRef.current?.scrollIntoView({ behavior: 'smooth' });
          }}
          className="mx-3 mb-2 py-1.5 text-[10px] text-center text-white/40 bg-white/5 rounded-lg hover:bg-white/10 transition-colors"
        >
          ↓ Scroll to latest
        </button>
      )}
    </motion.div>
  );
}
