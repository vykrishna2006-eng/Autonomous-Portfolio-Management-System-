import React, { useState } from 'react';
import { useQuery } from 'react-query';
import axios from 'axios';
import { motion } from 'framer-motion';
import { Users, Search, Filter, TrendingUp, TrendingDown, DollarSign } from 'lucide-react';
import GlassCard from '../components/GlassCard';
import LoadingSpinner from '../components/LoadingSpinner';
import AnimatedBackground from '../components/AnimatedBackground';

const Clients = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [filterRisk, setFilterRisk] = useState('ALL');

  const { data: clients, isLoading } = useQuery('clients', async () => {
    const response = await axios.get('/api/v1/clients');
    return response.data;
  });
  
  if (isLoading) {
    return <LoadingSpinner fullScreen />;
  }

  const filteredClients = clients?.filter((client: any) => {
    const matchesSearch = client.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         client.client_id.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesFilter = filterRisk === 'ALL' || client.risk_profile === filterRisk;
    return matchesSearch && matchesFilter;
  });
  
  return (
    <AnimatedBackground variant="blue">
      <div className="p-6 space-y-6">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h2 className="text-4xl font-bold text-white mb-2 flex items-center gap-3">
            <Users className="w-10 h-10 text-blue-400" />
            Client Management
          </h2>
          <p className="text-gray-300 text-lg">
            {clients?.length || 0} active client accounts
          </p>
        </motion.div>

        {/* Search and Filter Bar */}
        <GlassCard className="p-6" delay={0.1}>
          <div className="flex flex-col md:flex-row gap-4">
            {/* Search */}
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-purple-300" />
              <input
                type="text"
                placeholder="Search by name or ID..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-12 pr-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-purple-300 focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all"
              />
            </div>

            {/* Filter */}
            <div className="relative">
              <Filter className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-purple-300" />
              <select
                value={filterRisk}
                onChange={(e) => setFilterRisk(e.target.value)}
                className="pl-12 pr-8 py-3 bg-white/10 border border-white/20 rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-purple-500 transition-all appearance-none cursor-pointer"
              >
                <option value="ALL" className="bg-slate-900">All Risk Profiles</option>
                <option value="CONSERVATIVE" className="bg-slate-900">Conservative</option>
                <option value="MODERATE" className="bg-slate-900">Moderate</option>
                <option value="AGGRESSIVE" className="bg-slate-900">Aggressive</option>
              </select>
            </div>
          </div>
        </GlassCard>

        {/* Stats Summary */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <GlassCard className="p-6" delay={0.15}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-purple-300 mb-1">Total AUM</p>
                <p className="text-2xl font-bold text-white">
                  ${((clients?.reduce((sum: number, c: any) => sum + c.current_value, 0) || 0) / 1000000).toFixed(2)}M
                </p>
              </div>
              <div className="p-3 bg-gradient-to-br from-green-500 to-emerald-600 rounded-xl">
                <DollarSign className="w-6 h-6 text-white" />
              </div>
            </div>
          </GlassCard>

          <GlassCard className="p-6" delay={0.2}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-purple-300 mb-1">Avg Portfolio Value</p>
                <p className="text-2xl font-bold text-white">
                  ${((clients?.reduce((sum: number, c: any) => sum + c.current_value, 0) || 0) / (clients?.length || 1) / 1000).toFixed(0)}K
                </p>
              </div>
              <div className="p-3 bg-gradient-to-br from-blue-500 to-cyan-600 rounded-xl">
                <TrendingUp className="w-6 h-6 text-white" />
              </div>
            </div>
          </GlassCard>

          <GlassCard className="p-6" delay={0.25}>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-purple-300 mb-1">Active Clients</p>
                <p className="text-2xl font-bold text-white">{filteredClients?.length || 0}</p>
              </div>
              <div className="p-3 bg-gradient-to-br from-purple-500 to-pink-600 rounded-xl">
                <Users className="w-6 h-6 text-white" />
              </div>
            </div>
          </GlassCard>
        </div>

        {/* Clients Table */}
        <GlassCard className="p-6" delay={0.3}>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead>
                <tr className="border-b border-white/10">
                  <th className="px-6 py-4 text-left text-xs font-medium text-purple-300 uppercase tracking-wider">
                    Client
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-medium text-purple-300 uppercase tracking-wider">
                    Risk Profile
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-medium text-purple-300 uppercase tracking-wider">
                    Objective
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-medium text-purple-300 uppercase tracking-wider">
                    Portfolio Value
                  </th>
                  <th className="px-6 py-4 text-left text-xs font-medium text-purple-300 uppercase tracking-wider">
                    Status
                  </th>
                </tr>
              </thead>
              <tbody>
                {filteredClients?.map((client: any, index: number) => (
                  <motion.tr
                    key={client.client_id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.03 }}
                    className="border-b border-white/5 hover:bg-white/5 transition-colors"
                  >
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center text-white font-bold">
                          {client.name.charAt(0)}
                        </div>
                        <div>
                          <div className="text-sm font-medium text-white">{client.name}</div>
                          <div className="text-xs text-gray-400">{client.client_id}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                        client.risk_profile === 'CONSERVATIVE' ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30' :
                        client.risk_profile === 'MODERATE' ? 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30' :
                        'bg-red-500/20 text-red-300 border border-red-500/30'
                      }`}>
                        {client.risk_profile}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                      {client.investment_objective.replace(/_/g, ' ')}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-semibold text-white">
                        ${client.current_value.toLocaleString()}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="px-3 py-1 rounded-full text-xs font-medium bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                        {client.status}
                      </span>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </GlassCard>
      </div>
    </AnimatedBackground>
  );
};

export default Clients;
