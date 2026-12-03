import React from 'react';
import { useQuery } from 'react-query';
import axios from 'axios';
import { motion } from 'framer-motion';
import { 
  TrendingUp, 
  TrendingDown, 
  DollarSign, 
  Activity, 
  Shield, 
  Users,
  BarChart3,
  Sparkles,
  Bot,
  CheckCircle2,
  AlertCircle
} from 'lucide-react';
import { 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  AreaChart,
  Area
} from 'recharts';
import GlassCard from '../components/GlassCard';
import LoadingSpinner from '../components/LoadingSpinner';
import AnimatedBackground from '../components/AnimatedBackground';

// Mock data for charts
const generatePerformanceData = () => {
  return Array.from({ length: 24 }, (_, i) => ({
    month: `M${i + 1}`,
    value: 100 + Math.random() * 30 + i * 2,
    benchmark: 100 + Math.random() * 20 + i * 1.5,
  }));
};

const Dashboard = () => {
  const { data: metrics, isLoading } = useQuery('dashboard', async () => {
    const response = await axios.get('/api/v1/dashboard');
    return response.data;
  });
  
  if (isLoading) {
    return <LoadingSpinner fullScreen />;
  }

  const performanceData = generatePerformanceData();
  
  const allocationData = [
    { name: 'Equity', value: metrics?.equity_allocation || 60, color: '#6366f1' },
    { name: 'Bonds', value: metrics?.bond_allocation || 30, color: '#10b981' },
    { name: 'Cash', value: metrics?.cash_allocation || 10, color: '#f59e0b' },
  ];

  const agentsData = [
    { name: 'Portfolio', status: 'active', decisions: 234 },
    { name: 'Market', status: 'active', decisions: 189 },
    { name: 'Risk', status: 'active', decisions: 156 },
    { name: 'Compliance', status: 'active', decisions: 445 },
    { name: 'Optimization', status: 'active', decisions: 278 },
    { name: 'Execution', status: 'active', decisions: 312 },
  ];
  
  return (
    <AnimatedBackground variant="default">
      <div className="p-6 space-y-6">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h2 className="text-4xl font-bold text-white mb-2 flex items-center gap-3">
            <Sparkles className="w-10 h-10 text-yellow-400" />
            Executive Dashboard
          </h2>
          <p className="text-gray-300 text-lg">
            Real-time autonomous portfolio management overview
          </p>
        </motion.div>
        
        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <GlassCard className="p-6" delay={0.1}>
            <div className="flex items-start justify-between">
              <div>
                <div className="text-sm font-medium text-purple-300 mb-2">Total AUM</div>
                <div className="text-3xl font-bold text-white mb-1">
                  ${((metrics?.total_aum || 50000000) / 1000000).toFixed(2)}M
                </div>
                <div className="flex items-center gap-1 text-sm text-emerald-400">
                  <Users className="w-4 h-4" />
                  {metrics?.total_clients || 50} Active Clients
                </div>
              </div>
              <motion.div
                whileHover={{ scale: 1.1, rotate: 5 }}
                className="p-3 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl"
              >
                <DollarSign className="w-6 h-6 text-white" />
              </motion.div>
            </div>
          </GlassCard>
          
          <GlassCard className="p-6" delay={0.15}>
            <div className="flex items-start justify-between">
              <div>
                <div className="text-sm font-medium text-purple-300 mb-2">Daily Return</div>
                <div className="text-3xl font-bold text-white mb-1">
                  {((metrics?.daily_return || 0.0024) * 100).toFixed(2)}%
                </div>
                <div className="text-sm text-gray-400">
                  Total: {((metrics?.total_return || 0.187) * 100).toFixed(2)}%
                </div>
              </div>
              <motion.div
                whileHover={{ scale: 1.1, rotate: -5 }}
                className="p-3 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-xl"
              >
                <TrendingUp className="w-6 h-6 text-white" />
              </motion.div>
            </div>
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: '100%' }}
              transition={{ duration: 1, delay: 0.5 }}
              className="mt-4 h-2 bg-white/10 rounded-full overflow-hidden"
            >
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: '75%' }}
                transition={{ duration: 1, delay: 0.7 }}
                className="h-full bg-gradient-to-r from-emerald-500 to-teal-500"
              />
            </motion.div>
          </GlassCard>
          
          <GlassCard className="p-6" delay={0.2}>
            <div className="flex items-start justify-between">
              <div>
                <div className="text-sm font-medium text-purple-300 mb-2">Trades Today</div>
                <div className="text-3xl font-bold text-white mb-1">
                  {metrics?.trades_today || 127}
                </div>
                <div className="text-sm text-yellow-400">
                  {metrics?.pending_trades || 8} Pending
                </div>
              </div>
              <motion.div
                whileHover={{ scale: 1.1 }}
                animate={{ rotate: [0, 10, 0] }}
                transition={{ duration: 2, repeat: Infinity }}
                className="p-3 bg-gradient-to-br from-blue-500 to-cyan-600 rounded-xl"
              >
                <Activity className="w-6 h-6 text-white" />
              </motion.div>
            </div>
          </GlassCard>
          
          <GlassCard className="p-6" delay={0.25}>
            <div className="flex items-start justify-between">
              <div>
                <div className="text-sm font-medium text-purple-300 mb-2">Compliance</div>
                <div className={`text-3xl font-bold mb-1 ${
                  (metrics?.compliance_breaches || 0) === 0 ? 'text-emerald-400' : 'text-red-500'
                }`}>
                  {metrics?.compliance_status || 'CLEAN'}
                </div>
                <div className="text-sm text-gray-400">
                  {metrics?.compliance_checks_today || 445} Checks Today
                </div>
              </div>
              <motion.div
                whileHover={{ scale: 1.1 }}
                className={`p-3 rounded-xl ${
                  (metrics?.compliance_breaches || 0) === 0 
                    ? 'bg-gradient-to-br from-emerald-500 to-green-600' 
                    : 'bg-gradient-to-br from-red-500 to-pink-600'
                }`}
              >
                <Shield className="w-6 h-6 text-white" />
              </motion.div>
            </div>
          </GlassCard>
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Performance Chart */}
          <GlassCard className="p-6 lg:col-span-2" delay={0.3}>
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-semibold text-white flex items-center gap-2">
                <BarChart3 className="w-6 h-6 text-purple-400" />
                Portfolio Performance
              </h3>
              <span className="text-sm text-emerald-400 font-medium">24 Months</span>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={performanceData}>
                <defs>
                  <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#6366f1" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="colorBenchmark" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#ffffff20" />
                <XAxis dataKey="month" stroke="#9ca3af" />
                <YAxis stroke="#9ca3af" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'rgba(17, 24, 39, 0.9)', 
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                    borderRadius: '12px',
                    color: '#fff'
                  }} 
                />
                <Area 
                  type="monotone" 
                  dataKey="value" 
                  stroke="#6366f1" 
                  strokeWidth={2}
                  fillOpacity={1} 
                  fill="url(#colorValue)" 
                  name="Portfolio"
                />
                <Area 
                  type="monotone" 
                  dataKey="benchmark" 
                  stroke="#10b981" 
                  strokeWidth={2}
                  fillOpacity={1} 
                  fill="url(#colorBenchmark)"
                  name="Benchmark"
                />
              </AreaChart>
            </ResponsiveContainer>
          </GlassCard>

          {/* Asset Allocation Pie */}
          <GlassCard className="p-6" delay={0.35}>
            <h3 className="text-xl font-semibold text-white mb-6">Asset Allocation</h3>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={allocationData}
                  cx="50%"
                  cy="50%"
                  innerRadius={50}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {allocationData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'rgba(17, 24, 39, 0.9)', 
                    border: '1px solid rgba(255, 255, 255, 0.2)',
                    borderRadius: '12px',
                    color: '#fff'
                  }} 
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="space-y-3 mt-4">
              {allocationData.map((item, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.4 + index * 0.1 }}
                  className="flex items-center justify-between"
                >
                  <div className="flex items-center gap-2">
                    <div 
                      className="w-3 h-3 rounded-full" 
                      style={{ backgroundColor: item.color }}
                    />
                    <span className="text-sm text-gray-300">{item.name}</span>
                  </div>
                  <span className="text-sm font-semibold text-white">{item.value.toFixed(1)}%</span>
                </motion.div>
              ))}
            </div>
          </GlassCard>
        </div>
        
        {/* Multi-Agent System Status */}
        <GlassCard className="p-6" delay={0.4}>
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-semibold text-white flex items-center gap-2">
              <Bot className="w-6 h-6 text-purple-400" />
              Multi-Agent System Status
            </h3>
            <div className="flex items-center gap-2 px-3 py-1 bg-emerald-500/20 border border-emerald-500/50 rounded-full">
              <div className="w-2 h-2 bg-emerald-400 rounded-full animate-pulse" />
              <span className="text-sm text-emerald-400 font-medium">All Systems Operational</span>
            </div>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {agentsData.map((agent, index) => (
              <motion.div
                key={agent.name}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.5 + index * 0.05 }}
                whileHover={{ scale: 1.05 }}
                className="p-4 bg-white/5 border border-white/10 rounded-xl hover:bg-white/10 transition-all"
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-white">{agent.name} Agent</span>
                  <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-400">Decisions</span>
                  <span className="text-lg font-bold text-purple-400">{agent.decisions}</span>
                </div>
              </motion.div>
            ))}
          </div>

          {/* System Stats */}
          <div className="grid grid-cols-3 gap-4 mt-6 pt-6 border-t border-white/10">
            <div className="text-center">
              <div className="text-3xl font-bold text-emerald-400">
                {(metrics?.agent_uptime || 99.8).toFixed(1)}%
              </div>
              <div className="text-sm text-gray-400 mt-1">System Uptime</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-white">
                {metrics?.agent_decisions_today || 1614}
              </div>
              <div className="text-sm text-gray-400 mt-1">Decisions Today</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-purple-400">
                6
              </div>
              <div className="text-sm text-gray-400 mt-1">Active Agents</div>
            </div>
          </div>
        </GlassCard>
      </div>
    </AnimatedBackground>
  );
};

export default Dashboard;
