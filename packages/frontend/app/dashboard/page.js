'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BarChart3, Users, Calendar, Home, ArrowLeft, TrendingUp, Phone, Mail } from 'lucide-react';
import Link from 'next/link';
import { getDashboardStats, getRecentLeads, getRecentBookings } from '../../lib/api';

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [leads, setLeads] = useState([]);
  const [bookings, setBookings] = useState([]);

  useEffect(() => {
    getDashboardStats().then(setStats).catch(() => {});
    getRecentLeads().then((data) => setLeads(data?.leads || [])).catch(() => {});
    getRecentBookings().then((data) => setBookings(data?.bookings || [])).catch(() => {});
  }, []);

  const statCards = stats
    ? [
        { icon: Home, label: 'Properties', value: stats.total_properties },
        { icon: Users, label: 'Leads', value: stats.total_leads },
        { icon: Calendar, label: 'Bookings', value: stats.total_bookings },
        { icon: TrendingUp, label: 'Available', value: stats.available_units },
      ]
    : [];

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
                Agent <span className="text-gradient-gold italic">Dashboard</span>
              </h1>
              <p className="text-white/45 text-sm mt-2 font-normal tracking-wide">Real-time performance metrics</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/properties" className="px-6 py-3 glass text-[10px] tracking-luxe uppercase text-white/50 hover:text-[#c6a55a] hover:border-[#c6a55a]/12 transition-all duration-500 font-accent">Properties</Link>
            <Link href="/appointments" className="px-6 py-3 glass text-[10px] tracking-luxe uppercase text-white/50 hover:text-[#c6a55a] hover:border-[#c6a55a]/12 transition-all duration-500 font-accent">Appointments</Link>
            <div className="flex items-center gap-2 ml-2">
              <div className="w-1.5 h-1.5 rounded-full bg-emerald-400/80 animate-pulse" />
              <span className="text-[10px] text-white/40 tracking-luxe font-accent uppercase">Live</span>
            </div>
          </div>
        </div>

        {/* Stat cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-6 mb-14">
          {statCards.map((card, i) => (
            <motion.div
              key={card.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="luxury-card rounded-none p-7 border border-white/[0.03] hover:border-[#c6a55a]/8 bg-[#101014] transition-all duration-700"
            >
              <div className="w-11 h-11 border border-white/[0.04] flex items-center justify-center mb-5">
                <card.icon className="w-5 h-5 text-[#c6a55a]/60" strokeWidth={1.5} />
              </div>
              <p className="text-4xl font-editorial font-light text-white/90">{card.value}</p>
              <p className="text-[9px] tracking-luxe uppercase text-white/40 mt-2 font-accent">{card.label}</p>
            </motion.div>
          ))}
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Recent Leads */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 }}
            className="luxury-card rounded-none p-7 border border-white/[0.03] bg-[#101014]"
          >
            <h2 className="text-base font-editorial font-light text-white/80 mb-6 flex items-center gap-2 tracking-wide">
              <Users className="w-4 h-4 text-[#c6a55a]/60" strokeWidth={1.5} />
              <span>Recent Leads</span>
            </h2>
            <div className="space-y-3">
              {leads.length === 0 ? (
                <p className="text-white/40 text-sm py-8 text-center font-normal tracking-wide">No leads yet — start a conversation</p>
              ) : (
                leads.map((lead, i) => (
                  <div key={lead.id || i} className="flex items-center justify-between p-4 bg-white/[0.015] border border-white/[0.03] hover:border-[#c6a55a]/8 transition-all duration-500">
                    <div>
                      <p className="text-sm font-normal text-white/80 tracking-wide">{lead.name || 'Anonymous'}</p>
                      <div className="flex items-center gap-3 mt-1.5">
                        {lead.phone && (
                          <span className="flex items-center gap-1 text-[10px] text-white/45 font-normal tracking-wide">
                            <Phone className="w-3 h-3" strokeWidth={1.5} /> {lead.phone}
                          </span>
                        )}
                        {lead.email && (
                          <span className="flex items-center gap-1 text-[10px] text-white/45 font-normal tracking-wide">
                            <Mail className="w-3 h-3" strokeWidth={1.5} /> {lead.email}
                          </span>
                        )}
                      </div>
                    </div>
                    <span className="text-[9px] tracking-luxe uppercase px-3 py-1.5 border border-[#c6a55a]/12 text-[#c6a55a]/70 font-accent">
                      {lead.status || 'new'}
                    </span>
                  </div>
                ))
              )}
            </div>
          </motion.div>

          {/* Recent Bookings */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4 }}
            className="luxury-card rounded-none p-7 border border-white/[0.03] bg-[#101014]"
          >
            <h2 className="text-base font-editorial font-light text-white/80 mb-6 flex items-center gap-2 tracking-wide">
              <Calendar className="w-4 h-4 text-[#c6a55a]/60" strokeWidth={1.5} />
              <span>Recent Viewings</span>
            </h2>
            <div className="space-y-3">
              {bookings.length === 0 ? (
                <p className="text-white/40 text-sm py-8 text-center font-normal tracking-wide">No viewings scheduled yet</p>
              ) : (
                bookings.map((booking, i) => (
                  <div key={booking.id || i} className="flex items-center justify-between p-4 bg-white/[0.015] border border-white/[0.03] hover:border-[#c6a55a]/8 transition-all duration-500">
                    <div>
                      <p className="text-sm font-normal text-white/80 tracking-wide">{booking.customer || 'Guest'}</p>
                      <p className="text-[10px] text-white/45 mt-1 font-normal tracking-wide">
                        {booking.date} · {booking.time} — {booking.agent}
                      </p>
                    </div>
                    <span className={`text-[9px] tracking-luxe uppercase px-3 py-1.5 border font-accent ${
                      booking.status === 'confirmed'
                        ? 'border-emerald-500/15 text-emerald-400/80'
                        : 'border-amber-500/15 text-amber-400/80'
                    }`}>
                      {booking.status || 'pending'}
                    </span>
                  </div>
                ))
              )}
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
