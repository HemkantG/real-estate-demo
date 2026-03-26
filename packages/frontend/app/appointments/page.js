'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  ArrowLeft, Calendar, Clock, User, MapPin, Check, XCircle,
  Building2, Filter,
} from 'lucide-react';
import Link from 'next/link';
import { getAllBookings, getSalesAgents } from '../../lib/api';

const STATUS_STYLES = {
  confirmed: { bg: 'bg-emerald-500/10', text: 'text-emerald-400/80', border: 'border-emerald-500/12' },
  cancelled: { bg: 'bg-red-500/10', text: 'text-red-400/80', border: 'border-red-500/12' },
  completed: { bg: 'bg-[#c6a55a]/10', text: 'text-[#c6a55a]', border: 'border-[#c6a55a]/12' },
  pending:   { bg: 'bg-amber-500/10', text: 'text-amber-400/80', border: 'border-amber-500/12' },
};

function fmtTime(t) {
  if (!t) return '';
  const [h, m] = t.split(':');
  const hour = parseInt(h, 10);
  const ampm = hour >= 12 ? 'PM' : 'AM';
  const h12 = hour % 12 || 12;
  return `${h12}:${m} ${ampm}`;
}

export default function AppointmentsPage() {
  const [bookings, setBookings] = useState([]);
  const [agents, setAgents] = useState([]);
  const [filterStatus, setFilterStatus] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getAllBookings().catch(() => []),
      getSalesAgents().catch(() => []),
    ]).then(([b, a]) => {
      setBookings(b || []);
      setAgents(a || []);
      setLoading(false);
    });
  }, []);

  const filtered = filterStatus === 'all'
    ? bookings
    : bookings.filter((b) => b.status === filterStatus);

  const counts = {
    all: bookings.length,
    confirmed: bookings.filter((b) => b.status === 'confirmed').length,
    cancelled: bookings.filter((b) => b.status === 'cancelled').length,
  };

  return (
    <div className="min-h-screen bg-[#08080c] p-6 md:p-10">
      {/* Ambient glow */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[500px] bg-[radial-gradient(ellipse_at_center,rgba(198,165,90,0.03)_0%,transparent_70%)]" />
      </div>

      <div className="max-w-7xl mx-auto relative">
        {/* Header */}
        <div className="flex items-center justify-between mb-14">
          <div className="flex items-center gap-5">
            <Link href="/" className="p-2.5 glass hover:border-[#c6a55a]/12 transition-all duration-500">
              <ArrowLeft className="w-5 h-5 text-white/50" strokeWidth={1.5} />
            </Link>
            <div>
              <h1 className="font-editorial text-4xl font-light text-white/90 tracking-tight">
                Private <span className="text-gradient-gold italic">Viewings</span>
              </h1>
              <p className="text-white/45 text-sm mt-2 font-normal tracking-wide">
                {bookings.length} scheduled viewing{bookings.length !== 1 ? 's' : ''}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/properties" className="px-6 py-3 glass text-[10px] tracking-luxe uppercase text-white/50 hover:text-[#c6a55a] hover:border-[#c6a55a]/12 transition-all duration-500 font-accent">
              Collection
            </Link>
            <Link href="/dashboard" className="px-6 py-3 glass text-[10px] tracking-luxe uppercase text-white/50 hover:text-[#c6a55a] hover:border-[#c6a55a]/12 transition-all duration-500 font-accent">
              Dashboard
            </Link>
          </div>
        </div>

        {/* Filter tabs */}
        <div className="flex gap-2 mb-10">
          {['all', 'confirmed', 'cancelled'].map((status) => (
            <button
              key={status}
              onClick={() => setFilterStatus(status)}
              className={`px-6 py-3 text-[10px] tracking-luxe uppercase transition-all duration-500 font-accent ${
                filterStatus === status
                  ? 'bg-[#c6a55a]/8 border border-[#c6a55a]/20 text-[#c6a55a]'
                  : 'glass text-white/50 hover:text-white/70 hover:border-white/12'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)} ({counts[status] ?? 0})
            </button>
          ))}
        </div>

        {loading ? (
          <div className="flex items-center justify-center py-32">
            <div className="w-8 h-8 border border-[#c6a55a]/30 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : filtered.length === 0 ? (
          <div className="text-center py-32">
            <Calendar className="w-12 h-12 text-white/[0.08] mx-auto mb-4" strokeWidth={1} />
            <p className="text-white/40 font-normal tracking-wide">
              {bookings.length === 0
                ? 'No viewings scheduled yet — speak with Nadia to arrange one'
                : 'No viewings match this filter'}
            </p>
          </div>
        ) : (
          <div className="space-y-5">
            {filtered.map((booking, idx) => {
              const style = STATUS_STYLES[booking.status] || STATUS_STYLES.pending;

              return (
                <motion.div
                  key={booking.id}
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.05 }}
                  className="luxury-card rounded-none p-6 flex flex-col md:flex-row md:items-center gap-5 border border-white/[0.03] hover:border-[#c6a55a]/8 bg-[#101014] transition-all duration-700"
                >
                  {/* Date badge */}
                  <div className="flex-shrink-0 w-20 h-20 border border-[#c6a55a]/8 bg-[#c6a55a]/[0.02] flex flex-col items-center justify-center">
                    <Calendar className="w-3.5 h-3.5 text-[#c6a55a]/40 mb-1" strokeWidth={1.5} />
                    <p className="text-xs text-white/80 font-editorial font-light">
                      {booking.date
                        ? new Date(booking.date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
                        : '—'}
                    </p>
                    <p className="text-[9px] text-white/45 font-normal tracking-wide">
                      {booking.date
                        ? new Date(booking.date + 'T00:00:00').toLocaleDateString('en-US', { weekday: 'short' })
                        : ''}
                    </p>
                  </div>

                  {/* Details */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-3 mb-1.5">
                      <p className="text-white/85 font-normal tracking-wide truncate">
                        {booking.customer_name || 'Guest'}
                      </p>
                      <span className={`px-3 py-1 text-[9px] tracking-luxe uppercase font-accent ${style.bg} ${style.text} border ${style.border}`}>
                        {booking.status}
                      </span>
                    </div>

                    <div className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-white/55">
                      <span className="flex items-center gap-1.5 font-normal tracking-wide">
                        <Clock className="w-3.5 h-3.5 text-[#c6a55a]/50" strokeWidth={1.5} />
                        {fmtTime(booking.start_time)} – {fmtTime(booking.end_time)}
                      </span>
                      {booking.agent_name && (
                        <span className="flex items-center gap-1.5 font-normal tracking-wide">
                          <User className="w-3.5 h-3.5 text-[#c6a55a]/50" strokeWidth={1.5} />
                          {booking.agent_name}
                        </span>
                      )}
                      {booking.property_interest && (
                        <span className="flex items-center gap-1.5 font-normal tracking-wide">
                          <Building2 className="w-3.5 h-3.5 text-[#c6a55a]/50" strokeWidth={1.5} />
                          {booking.property_interest}
                        </span>
                      )}
                    </div>

                    <p className="text-[10px] text-white/35 mt-1.5 font-normal tracking-wide">
                      {booking.meeting_type?.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
                      {booking.created_at && ` · Arranged ${new Date(booking.created_at).toLocaleDateString()}`}
                    </p>
                  </div>

                  {/* Status icon */}
                  <div className="flex-shrink-0">
                    {booking.status === 'confirmed' ? (
                      <div className="w-10 h-10 border border-emerald-500/12 bg-emerald-500/5 flex items-center justify-center">
                        <Check className="w-5 h-5 text-emerald-400/70" strokeWidth={1.5} />
                      </div>
                    ) : booking.status === 'cancelled' ? (
                      <div className="w-10 h-10 border border-red-500/12 bg-red-500/5 flex items-center justify-center">
                        <XCircle className="w-5 h-5 text-red-400/70" strokeWidth={1.5} />
                      </div>
                    ) : (
                      <div className="w-10 h-10 border border-amber-500/12 bg-amber-500/5 flex items-center justify-center">
                        <Clock className="w-5 h-5 text-amber-400/70" strokeWidth={1.5} />
                      </div>
                    )}
                  </div>
                </motion.div>
              );
            })}
          </div>
        )}

        {/* Agents section */}
        {agents.length > 0 && (
          <div className="mt-16">
            <h2 className="text-base font-editorial font-light text-white/80 mb-6 flex items-center gap-2 tracking-wide">
              <User className="w-4 h-4 text-[#c6a55a]/60" strokeWidth={1.5} />
              Sales Advisors
            </h2>
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              {agents.map((agent) => (
                <div key={agent.id} className="luxury-card rounded-none p-6 border border-white/[0.03] hover:border-[#c6a55a]/8 bg-[#101014] transition-all duration-700">
                  <div className="w-12 h-12 rounded-full flex items-center justify-center text-[#08080c] font-editorial font-light text-lg mb-5" style={{ background: 'linear-gradient(135deg, #c6a55a, #8a7244)' }}>
                    {(agent.name || '?').charAt(0)}
                  </div>
                  <p className="text-sm font-normal text-white/80 tracking-wide">{agent.name}</p>
                  {agent.specialization && (
                    <p className="text-[10px] text-[#c6a55a]/70 mt-1.5 tracking-luxe uppercase font-accent">{agent.specialization}</p>
                  )}
                  {agent.bio && <p className="text-[10px] text-white/45 mt-3 line-clamp-2 font-normal leading-relaxed tracking-wide">{agent.bio}</p>}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
