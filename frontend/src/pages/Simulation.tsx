import React, { useState } from 'react';
import { useMutation, useQuery } from 'react-query';
import axios from 'axios';
import { motion } from 'framer-motion';
import { 
  PlayCircle, 
  Settings, 
  Clock, 
  Users, 
  Calendar,
  TrendingUp,
  Shield,
  CheckCircle2,
  XCircle,
  Loader
} from 'lucide-react';
import GlassCard from '../components/GlassCard';
import LoadingSpinner from '../components/LoadingSpinner';
import AnimatedBackground from '../components/AnimatedBackground';

const Simulation = () => {
  const [simConfig, setSimConfig] = useState({
    num_clients: 10,  // Reduced for faster execution
    simulation_months: 6,  // Reduced for faster execution
    scenario: 'NORMAL',
    random_seed: 42,
  });
  
  const runSimulation = useMutation(async (config: typeof simConfig) => {
    // Use the test endpoint that works without full simulation
    const response = await axios.post('/api/v1/simulation/test', config, {
      timeout: 10000, // 10 second timeout
    });
    return response.data;
  });
  
  const { data: simulations, refetch } = useQuery(
    'simulations', 
    async () => {
      const response = await axios.get('/api/v1/simulation/test/list');
      return response.data.simulations;
    },
    {
      refetchInterval: false,
    }
  );
  
  const handleRunSimulation = () => {
    runSimulation.mutate(simConfig, {
      onSuccess: () => {
        refetch(); // Refresh simulations list
      }
    });
  };

  const scenarioIcons: Record<string, string> = {
    NORMAL: '📊',
    BULLISH: '📈',
    BEARISH: '📉',
    HIGH_VOLATILITY: '⚡',
    CRISIS: '🌪️',
  };
  
  return (
    <AnimatedBackground variant="green">
      <div className="p-6 space-y-6">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h2 className="text-4xl font-bold text-white mb-2 flex items-center gap-3">
            <PlayCircle className="w-10 h-10 text-emerald-400" />
            24-Month Simulation Lab
          </h2>
          <p className="text-gray-300 text-lg">
            Run and monitor portfolio management simulations
          </p>
        </motion.div>
        
        {/* Simulation Configuration */}
        <GlassCard className="p-6" delay={0.1}>
          <div className="flex items-center gap-3 mb-6">
            <Settings className="w-6 h-6 text-emerald-400" />
            <h3 className="text-xl font-semibold text-white">
              Simulation Configuration
            </h3>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-purple-300 mb-2 flex items-center gap-2">
                <Users className="w-4 h-4" />
                Number of Clients
              </label>
              <input
                type="number"
                value={simConfig.num_clients}
                onChange={(e) => setSimConfig({ ...simConfig, num_clients: parseInt(e.target.value) })}
                className="w-full bg-white/10 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-emerald-500 transition-all"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-purple-300 mb-2 flex items-center gap-2">
                <Calendar className="w-4 h-4" />
                Simulation Months
              </label>
              <input
                type="number"
                value={simConfig.simulation_months}
                onChange={(e) => setSimConfig({ ...simConfig, simulation_months: parseInt(e.target.value) })}
                className="w-full bg-white/10 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-emerald-500 transition-all"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-purple-300 mb-2 flex items-center gap-2">
                <TrendingUp className="w-4 h-4" />
                Market Scenario
              </label>
              <select
                value={simConfig.scenario}
                onChange={(e) => setSimConfig({ ...simConfig, scenario: e.target.value })}
                className="w-full bg-white/10 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-emerald-500 transition-all appearance-none cursor-pointer"
              >
                <option value="NORMAL" className="bg-slate-900">📊 Normal Market</option>
                <option value="BULLISH" className="bg-slate-900">📈 Bullish Market</option>
                <option value="BEARISH" className="bg-slate-900">📉 Bearish Market</option>
                <option value="HIGH_VOLATILITY" className="bg-slate-900">⚡ High Volatility</option>
                <option value="CRISIS" className="bg-slate-900">🌪️ Crisis Scenario</option>
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-purple-300 mb-2">
                Random Seed
              </label>
              <input
                type="number"
                value={simConfig.random_seed}
                onChange={(e) => setSimConfig({ ...simConfig, random_seed: parseInt(e.target.value) })}
                className="w-full bg-white/10 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-emerald-500 transition-all"
              />
            </div>
          </div>
          
          <div className="mt-6">
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={handleRunSimulation}
              disabled={runSimulation.isLoading}
              className="w-full md:w-auto px-8 py-3 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white font-semibold rounded-xl shadow-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2"
            >
              {runSimulation.isLoading ? (
                <>
                  <Loader className="w-5 h-5 animate-spin" />
                  Running Simulation...
                </>
              ) : (
                <>
                  <PlayCircle className="w-5 h-5" />
                  Start Simulation
                </>
              )}
            </motion.button>
          </div>
          
          {/* Success Message */}
          {runSimulation.isSuccess && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-6 p-6 bg-emerald-500/20 border border-emerald-500/50 rounded-xl"
            >
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-6 h-6 text-emerald-400 flex-shrink-0 mt-1" />
                <div className="flex-1">
                  <h4 className="font-semibold text-emerald-400 text-lg mb-3">Simulation Complete!</h4>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                    <div>
                      <p className="text-gray-400 mb-1">Simulation ID</p>
                      <p className="text-white font-medium text-xs">{runSimulation.data.simulation_id}</p>
                    </div>
                    <div>
                      <p className="text-gray-400 mb-1">Trades Executed</p>
                      <p className="text-white font-medium">{runSimulation.data.results?.trades_executed || 0}</p>
                    </div>
                    <div>
                      <p className="text-gray-400 mb-1">Trades Rejected</p>
                      <p className="text-white font-medium">{runSimulation.data.results?.trades_rejected || 0}</p>
                    </div>
                    <div>
                      <p className="text-gray-400 mb-1">Duration</p>
                      <p className="text-white font-medium">{runSimulation.data.results?.duration_seconds?.toFixed(2)}s</p>
                    </div>
                  </div>
                  <div className="mt-3 pt-3 border-t border-emerald-500/30">
                    <div className="flex items-center gap-2">
                      <Shield className="w-4 h-4 text-emerald-400" />
                      <span className="text-sm text-gray-300">
                        Compliance Breaches: <span className="font-semibold text-white">{runSimulation.data.results?.compliance_breaches || 0}</span>
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          )}
          
          {/* Error Message */}
          {runSimulation.isError && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="mt-6 p-4 bg-red-500/20 border border-red-500/50 rounded-xl"
            >
              <div className="flex items-start gap-3">
                <XCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
                <div className="flex-1">
                  <p className="text-red-400 font-semibold mb-2">Simulation failed</p>
                  <p className="text-red-300 text-sm">
                    {(runSimulation.error as any)?.response?.data?.detail || 
                     (runSimulation.error as any)?.message || 
                     'Unknown error occurred'}
                  </p>
                </div>
              </div>
            </motion.div>
          )}
        </GlassCard>
        
        {/* Recent Simulations */}
        <GlassCard className="p-6" delay={0.2}>
          <h3 className="text-xl font-semibold text-white mb-6 flex items-center gap-2">
            <Clock className="w-6 h-6 text-purple-400" />
            Recent Simulations
          </h3>
          
          {simulations && simulations.length > 0 ? (
            <div className="space-y-3">
              {simulations.map((sim: any, index: number) => (
                <motion.div
                  key={sim.run_id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="p-4 bg-white/5 rounded-xl border border-white/10 hover:bg-white/10 transition-all"
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className="text-2xl">{scenarioIcons[sim.scenario] || '📊'}</span>
                        <div className="font-semibold text-white">{sim.name}</div>
                      </div>
                      <div className="flex flex-wrap gap-4 text-sm text-gray-400">
                        <span className="flex items-center gap-1">
                          <Users className="w-4 h-4" />
                          {sim.num_clients} clients
                        </span>
                        <span className="flex items-center gap-1">
                          <Calendar className="w-4 h-4" />
                          {sim.simulation_months} months
                        </span>
                        <span className="flex items-center gap-1">
                          <Clock className="w-4 h-4" />
                          {new Date(sim.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                    <span className={`px-3 py-1 rounded-full text-xs font-medium whitespace-nowrap ${
                      sim.status === 'COMPLETED' ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30' :
                      sim.status === 'RUNNING' ? 'bg-blue-500/20 text-blue-300 border border-blue-500/30' :
                      sim.status === 'FAILED' ? 'bg-red-500/20 text-red-300 border border-red-500/30' :
                      'bg-gray-500/20 text-gray-300 border border-gray-500/30'
                    }`}>
                      {sim.status}
                    </span>
                  </div>
                </motion.div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <PlayCircle className="w-16 h-16 text-gray-600 mx-auto mb-4" />
              <p className="text-gray-400">No simulations yet. Start one above!</p>
            </div>
          )}
        </GlassCard>
      </div>
    </AnimatedBackground>
  );
};

export default Simulation;
