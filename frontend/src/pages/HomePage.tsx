import { Link } from 'react-router-dom';
import { 
  CpuChipIcon, 
  ChartBarIcon, 
  AdjustmentsHorizontalIcon 
} from '@heroicons/react/24/solid';

export default function HomePage() {
  return (
    <div className="fade-in">
      <div style={{ textAlign: 'center', maxWidth: '800px', margin: '0 auto', padding: '3rem 0' }}>
        <h1 style={{ 
          fontSize: '3rem',
          marginBottom: '1.5rem',
          color: 'var(--color-primary)'
        }}>
          Lender Matching Platform
        </h1>
        <p className="text-muted" style={{ 
          fontSize: '1.25rem', 
          marginBottom: '3rem'
        }}>
          Evaluate loan applications against multiple lenders' credit policies.
          Get matched with the right lender based on eligibility criteria and fit scores.
        </p>
        
        <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center', marginBottom: '4rem' }}>
          <Link to="/applications/new" className="btn btn-primary btn-lg">
            New Application
          </Link>
          <Link to="/applications" className="btn btn-secondary btn-lg">
            View Applications
          </Link>
        </div>
      </div>
      
      <div className="grid grid-3 gap-lg">
        <FeatureCard 
          title="Smart Matching"
          description="Our matching engine evaluates applications against 5 lenders with multiple programs, checking FICO scores, PayNet, time in business, and more."
          icon={<CpuChipIcon className="w-8 h-8 text-primary" />}
        />
        <FeatureCard 
          title="Detailed Reasoning"
          description="See exactly which criteria passed or failed for each lender. Understand why an application was approved or rejected."
          icon={<ChartBarIcon className="w-8 h-8 text-primary" />}
        />
        <FeatureCard 
          title="Easy Policy Management"
          description="Add new lenders, edit criteria, and manage restrictions. The system is designed to be extensible and easy to maintain."
          icon={<AdjustmentsHorizontalIcon className="w-8 h-8 text-primary" />}
        />
      </div>
      
      <div className="card mt-lg">
        <h3 className="mb-md">Supported Lenders</h3>
        <div className="grid grid-3 gap-md">
          <LenderCard name="Stearns Bank" programs={3} />
          <LenderCard name="Apex Commercial Capital" programs={4} />
          <LenderCard name="Advantage+ Financing" programs={2} />
          <LenderCard name="Citizens Bank" programs={4} />
          <LenderCard name="Falcon Equipment Finance" programs={5} />
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ title, description, icon }: { title: string; description: string; icon: React.ReactNode }) {
  return (
    <div className="card">
      <div style={{ marginBottom: '1rem', color: 'var(--color-primary)' }}>{icon}</div>
      <h3 className="mb-md">{title}</h3>
      <p className="text-muted">{description}</p>
    </div>
  );
}

function LenderCard({ name, programs }: { name: string; programs: number }) {
  return (
    <div className="card" style={{ padding: '1rem' }}>
      <div style={{ fontWeight: 500 }}>{name}</div>
      <div className="text-sm text-muted">{programs} programs</div>
    </div>
  );
}
