import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  PieChart, 
  Pie, 
  Cell, 
  ResponsiveContainer,
  LineChart,
  Line,
  Area,
  AreaChart
} from 'recharts';
import { TrendingUp, DollarSign, Users, Activity, Calendar, AlertTriangle } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Analytics = () => {
  const [insights, setInsights] = useState(null);
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalyticsData();
  }, []);

  const fetchAnalyticsData = async () => {
    try {
      const [insightsResponse, policiesResponse] = await Promise.all([
        axios.get(`${API}/dashboard/insights`),
        axios.get(`${API}/policies?per_page=100`)
      ]);
      
      setInsights(insightsResponse.data);
      setPolicies(policiesResponse.data);
    } catch (error) {
      console.error('Error fetching analytics data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  const statusColors = {
    'Inforce': '#10B981',
    'Lapse': '#EF4444',
    'Pure Lapse': '#F59E0B',
    'Paid Up': '#6366F1',
    'Unknown': '#6B7280'
  };

  const statusData = insights?.status_distribution ? 
    Object.entries(insights.status_distribution).map(([key, value]) => ({
      name: key,
      value,
      color: statusColors[key]
    })) : [];

  const paymentModeData = insights?.payment_mode_distribution ?
    Object.entries(insights.payment_mode_distribution).map(([key, value]) => ({
      name: key === 'Y' ? 'Yearly' : key === 'HY' ? 'Half-Yearly' : key === 'Q' ? 'Quarterly' : 'Monthly',
      value,
      premium: policies.filter(p => p.payment_mode === key).reduce((sum, p) => sum + p.premium, 0)
    })) : [];

  // Premium trend data (mock data for demo)
  const premiumTrendData = [
    { month: 'Jan', premium: 50000, policies: 25 },
    { month: 'Feb', premium: 65000, policies: 30 },
    { month: 'Mar', premium: 80000, policies: 35 },
    { month: 'Apr', premium: 75000, policies: 32 },
    { month: 'May', premium: 90000, policies: 40 },
    { month: 'Jun', premium: 120000, policies: 50 }
  ];

  // Age distribution data
  const ageDistributionData = () => {
    const ageGroups = {
      '18-30': 0,
      '31-45': 0,
      '46-60': 0,
      '60+': 0
    };

    policies.forEach(policy => {
      if (policy.dob) {
        const age = new Date().getFullYear() - new Date(policy.dob).getFullYear();
        if (age <= 30) ageGroups['18-30']++;
        else if (age <= 45) ageGroups['31-45']++;
        else if (age <= 60) ageGroups['46-60']++;
        else ageGroups['60+']++;
      }
    });

    return Object.entries(ageGroups).map(([range, count]) => ({ range, count }));
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-600">Detailed insights and trends</p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <DollarSign className="h-6 w-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Premium</p>
              <p className="text-2xl font-bold text-gray-900">₹{insights?.total_premium?.toLocaleString() || 0}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <TrendingUp className="h-6 w-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active Rate</p>
              <p className="text-2xl font-bold text-gray-900">
                {insights ? Math.round((insights.active_policies / Math.max(insights.total_policies, 1)) * 100) : 0}%
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-2 bg-red-100 rounded-lg">
              <AlertTriangle className="h-6 w-6 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Lapse Rate</p>
              <p className="text-2xl font-bold text-gray-900">{insights?.lapse_rate || 0}%</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <Calendar className="h-6 w-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Due Renewals</p>
              <p className="text-2xl font-bold text-gray-900">{insights?.due_renewals || 0}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Policy Status Distribution */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Policy Status Distribution</h3>
          {statusData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={statusData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {statusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-500">
              No data available
            </div>
          )}
        </div>

        {/* Payment Mode Premium Distribution */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Premium by Payment Mode</h3>
          {paymentModeData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={paymentModeData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip formatter={(value) => [`₹${value.toLocaleString()}`, 'Premium']} />
                <Bar dataKey="premium" fill="#3B82F6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-500">
              No data available
            </div>
          )}
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Premium Trend */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Premium Trend (Last 6 Months)</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={premiumTrendData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip formatter={(value) => [`₹${value.toLocaleString()}`, 'Premium']} />
              <Area type="monotone" dataKey="premium" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.3} />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Age Distribution */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Age Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={ageDistributionData()}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="range" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#10B981" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Policy Count Trend */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Policy Count Trend</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={premiumTrendData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="policies" stroke="#8B5CF6" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Detailed Statistics Table */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Detailed Statistics</h3>
        </div>
        <div className="p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="space-y-4">
              <h4 className="text-md font-medium text-gray-900">Policy Status</h4>
              {Object.entries(insights?.status_distribution || {}).map(([status, count]) => (
                <div key={status} className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">{status}</span>
                  <span className="text-sm font-medium text-gray-900">{count}</span>
                </div>
              ))}
            </div>

            <div className="space-y-4">
              <h4 className="text-md font-medium text-gray-900">Payment Modes</h4>
              {Object.entries(insights?.payment_mode_distribution || {}).map(([mode, count]) => {
                const modeLabel = {
                  'Y': 'Yearly',
                  'HY': 'Half-Yearly',
                  'Q': 'Quarterly',
                  'M': 'Monthly'
                }[mode] || mode;
                
                return (
                  <div key={mode} className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">{modeLabel}</span>
                    <span className="text-sm font-medium text-gray-900">{count}</span>
                  </div>
                );
              })}
            </div>

            <div className="space-y-4">
              <h4 className="text-md font-medium text-gray-900">Key Metrics</h4>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Total Policies</span>
                <span className="text-sm font-medium text-gray-900">{insights?.total_policies || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Active Policies</span>
                <span className="text-sm font-medium text-gray-900">{insights?.active_policies || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Monthly Premium</span>
                <span className="text-sm font-medium text-gray-900">₹{insights?.monthly_premium?.toLocaleString() || 0}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Due Renewals</span>
                <span className="text-sm font-medium text-gray-900">{insights?.due_renewals || 0}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;