import { useState, useEffect } from 'react';
import { lendersApi, programsApi, criteriaApi } from '../api/client';
import type { LenderSummary, Lender, LenderProgram, ProgramCriterion } from '../types';
import Badge from '../components/Badge';
import { PlusIcon, PencilIcon, TrashIcon, XMarkIcon } from '@heroicons/react/24/solid';

// Criteria type options
const CRITERIA_TYPES = [
  'fico_score', 'paynet_score', 'time_in_business', 'loan_amount',
  'has_bankruptcy', 'years_since_bankruptcy', 'is_homeowner', 'is_us_citizen',
  'equipment_age', 'has_comparable_credit', 'comparable_credit_amount'
];

const OPERATORS = ['>=', '<=', '==', '!=', 'between', 'in'];

export default function LendersPage() {
  const [lenders, setLenders] = useState<LenderSummary[]>([]);
  const [selectedLender, setSelectedLender] = useState<Lender | null>(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Modal states
  const [showAddLender, setShowAddLender] = useState(false);
  const [showAddProgram, setShowAddProgram] = useState(false);
  const [showAddCriterion, setShowAddCriterion] = useState<string | null>(null); // program id
  const [showEditCriterion, setShowEditCriterion] = useState<ProgramCriterion | null>(null);

  useEffect(() => {
    loadLenders();
  }, []);

  const loadLenders = async () => {
    try {
      setLoading(true);
      const data = await lendersApi.list();
      setLenders(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load lenders');
    } finally {
      setLoading(false);
    }
  };

  const loadLenderDetail = async (id: string) => {
    try {
      setDetailLoading(true);
      const data = await lendersApi.get(id);
      setSelectedLender(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load lender details');
    } finally {
      setDetailLoading(false);
    }
  };

  const handleAddLender = async (data: { name: string; contact_email?: string; notes?: string }) => {
    try {
      await lendersApi.create({ ...data, is_active: true, programs: [] });
      await loadLenders();
      setShowAddLender(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add lender');
    }
  };

  const handleAddProgram = async (data: Partial<LenderProgram>) => {
    if (!selectedLender) return;
    try {
      await lendersApi.addProgram(selectedLender.id!, {
        name: data.name!,
        tier: data.tier,
        rate_type: data.rate_type,
        min_amount: data.min_amount,
        max_amount: data.max_amount,
        is_active: true,
        criteria: [],
        geographic_restrictions: [],
        industry_restrictions: []
      });
      await loadLenderDetail(selectedLender.id!);
      setShowAddProgram(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add program');
    }
  };

  const handleAddCriterion = async (programId: string, data: Partial<ProgramCriterion>) => {
    try {
      await programsApi.addCriterion(programId, {
        criteria_type: data.criteria_type!,
        operator: data.operator!,
        value: data.value!,
        is_required: data.is_required ?? true,
        priority: data.priority ?? 1,
        failure_message: data.failure_message
      });
      if (selectedLender) await loadLenderDetail(selectedLender.id!);
      setShowAddCriterion(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add criterion');
    }
  };

  const handleUpdateCriterion = async (id: string, data: Partial<ProgramCriterion>) => {
    try {
      await criteriaApi.update(id, data);
      if (selectedLender) await loadLenderDetail(selectedLender.id!);
      setShowEditCriterion(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update criterion');
    }
  };

  const handleDeleteCriterion = async (id: string) => {
    if (!confirm('Delete this criterion?')) return;
    try {
      await criteriaApi.delete(id);
      if (selectedLender) await loadLenderDetail(selectedLender.id!);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete criterion');
    }
  };

  const formatCurrency = (amount: number | undefined) => {
    if (!amount) return 'N/A';
    return new Intl.NumberFormat('en-US', {
      style: 'currency', currency: 'USD', minimumFractionDigits: 0
    }).format(amount);
  };

  if (loading) {
    return <div className="loading"><div className="spinner"></div></div>;
  }

  return (
    <div className="fade-in">
      <div className="flex justify-between items-center mb-xl">
        <h1>Lender Policies</h1>
        <button className="btn btn-primary" onClick={() => setShowAddLender(true)}>
          <PlusIcon className="w-4 h-4" /> Add Lender
        </button>
      </div>

      {error && (
        <div className="card mb-lg" style={{ borderColor: 'var(--color-error)' }}>
          <span className="text-error">{error}</span>
          <button className="btn btn-secondary" onClick={() => setError(null)} style={{ marginLeft: '1rem' }}>
            Dismiss
          </button>
        </div>
      )}

      <div className="grid gap-lg" style={{ gridTemplateColumns: selectedLender ? '1fr 2fr' : '1fr' }}>
        {/* Lender List */}
        <div className="flex flex-col gap-md">
          {lenders.map(lender => (
            <div 
              key={lender.id}
              className="card"
              style={{ 
                cursor: 'pointer',
                borderColor: selectedLender?.id === lender.id ? 'hsl(var(--ring))' : undefined
              }}
              onClick={() => loadLenderDetail(lender.id)}
            >
              <div className="flex justify-between items-center">
                <div>
                  <div style={{ fontWeight: 600 }}>{lender.name}</div>
                  <div className="text-sm text-muted">{lender.programs.length} programs</div>
                </div>
                <Badge variant={lender.is_active ? 'success' : 'error'}>
                  {lender.is_active ? 'Active' : 'Inactive'}
                </Badge>
              </div>
            </div>
          ))}
        </div>

        {/* Lender Detail */}
        {selectedLender && (
          <div className="card fade-in">
            {detailLoading ? (
              <div className="loading"><div className="spinner"></div></div>
            ) : (
              <>
                <div className="card-header">
                  <h2>{selectedLender.name}</h2>
                  <Badge variant={selectedLender.is_active ? 'success' : 'error'}>
                    {selectedLender.is_active ? 'Active' : 'Inactive'}
                  </Badge>
                </div>

                {selectedLender.contact_email && (
                  <div className="mb-md">
                    <span className="text-muted">Contact: </span>
                    <a href={`mailto:${selectedLender.contact_email}`}>{selectedLender.contact_email}</a>
                  </div>
                )}

                <div className="flex justify-between items-center mb-md">
                  <h3>Programs</h3>
                  <button className="btn btn-secondary" onClick={() => setShowAddProgram(true)}>
                    <PlusIcon className="w-4 h-4" /> Add Program
                  </button>
                </div>

                <div className="flex flex-col gap-lg">
                  {selectedLender.programs.map(program => (
                    <div 
                      key={program.id}
                      style={{
                        padding: '1.5rem',
                        background: 'hsl(var(--background))',
                        borderRadius: 'var(--radius-lg)',
                        border: '1px solid hsl(var(--border))'
                      }}
                    >
                      <div className="flex justify-between items-center mb-md">
                        <div>
                          <div style={{ fontWeight: 600 }}>{program.name}</div>
                          <div className="text-sm text-muted">
                            {program.tier && `Tier: ${program.tier}`}
                            {program.rate_type && ` | Rate: ${program.rate_type}`}
                          </div>
                        </div>
                        <Badge variant={program.is_active ? 'success' : 'error'}>
                          {program.is_active ? 'Active' : 'Inactive'}
                        </Badge>
                      </div>

                      <div className="grid grid-2 gap-md mb-md">
                        <div>
                          <span className="text-sm text-muted">Amount Range: </span>
                          <span>{formatCurrency(program.min_amount)} - {formatCurrency(program.max_amount)}</span>
                        </div>
                      </div>

                      {/* Criteria with Add/Edit/Delete */}
                      <div className="mb-md">
                        <div className="flex justify-between items-center mb-sm">
                          <div className="text-sm font-bold">Criteria:</div>
                          <button 
                            className="btn btn-secondary" 
                            style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }}
                            onClick={() => setShowAddCriterion(program.id!)}
                          >
                            <PlusIcon className="w-3 h-3" /> Add Rule
                          </button>
                        </div>
                        <div className="flex flex-col gap-sm">
                          {program.criteria.map((c) => (
                            <div 
                              key={c.id} 
                              className="flex justify-between items-center"
                              style={{ 
                                padding: '0.5rem 0.75rem', 
                                background: 'hsl(var(--secondary))',
                                borderRadius: 'var(--radius)'
                              }}
                            >
                              <span className="text-sm">
                                {c.criteria_type.replace(/_/g, ' ')} {c.operator} {JSON.stringify(c.value)}
                              </span>
                              <div className="flex gap-sm">
                                <button 
                                  className="btn btn-secondary" 
                                  style={{ padding: '0.25rem' }}
                                  onClick={() => setShowEditCriterion(c)}
                                >
                                  <PencilIcon className="w-3 h-3" />
                                </button>
                                <button 
                                  className="btn btn-secondary" 
                                  style={{ padding: '0.25rem' }}
                                  onClick={() => handleDeleteCriterion(c.id!)}
                                >
                                  <TrashIcon className="w-3 h-3" />
                                </button>
                              </div>
                            </div>
                          ))}
                          {program.criteria.length === 0 && (
                            <div className="text-sm text-muted">No criteria defined</div>
                          )}
                        </div>
                      </div>

                      {/* Geographic Restrictions */}
                      {program.geographic_restrictions.length > 0 && (
                        <div className="mb-md">
                          <div className="text-sm font-bold mb-sm">Excluded States:</div>
                          <div className="flex gap-sm" style={{ flexWrap: 'wrap' }}>
                            {program.geographic_restrictions
                              .filter(r => r.restriction_type === 'excluded')
                              .map((r, i) => (
                                <Badge key={i} variant="warning">{r.state_code}</Badge>
                              ))}
                          </div>
                        </div>
                      )}

                      {/* Industry Restrictions */}
                      {program.industry_restrictions.length > 0 && (
                        <div>
                          <div className="text-sm font-bold mb-sm">Excluded Industries:</div>
                          <div className="flex gap-sm" style={{ flexWrap: 'wrap' }}>
                            {program.industry_restrictions
                              .filter(r => r.restriction_type === 'excluded')
                              .slice(0, 5)
                              .map((r, i) => (
                                <Badge key={i} variant="error">{r.industry_name}</Badge>
                              ))}
                            {program.industry_restrictions.length > 5 && (
                              <Badge variant="error">+{program.industry_restrictions.length - 5} more</Badge>
                            )}
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </>
            )}
          </div>
        )}

        {!selectedLender && lenders.length > 0 && (
          <div className="card">
            <div className="empty-state">
              <h3>Select a lender</h3>
              <p>Click on a lender to view and manage their programs and policies.</p>
            </div>
          </div>
        )}
      </div>

      {/* Add Lender Modal */}
      {showAddLender && (
        <Modal title="Add New Lender" onClose={() => setShowAddLender(false)}>
          <LenderForm onSubmit={handleAddLender} onCancel={() => setShowAddLender(false)} />
        </Modal>
      )}

      {/* Add Program Modal */}
      {showAddProgram && (
        <Modal title="Add New Program" onClose={() => setShowAddProgram(false)}>
          <ProgramForm onSubmit={handleAddProgram} onCancel={() => setShowAddProgram(false)} />
        </Modal>
      )}

      {/* Add Criterion Modal */}
      {showAddCriterion && (
        <Modal title="Add New Criterion" onClose={() => setShowAddCriterion(null)}>
          <CriterionForm 
            onSubmit={(data) => handleAddCriterion(showAddCriterion, data)} 
            onCancel={() => setShowAddCriterion(null)} 
          />
        </Modal>
      )}

      {/* Edit Criterion Modal */}
      {showEditCriterion && (
        <Modal title="Edit Criterion" onClose={() => setShowEditCriterion(null)}>
          <CriterionForm 
            initialData={showEditCriterion}
            onSubmit={(data) => handleUpdateCriterion(showEditCriterion.id!, data)} 
            onCancel={() => setShowEditCriterion(null)} 
          />
        </Modal>
      )}
    </div>
  );
}

// Modal Component
function Modal({ title, children, onClose }: { title: string; children: React.ReactNode; onClose: () => void }) {
  return (
    <div style={{
      position: 'fixed',
      inset: 0,
      background: 'rgba(0,0,0,0.7)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 100
    }}>
      <div className="card" style={{ minWidth: 400, maxWidth: 500 }}>
        <div className="flex justify-between items-center mb-lg">
          <h3>{title}</h3>
          <button onClick={onClose} className="btn btn-secondary" style={{ padding: '0.25rem' }}>
            <XMarkIcon className="w-5 h-5" />
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}

// Lender Form
function LenderForm({ onSubmit, onCancel }: { 
  onSubmit: (data: { name: string; contact_email?: string; notes?: string }) => void; 
  onCancel: () => void 
}) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [notes, setNotes] = useState('');
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({ name, contact_email: email || undefined, notes: notes || undefined });
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <div className="form-group">
        <label className="form-label">Lender Name *</label>
        <input 
          type="text" 
          className="form-input" 
          value={name} 
          onChange={e => setName(e.target.value)} 
          required 
        />
      </div>
      <div className="form-group">
        <label className="form-label">Contact Email</label>
        <input 
          type="email" 
          className="form-input" 
          value={email} 
          onChange={e => setEmail(e.target.value)} 
        />
      </div>
      <div className="form-group">
        <label className="form-label">Notes</label>
        <input 
          type="text" 
          className="form-input" 
          value={notes} 
          onChange={e => setNotes(e.target.value)} 
        />
      </div>
      <div className="flex gap-md justify-between">
        <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
        <button type="submit" className="btn btn-primary">Add Lender</button>
      </div>
    </form>
  );
}

// Program Form
function ProgramForm({ onSubmit, onCancel }: { 
  onSubmit: (data: Partial<LenderProgram>) => void; 
  onCancel: () => void 
}) {
  const [name, setName] = useState('');
  const [tier, setTier] = useState('');
  const [rateType, setRateType] = useState('');
  const [minAmount, setMinAmount] = useState(10000);
  const [maxAmount, setMaxAmount] = useState(100000);
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({ name, tier: tier || undefined, rate_type: rateType || undefined, min_amount: minAmount, max_amount: maxAmount });
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <div className="form-group">
        <label className="form-label">Program Name *</label>
        <input type="text" className="form-input" value={name} onChange={e => setName(e.target.value)} required />
      </div>
      <div className="form-row">
        <div className="form-group">
          <label className="form-label">Tier</label>
          <input type="text" className="form-input" value={tier} onChange={e => setTier(e.target.value)} placeholder="e.g., Tier 1" />
        </div>
        <div className="form-group">
          <label className="form-label">Rate Type</label>
          <input type="text" className="form-input" value={rateType} onChange={e => setRateType(e.target.value)} placeholder="e.g., A, B, C" />
        </div>
      </div>
      <div className="form-row">
        <div className="form-group">
          <label className="form-label">Min Amount ($)</label>
          <input type="number" className="form-input" value={minAmount} onChange={e => setMinAmount(Number(e.target.value))} min={0} />
        </div>
        <div className="form-group">
          <label className="form-label">Max Amount ($)</label>
          <input type="number" className="form-input" value={maxAmount} onChange={e => setMaxAmount(Number(e.target.value))} min={0} />
        </div>
      </div>
      <div className="flex gap-md justify-between">
        <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
        <button type="submit" className="btn btn-primary">Add Program</button>
      </div>
    </form>
  );
}

// Criterion Form
function CriterionForm({ initialData, onSubmit, onCancel }: { 
  initialData?: ProgramCriterion;
  onSubmit: (data: Partial<ProgramCriterion>) => void; 
  onCancel: () => void 
}) {
  const [criteriaType, setCriteriaType] = useState(initialData?.criteria_type || 'fico_score');
  const [operator, setOperator] = useState(initialData?.operator || '>=');
  const [value, setValue] = useState(initialData?.value?.toString() || '700');
  const [failureMessage, setFailureMessage] = useState(initialData?.failure_message || '');
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // Parse value - try as number first, then as boolean, then as string
    let parsedValue: any = value;
    if (value === 'true') parsedValue = true;
    else if (value === 'false') parsedValue = false;
    else if (!isNaN(Number(value))) parsedValue = Number(value);
    
    onSubmit({ 
      criteria_type: criteriaType, 
      operator, 
      value: parsedValue,
      failure_message: failureMessage || undefined,
      is_required: true
    });
  };
  
  return (
    <form onSubmit={handleSubmit}>
      <div className="form-group">
        <label className="form-label">Criterion Type *</label>
        <select className="form-select" value={criteriaType} onChange={e => setCriteriaType(e.target.value)}>
          {CRITERIA_TYPES.map(t => (
            <option key={t} value={t}>{t.replace(/_/g, ' ')}</option>
          ))}
        </select>
      </div>
      <div className="form-row">
        <div className="form-group">
          <label className="form-label">Operator *</label>
          <select className="form-select" value={operator} onChange={e => setOperator(e.target.value)}>
            {OPERATORS.map(o => (
              <option key={o} value={o}>{o}</option>
            ))}
          </select>
        </div>
        <div className="form-group">
          <label className="form-label">Value *</label>
          <input 
            type="text" 
            className="form-input" 
            value={value} 
            onChange={e => setValue(e.target.value)} 
            placeholder="e.g., 700, true, false"
            required 
          />
        </div>
      </div>
      <div className="form-group">
        <label className="form-label">Failure Message</label>
        <input 
          type="text" 
          className="form-input" 
          value={failureMessage} 
          onChange={e => setFailureMessage(e.target.value)} 
          placeholder="e.g., FICO score must be 700 or higher"
        />
      </div>
      <div className="flex gap-md justify-between">
        <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
        <button type="submit" className="btn btn-primary">{initialData ? 'Update' : 'Add'} Criterion</button>
      </div>
    </form>
  );
}
