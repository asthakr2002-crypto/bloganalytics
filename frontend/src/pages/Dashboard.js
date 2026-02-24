import React, { useState, useEffect } from 'react';
import { Layout } from '../components/Layout';
import { StatCard } from '../components/StatCard';
import { FileText, Eye, Users, MessageSquare } from 'lucide-react';
import axios from 'axios';
import { Line, Bar, Pie } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const API_URL = process.env.REACT_APP_BACKEND_URL + '/api';

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [viewsData, setViewsData] = useState(null);
  const [topPosts, setTopPosts] = useState([]);
  const [trafficSources, setTrafficSources] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const [analyticsRes, viewsRes, topPostsRes, trafficRes] = await Promise.all([
        axios.get(`${API_URL}/analytics/overview`),
        axios.get(`${API_URL}/analytics/views-per-day`),
        axios.get(`${API_URL}/analytics/top-posts`),
        axios.get(`${API_URL}/analytics/traffic-sources`),
      ]);

      setAnalytics(analyticsRes.data);
      setViewsData(viewsRes.data);
      setTopPosts(topPostsRes.data);
      setTrafficSources(trafficRes.data);
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error);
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

  const barChartData = {
    labels: topPosts.map(p => p.title),
    datasets: [
      {
        label: 'Views',
        data: topPosts.map(p => p.views),
        backgroundColor: '#4338ca',
      },
    ],
  };

  const pieChartData = {
    labels: trafficSources.map(t => t.source),
    datasets: [
      {
        data: trafficSources.map(t => t.value),
        backgroundColor: ['#4338ca', '#10b981', '#f59e0b', '#ec4899'],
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
      <div className="animate-in" data-testid="dashboard-page">
        <div className="mb-8">
          <h1 className="text-4xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground mt-2">Overview of your blog performance</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6 mb-8">
          <StatCard
            title="Total Posts"
            value={analytics?.total_posts || 0}
            growth={analytics?.posts_growth}
            icon={FileText}
            testId="stat-posts"
          />
          <StatCard
            title="Total Views"
            value={analytics?.total_views || 0}
            growth={analytics?.views_growth}
            icon={Eye}
            testId="stat-views"
          />
          <StatCard
            title="Active Users"
            value={analytics?.total_users || 0}
            growth={analytics?.users_growth}
            icon={Users}
            testId="stat-users"
          />
          <StatCard
            title="Total Comments"
            value={analytics?.total_comments || 0}
            growth={analytics?.engagement_rate}
            icon={MessageSquare}
            testId="stat-comments"
          />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <div className="rounded-lg border bg-card text-card-foreground shadow-sm p-6" data-testid="views-chart">
            <h3 className="text-xl font-semibold mb-4">Views Per Day (Last 7 Days)</h3>
            <div className="h-64">
              <Line data={lineChartData} options={chartOptions} />
            </div>
          </div>

          <div className="rounded-lg border bg-card text-card-foreground shadow-sm p-6" data-testid="traffic-chart">
            <h3 className="text-xl font-semibold mb-4">Traffic Sources</h3>
            <div className="h-64">
              <Pie data={pieChartData} options={chartOptions} />
            </div>
          </div>
        </div>

        <div className="rounded-lg border bg-card text-card-foreground shadow-sm p-6" data-testid="top-posts-chart">
          <h3 className="text-xl font-semibold mb-4">Top 5 Blog Posts</h3>
          <div className="h-80">
            <Bar data={barChartData} options={chartOptions} />
          </div>
        </div>
      </div>
    </Layout>
  );
}