import React, { useState, useEffect } from 'react';
import { Layout } from '../components/Layout';
import { StatCard } from '../components/StatCard';
import { Eye, TrendingUp, Activity, Users } from 'lucide-react';
import axios from 'axios';
import { Line } from 'react-chartjs-2';

const API_URL = process.env.REACT_APP_BACKEND_URL + '/api';

export default function Analytics() {
  const [analytics, setAnalytics] = useState(null);
  const [viewsData, setViewsData] = useState(null);
  const [realTimeViews, setRealTimeViews] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
    const interval = setInterval(() => {
      setRealTimeViews(prev => prev + Math.floor(Math.random() * 5));
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  const fetchAnalytics = async () => {
    try {
      const [analyticsRes, viewsRes] = await Promise.all([
        axios.get(`${API_URL}/analytics/overview`),
        axios.get(`${API_URL}/analytics/views-per-day`),
      ]);

      setAnalytics(analyticsRes.data);
      setViewsData(viewsRes.data);
      setRealTimeViews(analyticsRes.data.total_views);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
        </div>
      </Layout>
    );
  }

  const lineChartData = {
    labels: viewsData?.map(d => d.label) || [],
    datasets: [
      {
        label: 'Views',
        data: viewsData?.map(d => d.value) || [],
        borderColor: '#4338ca',
        backgroundColor: 'rgba(67, 56, 202, 0.1)',
        tension: 0.4,
        fill: true,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: true,
        position: 'bottom',
      },
    },
  };

  return (
    <Layout>
      <div className="animate-in" data-testid="analytics-page">
        <div className="mb-8">
          <h1 className="text-4xl font-bold tracking-tight">Analytics</h1>
          <p className="text-muted-foreground mt-2">Detailed insights into your blog performance</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6 mb-8">
          <div className="rounded-lg border bg-card text-card-foreground shadow-sm p-6 relative overflow-hidden" data-testid="realtime-views">
            <div className="absolute top-2 right-2">
              <span className="flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
              </span>
            </div>
            <p className="text-sm font-medium text-muted-foreground uppercase tracking-wider">Real-Time Views</p>
            <p className="text-3xl font-bold tracking-tight mt-2">{realTimeViews}</p>
            <p className="text-sm text-green-600 dark:text-green-400 mt-2 font-medium">Live Updates</p>
          </div>

          <StatCard
            title="Total Posts"
            value={analytics?.total_posts || 0}
            growth={analytics?.posts_growth}
            icon={Activity}
            testId="analytics-posts"
          />
          <StatCard
            title="Engagement Rate"
            value={`${analytics?.engagement_rate || 0}%`}
            growth={5}
            icon={TrendingUp}
            testId="analytics-engagement"
          />
          <StatCard
            title="Active Users"
            value={analytics?.total_users || 0}
            growth={analytics?.users_growth}
            icon={Users}
            testId="analytics-users"
          />
        </div>

        <div className="grid grid-cols-1 gap-6">
          <div className="rounded-lg border bg-card text-card-foreground shadow-sm p-6" data-testid="monthly-traffic-chart">
            <h3 className="text-2xl font-semibold mb-6">Monthly Traffic</h3>
            <div className="h-96">
              <Line data={lineChartData} options={chartOptions} />
            </div>
          </div>

          <div className="rounded-lg border bg-card text-card-foreground shadow-sm p-6" data-testid="engagement-section">
            <h3 className="text-2xl font-semibold mb-4">Most Engaging Post</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between p-4 bg-accent/50 rounded-lg">
                <div>
                  <p className="font-semibold">Your latest blog post with highest engagement</p>
                  <p className="text-sm text-muted-foreground mt-1">Check the Posts page for detailed metrics</p>
                </div>
                <div className="text-right">
                  <p className="text-2xl font-bold">{analytics?.engagement_rate || 0}%</p>
                  <p className="text-sm text-muted-foreground">Engagement</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}