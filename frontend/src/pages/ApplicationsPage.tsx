import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { applicationsApi } from '../api/client';
import type { ApplicationSummary } from '../types';
import Badge from '../components/Badge';

export default function ApplicationsPage() {
  const [applications, setApplications] = useState<ApplicationSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadApplications();
  }, []);

  const loadApplications = async () => {
    try {
      setLoading(true);
      const data = await applicationsApi.list();
      setApplications(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load applications');
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
    }).format(amount);
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  const getStatusVariant = (status: string): 'primary' | 'success' | 'warning' | 'error' | 'default' => {
    const statusMap: Record<string, 'primary' | 'success' | 'warning' | 'error' | 'default'> = {
      draft: 'warning',
      submitted: 'primary',
      processing: 'primary',
      matched: 'success',
      closed: 'error',
    };
    return statusMap[status] || 'primary';
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="card">
        <div className="text-error mb-md">Error: {error}</div>
        <button className="btn btn-secondary" onClick={loadApplications}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="fade-in">
      <div className="flex justify-between items-center mb-xl">
        <h1>Loan Applications</h1>
        <Link to="/applications/new" className="btn btn-primary">
          + New Application
        </Link>
      </div>

      {applications.length === 0 ? (
        <div className="card">
          <div className="empty-state">
            <h3>No applications yet</h3>
            <p>Create your first loan application to get started.</p>
            <Link to="/applications/new" className="btn btn-primary mt-lg">
              Create Application
            </Link>
          </div>
        </div>
      ) : (
        <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
          <table className="table">
            <thead>
              <tr>
                <th>Business Name</th>
                <th>Industry</th>
                <th>Loan Amount</th>
                <th>Status</th>
                <th>Created</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {applications.map((app) => (
                <tr key={app.id}>
                  <td>
                    <Link to={`/applications/${app.id}`} style={{ fontWeight: 500 }}>
                      {app.business_name}
                    </Link>
                  </td>
                  <td className="text-muted">{app.industry}</td>
                  <td>{formatCurrency(app.loan_amount)}</td>
                  <td>
                    <Badge variant={getStatusVariant(app.status)}>
                      {app.status}
                    </Badge>
                  </td>
                  <td className="text-muted">{formatDate(app.created_at)}</td>
                  <td className="text-right">
                    <Link to={`/applications/${app.id}`} className="btn btn-secondary">
                      View
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
