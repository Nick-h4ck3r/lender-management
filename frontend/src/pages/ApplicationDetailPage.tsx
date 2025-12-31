import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { applicationsApi } from '../api/client';
import type { Application, MatchingDetailResponse, MatchResult } from '../types';
import Badge from '../components/Badge';
import { 
  ArrowLeftIcon, 
  ChevronUpIcon, 
  ChevronDownIcon, 
  CheckCircleIcon, 
  XCircleIcon 
} from '@heroicons/react/24/solid';

export default function ApplicationDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [application, setApplication] = useState<Application | null>(null);
  const [matchResults, setMatchResults] = useState<MatchingDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [matching, setMatching] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [expandedResult, setExpandedResult] = useState<string | null>(null);

  useEffect(() => {
    if (id) {
      loadData();
    }
  }, [id]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [app, results] = await Promise.all([
        applicationsApi.get(id!),
        applicationsApi.getResults(id!).catch(() => null)
      ]);
      setApplication(app);
      setMatchResults(results);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load application');
    } finally {
      setLoading(false);
    }
  };

  const runMatching = async () => {
    try {
      setMatching(true);
      await applicationsApi.runMatching(id!);
      const results = await applicationsApi.getResults(id!);
      setMatchResults(results);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run matching');
    } finally {
      setMatching(false);
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
    }).format(amount);
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
      </div>
    );
  }

  if (error || !application) {
    return (
      <div className="card">
        <div className="text-error mb-md">Error: {error || 'Application not found'}</div>
        <Link to="/applications" className="btn btn-secondary">Back to Applications</Link>
      </div>
    );
  }

  const guarantor = application.guarantors[0];

  return (
    <div className="fade-in">
      <div className="flex justify-between items-center mb-xl">
        <div>
          <Link to="/applications" className="text-muted text-sm flex items-center gap-sm hover:text-primary transition-colors">
            <ArrowLeftIcon className="w-4 h-4" /> Back to Applications
          </Link>
          <h1 style={{ marginTop: '0.5rem' }}>{application.business_name}</h1>
        </div>
        <div className="flex gap-md">
          <Badge variant={application.status === 'matched' ? 'success' : 'primary'}>
            {application.status}
          </Badge>
          <button 
            className="btn btn-primary" 
            onClick={runMatching} 
            disabled={matching}
          >
            {matching ? 'Matching...' : 'Run Matching'}
          </button>
        </div>
      </div>

      {/* Application Details */}
      <div className="grid grid-2 gap-lg mb-xl">
        <div className="card">
          <h3 className="mb-lg">Business Information</h3>
          <div className="grid grid-2 gap-md">
            <InfoItem label="Industry" value={application.industry} />
            <InfoItem label="State" value={application.business_state} />
            <InfoItem label="Years in Business" value={`${application.years_in_business} years`} />
            <InfoItem label="Annual Revenue" value={application.annual_revenue ? formatCurrency(application.annual_revenue) : 'N/A'} />
            <InfoItem label="PayNet Score" value={application.paynet_score || 'N/A'} />
            <InfoItem label="Comparable Credit" value={application.has_comparable_credit ? 'Yes' : 'No'} />
          </div>
        </div>

        <div className="card">
          <h3 className="mb-lg">Loan Request</h3>
          <div className="grid grid-2 gap-md">
            <InfoItem label="Loan Amount" value={formatCurrency(application.loan_amount)} highlight />
            <InfoItem label="Term" value={`${application.term_months} months`} />
            <InfoItem label="Equipment Type" value={application.equipment_type || 'N/A'} />
            <InfoItem label="Equipment Age" value={application.equipment_age_years ? `${application.equipment_age_years} years` : 'New'} />
          </div>
        </div>
      </div>

      {guarantor && (
        <div className="card mb-xl">
          <h3 className="mb-lg">Personal Guarantor</h3>
          <div className="grid grid-3 gap-md">
            <InfoItem label="Name" value={`${guarantor.first_name} ${guarantor.last_name}`} />
            <InfoItem label="FICO Score" value={guarantor.fico_score || 'N/A'} highlight />
            <InfoItem label="Homeowner" value={guarantor.is_homeowner ? 'Yes' : 'No'} />
            <InfoItem label="US Citizen" value={guarantor.is_us_citizen ? 'Yes' : 'No'} />
            <InfoItem label="Bankruptcy" value={guarantor.has_bankruptcy ? 'Yes' : 'No'} />
            <InfoItem label="Tax Liens" value={guarantor.has_tax_liens ? 'Yes' : 'No'} />
          </div>
        </div>
      )}

      {/* Match Results */}
      {matchResults && (
        <>
          <h2 className="mb-lg">Match Results</h2>
          
          {/* Summary Stats */}
          <div className="grid grid-3 gap-lg mb-xl">
            <div className="card" style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--color-success)' }}>
                {matchResults.eligible.length}
              </div>
              <div className="text-muted">Eligible Lenders</div>
            </div>
            <div className="card" style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--color-error)' }}>
                {matchResults.ineligible.length}
              </div>
              <div className="text-muted">Not Eligible</div>
            </div>
            <div className="card" style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '2.5rem', fontWeight: 700, color: 'var(--color-primary-light)' }}>
                {matchResults.eligible.length + matchResults.ineligible.length}
              </div>
              <div className="text-muted">Total Programs</div>
            </div>
          </div>

          {/* Eligible Results */}
          {matchResults.eligible.length > 0 && (
            <div className="mb-xl">
              <h3 className="mb-md" style={{ color: 'var(--color-success)' }}>✓ Eligible Programs</h3>
              <div className="flex flex-col gap-md">
                {matchResults.eligible.map(result => (
                  <MatchResultCard 
                    key={result.id} 
                    result={result}
                    expanded={expandedResult === result.id}
                    onToggle={() => setExpandedResult(expandedResult === result.id ? null : result.id)}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Ineligible Results */}
          {matchResults.ineligible.length > 0 && (
            <div>
              <h3 className="mb-md" style={{ color: 'var(--color-error)' }}>✗ Not Eligible</h3>
              <div className="flex flex-col gap-md">
                {matchResults.ineligible.map(result => (
                  <MatchResultCard 
                    key={result.id} 
                    result={result}
                    expanded={expandedResult === result.id}
                    onToggle={() => setExpandedResult(expandedResult === result.id ? null : result.id)}
                  />
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {!matchResults && application.status !== 'matched' && (
        <div className="card">
          <div className="empty-state">
            <h3>No match results yet</h3>
            <p>Click "Run Matching" to evaluate this application against all lender programs.</p>
          </div>
        </div>
      )}
    </div>
  );
}

function InfoItem({ label, value, highlight }: { label: string; value: string | number | undefined; highlight?: boolean }) {
  return (
    <div>
      <div className="text-sm text-muted">{label}</div>
      <div style={{ fontWeight: highlight ? 600 : 400, color: highlight ? 'var(--color-primary-light)' : undefined }}>
        {value}
      </div>
    </div>
  );
}

function MatchResultCard({ result, expanded, onToggle }: { result: MatchResult; expanded: boolean; onToggle: () => void }) {
  const passedCount = result.criteria_details.filter(d => d.passed).length;
  const totalCount = result.criteria_details.length;
  
  return (
    <div className="card" style={{ 
      borderColor: result.is_eligible ? 'var(--color-success)' : 'var(--color-border)',
      cursor: 'pointer'
    }} onClick={onToggle}>
      <div className="flex justify-between items-center">
        <div className="flex items-center gap-md">
          {result.is_eligible && result.fit_score && (
            <div className={`fit-score ${result.fit_score >= 70 ? 'high' : 'low'}`}>
              {result.fit_score}
            </div>
          )}
          <div>
            <div style={{ fontWeight: 600, fontSize: '1.1rem' }}>
              {result.lender_name}
            </div>
            <div className="text-sm text-muted">
              {result.program_name}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-md">
          <Badge variant={result.is_eligible ? 'success' : 'error'}>
            {passedCount}/{totalCount} criteria
          </Badge>
          <span style={{ color: 'var(--color-text-muted)' }}>
            {expanded ? <ChevronUpIcon className="w-5 h-5" /> : <ChevronDownIcon className="w-5 h-5" />}
          </span>
        </div>
      </div>
      
      {result.summary && (
        <div className="text-sm text-muted" style={{ marginTop: '0.5rem' }}>
          {result.summary}
        </div>
      )}
      
      {expanded && (
        <div style={{ marginTop: 'var(--spacing-lg)', borderTop: '1px solid var(--color-border-light)', paddingTop: 'var(--spacing-lg)' }}>
          <h4 className="mb-md">Criteria Details</h4>
          <ul className="criteria-list">
            {result.criteria_details.map((detail, i) => (
              <li key={i} className="criteria-item">
                <div className={`criteria-icon ${detail.passed ? 'pass' : 'fail'}`}>
                  {detail.passed ? 
                    <CheckCircleIcon className="w-4 h-4" /> : 
                    <XCircleIcon className="w-4 h-4" />
                  }
                </div>
                <div className="criteria-content">
                  <div className="criteria-label">{detail.criteria_label || detail.criteria_type}</div>
                  <div className="criteria-message">{detail.message}</div>
                  <div className="text-sm text-muted" style={{ marginTop: '4px' }}>
                    Required: {JSON.stringify(detail.required_value)} | Actual: {JSON.stringify(detail.actual_value)}
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
